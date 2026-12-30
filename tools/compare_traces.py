"""Compare two complete Gorge diagnostic captures, without the game or a network.

Usage: python tools/compare_traces.py host.gtrace guest.gtrace
Supports the Compact and Escort/Cargo recorder layouts 0x10006 and 0x10007.
This is a field comparison. The earliest difference need not be causal.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
from collections import Counter
from itertools import zip_longest
from pathlib import Path

HEADER = struct.Struct("<8s14I")
EVENT = struct.Struct("<8I")
LABELS = {
    10: "orders", 11: "arguments", 12: "short_recipient", 13: "full_recipient",
    24: "cargo_links", 25: "deployments", 27: "applied_orders", 29: "order_digest",
    33: "schedule", 34: "routes", 36: "unit_state", 37: "escort_resolution",
    42: "automatic_ids", 43: "random_words", 44: "unit_counter",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def frames(stream, role, digest):
    sequence = 0
    previous = expected = identity = last_day = None
    while True:
        prefix = stream.read(HEADER.size)
        if not prefix:
            break
        require(len(prefix) == HEADER.size, "Truncated frame header")
        h = HEADER.unpack(prefix)
        sequence += 1
        size, minute, phase = h[2:5]
        require(h[0] == b"GRT1376A" and h[1] in (0x10006, 0x10007), "Unsupported recorder")
        require(128 <= size <= 1048576 and size % 32 == 0, "Invalid frame length")
        require(h[5] == sequence and not h[6] and h[13:] == (8064, 0), "Missing or flagged frame")
        require(h[11] == role, "Expected host first, then guest")
        key = (h[1], h[7], h[8], h[10])
        require(identity in (None, key), "Session identity changed")
        identity = key
        require(expected in (None, minute) and phase in (1, 2), "Time discontinuity")
        if phase == 2:
            require(minute % 1440 == 0 and minute != last_day, "Invalid daily frame")
            last_day = minute
        expected = minute + (phase == 1)
        body = stream.read(size - HEADER.size)
        require(len(body) == size - HEADER.size, "Truncated event body")
        digest.update(prefix)
        digest.update(body)
        first = EVENT.unpack_from(body)
        end = EVENT.unpack_from(body, len(body) - EVENT.size)
        require(first[0] == 1 and end[0] == 5, "Incomplete frame")
        require(previous in (None, first[1:4]), "State discontinuity within one recording")
        previous = end[1:4]
        groups = {tag: [] for tag in LABELS}
        marker = None
        for event in EVENT.iter_unpack(body):
            tag = event[0]
            if 1 <= tag <= 7:
                groups[43].append(event[2:4])
                groups[44].append(event[1])
            elif tag == 22:
                # Explicit assignments may occur on a different local code path.
                if event[1] == 0x80000000 + event[3]:
                    groups[42].append(event[:4])
            elif tag == 24:
                # Omit visit ordinal and RNG context. Preserve order within the frame.
                groups[24].append(event[:6])
            elif tag == 29:
                marker = event[6] >> 24
                groups[29].append(event[4:6])
            elif tag in groups:
                groups[tag].append(event)
        require(len(groups[10]) == end[6] and len(groups[29]) == 1, "Incomplete command data")
        yield h, groups, marker
    require(sequence > 0, "Empty recording")


def compare(host, guest):
    hashes = [hashlib.sha256(), hashlib.sha256()]
    a = frames(host, 1, hashes[0])
    b = frames(guest, 0, hashes[1])
    stats = {k: {"host": 0, "guest": 0, "different_frames": 0, "first_minute": None}
             for k in LABELS}
    counts = Counter()
    first_links = []
    start = marker = None
    late = [0, 0]
    for left, right in zip_longest(a, b):
        require(left is not None and right is not None, "Unequal recording lengths")
        h, x, mh = left
        g, y, mg = right
        require(h[1] == g[1] and h[3:8] == g[3:8] and h[9:11] == g[9:11],
                "Mismatched sessions, clocks or recorder versions")
        require(h[8] != g[8] and mh == mg and marker in (None, mh),
                "Check player regions and recorder variants")
        marker = mh
        minute, phase = h[3:5]
        if start is None:
            start = minute
        counts[phase] += 1
        for index, groups in enumerate((x, y)):
            late[index] += sum(event[3] != minute for event in groups[10])
        for tag, item in stats.items():
            item["host"] += len(x[tag])
            item["guest"] += len(y[tag])
            if x[tag] == y[tag]:
                continue
            item["different_frames"] += 1
            if item["first_minute"] is None:
                item["first_minute"] = minute
                if tag == 24:
                    for label, one, other in (("host", x, y), ("guest", y, x)):
                        excess = Counter(one[24]) - Counter(other[24])
                        for rec, n in excess.items():
                            first_links.append({"side": label, "unit": f"0x{rec[1]:08X}",
                                                "carrier": f"0x{rec[3]:08X}", "count": n})
    return {
        "layout": hex(h[1]), "marker": hex(marker), "seed": h[7], "delay": h[10],
        "regions": [h[8], g[8]], "first_minute": start, "last_frame_minute": minute,
        "minute_frames": counts[1], "daily_frames": counts[2],
        "sha256": [obj.hexdigest() for obj in hashes], "orders_off_due_minute": late,
        "first_unequal_cargo_frame_excess": first_links,
        "comparisons": {LABELS[tag]: value for tag, value in stats.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", type=Path)
    parser.add_argument("guest", type=Path)
    args = parser.parse_args()
    try:
        with args.host.open("rb") as host, args.guest.open("rb") as guest:
            report = compare(host, guest)
    except (OSError, ValueError) as err:
        parser.error(str(err))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
