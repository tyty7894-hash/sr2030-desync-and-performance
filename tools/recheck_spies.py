"""Re-extract the 16 November 2033 Recon example from its two optional recordings.

Usage: python tools/recheck_spies.py host.gtrace guest.gtrace [--csv]
This check targets the identified restart files only. It emits no file paths.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timedelta
from itertools import zip_longest
from pathlib import Path

import compare_traces as traces

ROOT = Path(__file__).resolve().parents[1]
MINUTE = 2038128
SERIAL = 0x0147AA62


def unique(entries, field, match):
    found = [e for e in entries if e[field] == match]
    traces.require(len(found) == 1, "Expected a single matching event")
    return found[0]


def unit_id(value):
    return f"0x{value:08X}"


def dispatch(side, events):
    # Full and short lookups must agree. Select only the short active-order write.
    full = unique(events[10], 1, SERIAL - 1)
    cmd = unique(events[10], 1, SERIAL)
    args = unique(events[11], 1, SERIAL)
    lookup = unique(events[12], 1, SERIAL)
    target = unique(events[13], 1, SERIAL - 1)
    applied = unique([e for e in events[27] if e[7] >> 8 == 2], 1, cmd[5])
    traces.require((full[2], cmd[2]) == (0x164, 0x161) and full[3:6] == cmd[3:6],
                   "Unexpected command pair")
    traces.require(lookup[2:6] == target[2:6] and cmd[5] == lookup[2] == lookup[3] == applied[1],
                   "Unexpected selected ID")
    traces.require(cmd[3] == applied[6] == MINUTE, "Unexpected execution time")
    time = datetime(2030, 1, 1) + timedelta(minutes=MINUTE)
    return dict(side=side, minute=MINUTE, time=time.strftime("%Y-%m-%d %H:%M"),
                serial=unit_id(cmd[1]), command=hex(cmd[2]), issuer=cmd[4],
                requested=unit_id(cmd[5]), requested_order=cmd[6], selected=unit_id(lookup[3]),
                selected_owner=lookup[4] >> 16, selected_design=lookup[4] & 65535,
                spy_flag=int(bool(lookup[5] & 32)), active_unit=unit_id(applied[1]),
                active_order=applied[7] & 255, local_counter=args[7])


def extract(host, guest):
    summary = traces.compare(host, guest)
    with (ROOT / "evidence/history/source-identities.csv").open(encoding="utf-8") as file:
        ids = {r["input"]: r["sha256"] for r in csv.DictReader(file)}
    sides = ("host", "guest")
    expected = [ids[f"Restart {side} recording"] for side in sides]
    traces.require(summary["sha256"] == expected, "Expected original restart recordings")
    different = 0
    records = []
    hashes = [hashlib.sha256(), hashlib.sha256()]
    host.seek(0)
    guest.seek(0)
    a = traces.frames(host, 1, hashes[0])
    b = traces.frames(guest, 0, hashes[1])
    for left, right in zip_longest(a, b):
        traces.require(left is not None and right is not None, "Mismatched frame counts")
        h, x, _ = left
        g, y, _ = right
        traces.require(h[3:5] == g[3:5], "Mismatched clocks")
        # Event 11 word eight is the local unit counter in this Compact recorder.
        different += [t[:7] for t in x[11]] != [t[:7] for t in y[11]]
        if h[3:5] == (MINUTE, 1):
            records.extend(dispatch(side, events) for side, events in zip(sides, (x, y)))
    traces.require([item.hexdigest() for item in hashes] == expected, "Inputs changed during extraction")
    traces.require(len(records) == 2, "Missing dispatch frame")
    summary["argument_payload_different_frames"] = different
    return summary, records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", type=Path)
    parser.add_argument("guest", type=Path)
    parser.add_argument("--csv", action="store_true", help="Output both dispatch rows instead of JSON")
    args = parser.parse_args()
    try:
        with args.host.open("rb") as host, args.guest.open("rb") as guest:
            data, records = extract(host, guest)
    except (OSError, ValueError) as err:
        parser.error(str(err))
    if args.csv:
        writer = csv.DictWriter(sys.stdout, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    else:
        print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
