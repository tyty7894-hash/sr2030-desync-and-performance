# Evidence index

Start with the [22-minute gap](cargo/air-timeline.csv) and the [three host-only aircraft links](cargo/air-recheck.json). The [incident report](../docs/desyncs.md) explains which events we observed in multiplayer and which we reproduced later. To recalculate the main findings, run `python tools/verify.py` from the repository root.

## Reading the records

- **Host and guest** refer to Ireland (168) and Nigeria (8). Some early tables use `peer` or `friend` for the guest. Times are in the campaign unless labeled as real dates. Minute zero is 1 January 2030 at 00:00. A daily checkpoint can share a timestamp with an ordinary update.
- **Commands and results** answer different questions. The three paired recording summaries compare orders and arguments on both machines. A match does not guarantee the same recipients, cargo, routes or decisions.
- **Slots** are entries in the schedule of objects the simulation can visit. Some weapons use slots even though the daily unit check excludes them. **Eligible** counts refer to the units considered for that check. The raw record count can be higher.
- **Type 2** checks units. **Type 3** checks regional state. A pass means that comparison reported agreement. A mismatch count may describe log lines, units, fields or regions. Use the indicated denominator.
- **Replays** exercise selected routines under reconstructed conditions. A row can represent a single seat, so group corresponding host and guest rows before counting unequal pairs. Quiet and recording trials apply the same intended rule with different levels of observation.

## Cargo

| Question | Multiplayer evidence | Replay or control |
| --- | --- | --- |
| When did the artillery board? | [Land recording](cargo/land-recheck.json), [timeline](cargo/land-timeline.csv), [warning map](cargo/land-warnings.csv) | [First tests](cargo/land-first-replays.csv), [36 regression rows](cargo/land-replays.csv) |
| What changed before the 19 orders? | [Aircraft recording](cargo/air-recheck.json), [orders](cargo/orders.csv), [aircraft and weapons](cargo/aircraft-links.csv) | [56 aircraft rows](cargo/air-replays.csv), [movement replay](cargo/command-replay.csv) |
| What changed afterward? | [Schedule](cargo/slot-counts.csv), [spy merges](cargo/spy-merges.csv), [one-sided units](cargo/one-sided.csv), [shared units](cargo/save-differences.csv) | [Guard checks](cargo/guard-tests.json), [load policy](cargo/load-order-gate.csv) |

The [land](cargo/land-events.csv) and [aircraft](cargo/air-events.csv) event tables compare recorded fields including local context. For the cargo comparison, the [reader](../tools/compare_traces.py) isolates the six words describing the link from the visit number and random state. This distinguishes a different assignment from the same assignment recorded in a different context.

## Escort

Read the [recording summary](escort/escort-recheck.json), [milestones](escort/milestones.csv) and [naval slot reconstruction](escort/naval-slot.csv) together. The original capture did not preserve the target pointers. The [lookup matrix](escort/offline-lookup-tests.csv) has 240 rows, two seats for each of 40 conditions in three modes. The [full update cases](escort/full-update-cases.csv) and [1,115 checksum comparisons](escort/native-check.csv) test the effect of the reconstructed link and the limits of the daily check.

## Spies

Read the [spy report](../docs/spies.md) with these records. A recorded order assignment, a saved order and a mission outcome are different observations.

| Question | Retained evidence |
| --- | --- |
| Did the PCs already disagree at the restart? | [Starting and ending saves](spy/restart-saves.json), [identity conflicts](spy/identity-conflicts.csv), [recording comparison](spy/restart-recheck.json) |
| Did one order select two different units? | [Recon lookup and write](spy/recon-dispatch.csv), [full and short recipient events](history/different-recipients.csv), [one-sided lookups](spy/one-sided-lookups.csv) |
| How did the unit counters diverge? | [All 488 writes](spy/all-counter-stores.csv), [breakdown](history/counter-breakdown.csv), [predicted academy branches](spy/academy-branches.csv) |
| What did we test on earlier records? | [103 reconstructed orders](spy/dispatcher-replay.csv), [two original queued controls](history/queued-recon-controls.csv), [ID swaps](history/recipient-id-controls.csv), [visit order experiment](history/schedule-replay.csv) |
| When did losses and merges appear? | [Early paired reports](spy/capture-impact.csv), [captures after the escort difference](spy/one-sided-captures.csv), [later aircraft-session merges](cargo/spy-merges.csv) |

For the restart, `sample` in the save recheck uses `null` for an ID absent from the eligible set. The counter is the last word of event 11. The recording comparison retains both the full event and a count excluding that word. The 2,657 restart commands are outside the three later incident totals.

## Campaign history

The [early save comparisons](history/paired-audit.csv), [wrong recipients](history/wrong-recipients.csv), [cross-owner spies](history/cross-owner-spies.csv) and [restart](history/restart.csv) document earlier failures. The [three paired save rechecks](history/paired-recheck.json) give the endpoints for the later recordings. The [subsequent host snapshots](history/later-host-saves.json) describe one machine only.

