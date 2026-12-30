"""Turn a single SR2030 host log into a small table of daily check results.

Usage: python tools/summarize_log.py /path/to/session.log --peer 8
Writes CSV to stdout. No raw log text, paths, or player names are emitted.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import re
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path

TURN = re.compile(rb"^SRLOG: End of Turn (\d+)\s*$")
PASS = re.compile(rb"^SRLOG: MP Sync Check Passed - From Player (\d+), Type ([23])\b")
ERROR = re.compile(rb"^SRLOG: Sync Error")
PEER = re.compile(rb"From Player (\d+)\b")
FIELDS = ("turn", "peer", "unit_passes", "region_passes", "error_lines", "unattributed_errors")


def summarize(lines: Iterable[bytes], peer: int) -> Iterator[tuple[int, ...]]:
    """Keep gaps, duplicate passes and missing checks visible. Reject combined sessions."""
    turn = None
    logins = unit = region = errors = unknown = 0
    for line in lines:
        if line.startswith(b"SRLOG: Log On."):
            logins += 1
            if logins > 1 or turn is not None:
                raise ValueError("Use one session at a time.")
        day = TURN.match(line)
        if day:
            current = int(day[1])
            if turn is not None:
                if current <= turn:
                    raise ValueError("Repeated or out-of-order turns. Check the source session.")
                yield turn, peer, unit, region, errors, unknown
            turn = current
            unit = region = errors = unknown = 0
            continue
        passed = PASS.match(line)
        failed = ERROR.match(line)
        if not (passed or failed):
            continue
        if turn is None:
            raise ValueError("A check precedes the first turn marker. Use a complete log.")
        if passed and int(passed[1]) == peer:
            unit += int(passed[2] == b"2")
            region += int(passed[2] == b"3")
        if failed:
            player = PEER.search(line)
            if player is None:
                unknown += 1
            elif int(player[1]) == peer:
                errors += 1
    if turn is None:
        raise ValueError("No supported SR2030 turn markers.")
    yield turn, peer, unit, region, errors, unknown


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path, help="one .log or .log.gz file")
    parser.add_argument("--peer", type=int, required=True, help="numeric region in the pass message")
    args = parser.parse_args()
    opener = gzip.open if args.log.suffix.lower() == ".gz" else open
    try:
        with opener(args.log, "rb") as stream:
            rows = list(summarize(stream, args.peer))
    except (OSError, EOFError, ValueError) as err:
        parser.error(str(err))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(rows)


if __name__ == "__main__":
    main()
