# Recheck the evidence

These tools run locally. They make no changes to game files. Python 3.10 or newer is sufficient, with no third-party packages. From the repository root, run the following commands.

```sh
python tools/verify.py
python tools/test_readers.py
```

On Windows, `py -3` can replace `python`. On macOS or Linux, use `python3` if needed. The first command checks the SHA-256 manifest and recalculates key results from the tables. The second runs synthetic controls, including a one-sided pickup, a late command, mixed players, broken frames and multiple sessions. Neither command needs the game.

The script recomputes all six [Cargo 2 comparisons](../evidence/speed/baseline.csv) from 6,435 timing windows. It checks the measured and estimated labels and the original chart hash. It also checks the [saved spy cases](../docs/spies.md) against the reconstructed inputs, the November restart at both endpoints, the recorded Recon recipients and subsequent captures and merges.

The checks confirm the figures in this package. They cannot recreate the original sessions or execute the game routines. The manifest checks file integrity within a copy. It does not authenticate the sender.

## With an original capture

### Compare saves

Open [compare-saves.html](compare-saves.html) **from the extracted folder** in a desktop browser. GitHub shows the source. Choose independent Windows 12.1.1376 saves from the same pause. The host log can also be checked on its own. All code is in the page and the content security policy blocks network connections.

The reader validates the build, record boundaries, notification counts, seed and simulation minute. It resolves serialized links within each save before comparing unit IDs. It checks a subset of the state, including 168 unit bytes, selected regional fields and carrier links. A repeated copy of one save, even with another filename, is a poor comparison. Confirm the session and both seats independently.

The late campaign exceeded the earlier reader's 95,000,000-byte buffer. This version grows the unit buffer up to 192 MiB and validates the following order and notice sections. It was rechecked against the three incident pairs and later host snapshots. Multiple large saves can require substantial browser memory.

### Compare diagnostic recordings

```sh
python tools/compare_traces.py host.gtrace guest.gtrace
```

Supply the host first. These are optional private test recordings from our recorder, independent of ordinary game logs. The reader expects layout `0x10006` or `0x10007`, paired frame times, roles, seed, delay, recorder marker and complete frames. A matching seed alone cannot identify a unique session. Compare the two SHA-256 values with [source identities](../evidence/history/source-identities.csv) to identify a historical pair.

- The output lists counts and the first differing simulation minute for each recorded field. Order records and arguments are compared separately from the later resolution of their recipients.
- A cargo link is compared using its first six words, omitting visit ordinal and random context. Automatic ID events are separated from explicit assignments. A local reference or a local guard count can legitimately differ between machines.
- The first unequal cargo frame lists additional link events on each side. An empty list can also mean equal contents in a different order. Zero events for a field can mean that the recorder did not capture it.
- Convert a simulation minute to campaign time by adding that many minutes to 1 January 2030 at 00:00. Keep the daily frame separate from the next ordinary update. Inspect divergent frames in order and test whether the difference persists.

The reader rejects truncated frames and unequal spans. It cannot detect two files ending together at complete frame boundaries short of the intended save. Check the recorded endpoint against the saves. The three [archived comparisons](../evidence/README.md) include endpoint checks in the verification script.

### Review the November 2033 restart

If the original two restart recordings are available, the following optional commands reproduce the [comparison](../evidence/spy/restart-recheck.json) and [dispatch rows](../evidence/spy/recon-dispatch.csv).

```sh
python tools/recheck_spies.py host.gtrace guest.gtrace
python tools/recheck_spies.py host.gtrace guest.gtrace --csv
```

This reader accepts only the [identified restart pair](../evidence/history/source-identities.csv). It compares the complete event 11 and repeats the comparison without the local counter in its last word. For the cited minute, it checks serials, due time, full and short lookups, then extracts the active order. An order write alone cannot prove that the unit performed the mission. In the [restart save checks](../evidence/spy/restart-saves.json) a null sample indicates the ID was absent from the eligible list.

### Count daily checks

```sh
python tools/summarize_log.py session.log --peer 8
```

The reader accepts one plain or gzip-compressed host log and writes CSV to standard output. For this campaign, player 8 is Nigeria. A clean row has exactly one Type 2 pass, one Type 3 pass and zero errors. Check turn continuity separately. Missing passes, duplicate passes and unassigned error lines are visible. The counts represent lines in the log. Several errors can describe one incident.

Keep originals private. The tools need no player names, network addresses or account identifiers in their output. Review any additional files separately before sharing.