| Host log | Result for player 8 |
| --- | --- |
| [Turns 1430–1449](spy/checks-1430-1449.csv) | Both checks passed for 19 turns. Turn 1449 had 881 error lines after the escort case. |
| [Turns 1538–1558](cargo/checks-1538-1558.csv) | Both checks passed for 20 turns. Turn 1558 had 19 error lines. |
| [Turns 1725–1826](cargo/checks-1725-1826.csv) | Both checks passed for 101 turns. Turn 1826 had 773 error lines. |
| [Turns 2135–2299](history/checks-2135-2299.csv) | Both checks passed for 165 consecutive turns. No error lines. The players identified Speed 4 Trial on both PCs. |

These tables count host log entries. They do not measure the number of underlying defects. The last session has no matching guest recording here.

## Speed

The [version selections](speed/trial-selections.json) retain the variant names and options from four original timing plans. Each group identifies its plan by filename and SHA-256. Paths, executables, assets and player details are excluded. See the [implementation guide](../docs/implementation.md) for how the variants fit together.

The [original chart](speed/Gorge-speed-comparison.png) and [six comparison rows](speed/baseline.csv) use Cargo 2 as the pre-optimization baseline. [OrchardRepeat](speed/live-windows-OrchardRepeat.csv) supplies four direct rates. [Ridge](speed/windows-Ridge.csv) supplies the Stable ratio. The two final runs supply the Speed 4 ratio. The [clock audit](speed/baseline-clock-audit.csv) lists the totals for all 6,435 windows by run and version. Count each run’s windows once. The same window includes all its versions.

[Timing plan](speed/live-plan4-final.json) · [Beacon4 windows](speed/live4-Beacon4-windows.csv) · [Anchor4 windows](speed/live4-Anchor4-windows.csv) · [Combined results](speed/live4-effects.csv) · [Resampling](speed/live4-bands.csv) · [Control](speed/control4.json)

The final two window files use 10,000,000 timer ticks per second. Suffixes `3` and `4` identify the versions. Each arm receives half the window. For seconds per game day, sum elapsed seconds for one arm, divide by its simulated minutes and multiply by 1,440. The [timing report](../docs/performance.md) covers the earlier versions, exclusions, workload groups and limits of this comparison.

The [separate timer audit](speed/cross-check4.csv) gives exact ticks and assigned minutes for each run and workload. Its [overall totals](speed/cross-check4.json) can be compared with the window sums. The [individual offline timings](speed/offline-wake-TideSolo.json) describe specific requests. Keep them separate from the full-game timings.

The [paired search comparison](speed/paired-FullTide4.json) checked 282,866 eligible requests out of 457,612. The [diagnostic control](speed/probe-gate-FullTide4.json) tested detection and restoration. Six separate suites reported exact agreement in all 148,424 comparisons.

| Controlled suite | Comparisons |
| --- | ---: |
| [Campaign requests](speed/campaign4-CompleteTide.json) | 113,360 |
| [Recording build](speed/campaign4-TideRec.json) | 1,025 |
| [Observed stress cases](speed/stress4-TideReal.json) | 5,265 |
| [Artificial edge cases](speed/stress4-TideEdges.json) | 8,880 |
| [Neighbor combinations](speed/neighbors4.json) | 16,384 |
| [Channel access changes](speed/channel4.json) | 3,510 |

The `exact` field describes agreement with the reference. A `success` count describes route outcomes, including some paths that stopped short of their target. The suites can reuse inputs. The separate [168 pool and register cases](speed/edge4-final.json) are outside that total.

The [final cargo regression](speed/cargo-Speed4Final.csv) has eight scenarios, two player roles and two modes. The `name` column identifies Speed 4. The `build` column labels the mode. Both modes used the recording version of Cargo 2 as their reference. The quiet mode leaves the diagnostic skip count blank. The [quiet save](speed/tide4-quiet.json) and [recording-mode reload](speed/tide4-resume.json) inventories identify the same test file. Both describe that file at the time it was saved.

## File origins and integrity

[Provenance](provenance.csv) maps 121 retained files to the original basename, SHA-256 and treatment. The hash in that table belongs to the original file, before text normalization, column selection, path removal or the save checker's wording update. The [input list](history/source-identities.csv) gives sizes and hashes for four host logs, eight recordings, ten associated saves and the local quiet trial executable. Those originals remain private.

We generated the recheck summaries, Recon excerpt, later host snapshot table, four daily count tables, comparison values, trial selections, clock audit and input list during this review. The [package manifest](../SHA256SUMS) covers the distributed bytes of every file except itself. See [offline verification](../tools/README.md) for commands, format assumptions and limits.

[Overview](../README.md) · [History and recovery](../docs/history.md) · [Reproduction plan](../docs/reproduction.md) · [Trial changes](../src/README.md)
