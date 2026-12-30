# Late-game simulation speed

**Cargo 2 ran 100.3 game days per real hour. Our original chart estimates 144.8 for Speed 4 Trial, a 44.4% gain over that baseline.** The strongest direct result against Cargo 2 was Speed 3 Preview at 133.9 days per hour, up 33.6%.

Cargo 2 is the base-game speed reference for this campaign. It includes the multiplayer fixes for delayed escorts and early loading. It has none of the Speed 1–4 optimizations. We did not separately time an untouched retail executable. These results measure the January 2035 Gorge campaign in single player at **Fastest** on one PC. They do not measure frame rate, network performance or multiplayer speed.

## The original comparison

| Trial | Game days per real hour | Gain over Cargo 2 | Basis |
| --- | ---: | ---: | --- |
| Cargo 2 | 100.3 | Baseline | Measured |
| Speed 1 | 114.1 | +13.8% | Measured |
| Speed 2 Stable | ≈120.6 | +20.2% | Estimated |
| Speed 2 Max | 123.2 | +22.9% | Measured |
| Speed 3 Preview | 133.9 | +33.6% | Measured |
| **Speed 4 Trial** | **≈144.8** | **+44.4%** | **Estimated** |

[Original chart](../evidence/speed/Gorge-speed-comparison.png) · [Values and methods](../evidence/speed/baseline.csv) · [Clock totals by version](../evidence/speed/baseline-clock-audit.csv)

### How to reproduce the chart

**Four measured values.** The [four-version repeat](../evidence/speed/live-windows-OrchardRepeat.csv) alternated versions in the same evolving game. In 1,008 balanced 40-minute windows each version received 10 minutes per window, or exactly seven simulated days across 28 days. Sum the elapsed time for each version. Divide seven days by the total real hours for that version. Use the full precision rate to compute `100 × (rate / Cargo 2 rate − 1)` and round only the final figures.

**Two estimates.** Those versions did not run alongside Cargo 2. To reproduce the chart we applied the measured rate ratio from a separate test to a version that appeared in both. Both sides of each ratio received equal simulated time.

- **Speed 2 Stable.** Multiply the measured Speed 1 rate by `292,541,611 / 276,735,652`. These are pooled timer ticks for Speed 1 and Stable in [Ridge](../evidence/speed/windows-Ridge.csv). The pooled 5.71% increase and the 4.11% median of individual window gains answer different questions.
- **Speed 4 Trial.** Multiply the measured Speed 3 Preview rate by `11,655,813,619 / 10,778,722,715` from the [pooled final tests](../evidence/speed/cross-check4.csv). This gives 144.828 days per hour, or 44.424% above Cargo 2 before rounding. The last change contributed 8.14% relative to Speed 3 in those separate tests.

The estimates assume each relative gain carries over to the earlier workload. The mix of searches changed across runs. The raw 25.664 seconds per day observed for Speed 4 below belongs to a different run from Cargo 2’s 35.899 seconds per day. Directly dividing those times would mix workloads. We had no head-to-head Cargo 2 and Speed 4 run. The variation ranges for the final change do not quantify uncertainty in the whole 44.4% estimate.

We rechecked the original clock records for **6,435 windows** across the four inputs. The per-version totals in every window matched the retained timing tables. The [audit](../evidence/speed/baseline-clock-audit.csv) gives the included minutes, original file hashes and clock totals. [Offline verification](../tools/README.md) recalculates all six chart values from the distributed tables. The raw clock files stay private.

## What each version changed

| Version | Work reduced or preserved |
| --- | --- |
| Speed 1 | Shorter address calculations in unit updates, reuse of the current unit pointer, region and list prefetch, fewer repeated neighbor calculations. |
| Speed 2 Stable | Less repeated unit and map work, preserving full route-grid clearing. |
| Speed 2 Max | Additional timer and direction work plus selective clearing of the route cost grid. The chosen candidate was `Dash`. `Map` was an alternate. |
| Speed 3 Preview | Refined unit modifiers, membership and access checks, region reads, secondary map arithmetic, road tests and prefetch. |
| Speed 4 Trial | Reduced the cost of expanding one eligible naval search cell at a time. Kept existing refresh decisions. |

### Why some earlier test numbers differ

The [initial Speed 1 loads](../evidence/speed/paired-speed.csv) used a 1 January save and separate launches. Their first simulated day took 44.01 s with Cargo 2 and 33.47 s with Speed 1, a 31.5% rate increase. Even [identical-code controls](../evidence/speed/fixed-verify.json) differed in unit visits after reload. The chart uses the four-version repeat instead, with a common workload and seven measured days per version.

The [243 Ridge windows](../evidence/speed/pairs-Ridge.csv) gave median increases of 4.11% for Stable and 10.58% for Max relative to Speed 1. The [January 8 comparisons](../evidence/speed/live-table-Dec27.csv) measured Speed 3 at 8.97% and 8.68% above Max. The chart uses measured Max and Speed 3 rates from the common run. Adding the percentages from the development tests would give a misleading total.

### A failed optimization we discarded

A 1,850 × 760 cost grid contains 1,406,000 16-bit entries. Clearing the full 2,812,000 bytes at every search is expensive when the route touches little of the map. The Max experiment tracks blocks of 16 entries, clears previous touched blocks and initializes each current block before its first read. It abandons the shortcut on an unsupported map, changed buffer, first use or intervening use by another routine.

The first attempt missed other writers. The validation pass caught and restored residue in [235 of 5,979 checks](../evidence/speed/shadow-Summit.json). We discarded it. The revision invalidated the tracking metadata at nine additional clear sites and kept the original clear for alternate users. This covered [380 otherwise missed writes](../evidence/speed/other-writers-Ridge.json) in the validation day. The corrected candidates passed [21,678 full-grid checks](../evidence/speed/shadow-Ridge.json) across the two variants. Only the corrected trial supplied the reported Max timing.

## Why naval routing dominated the slow periods

A 41-day Speed 3 profile timed 745,548 primary route calls. We retained up to two large nontrivial requests per simulated minute, ranked by generated search entries. The [117,990 retained requests](../evidence/speed/trails4-counts.csv) accounted for 86.93% of primary route time. Five ships generated 9,527 large escort searches accounting for 50.29% of **primary route time**. That denominator excludes the rest of the game.

The destination setter frequently discarded a stored route before the reuse check. In a [separate sample](../evidence/speed/paired-PairSea4-groups.csv), all 51,678 incoming stored routes were discarded. In 45,936 consecutive-minute comparisons, the ship, target, positions and selected settings stayed the same. Node counts still changed in 306 comparisons and queue counts in 400. A Philippine patrol boat's route grew from 46 to 53 steps on 17 January at 17:25. See [changed searches](../evidence/speed/refresh4-differences.csv). This is why we kept refreshes and avoided caching by endpoints.

### A useful stress case near Panama

In the profile, [17,665 retained requests](../evidence/speed/crossings4-exact.csv) aimed at (393,369). All returned success, none ended at the requested tile, and 17,597 ended at (394,373). They consumed 52.37% of primary pathfinding time. This overlaps the five-ship figure above. The shares cannot be added.

A separate [permission observer](../evidence/speed/strait4-summary.csv) linked [1,286 large Texas escort requests](../evidence/speed/passage-crosscheck4.json) to selection of the canal waypoint. The Canal Zone access bit was set while the current controller, Panama, denied access to the water. The planner and route finder used different inputs. An endpoint short of the request could still count as success. Other escorts also repeated searches that reached their requested destinations.

In an [isolated access test](../evidence/speed/saved-routes4-groups.csv), none of 420 distinct Panama requests reached the requested tile when the controller denied access. All 420 reached it when access was granted. This test varied access to study the cost of a blocked approach. In a [separate recording-mode comparison](../evidence/speed/saved-routes4-record.json), all 1,036 outputs agreed between versions.

We left passage rights, waypoint choice and randomness unchanged. On the isolated 420-request canal workload, median batch time fell from 2.947 to 1.467 seconds in [ten alternating repetitions](../evidence/speed/panama-time4.csv). The 50.2% saving applies only to these route requests.

## The Speed 4 change

The [naval source](../src/NavalPathfinding.asm) uses a narrow calculation for movement class 10 on an interior cell of the active wrapped world map. Grid edges, possible arrival steps, unsupported map or price conditions, and ambiguous contexts return to the prior implementation.

- Use the same six neighbors in the original order for each column parity. Compute the outgoing price once where valid.
- Skip a non-goal candidate only when an initialized nonzero cost cannot be improved. Preserve passability, permissions, and the earlier grid initialization rules.
- Keep the wrapped distance, signed and truncated arithmetic, equal-cost ordering, closest result, entry materialization and queue limits. A new equal-cost entry retains its original precedence.
- Keep no route result across requests. Ship speed, AI updates, movement costs, orders and the schedule of route requests were left in place.

## Supporting test for the final change

The final paired tests isolate the naval change and supply the ratio used in the Speed 4 estimate. The [plan](../evidence/speed/live-plan4-final.json) used the same 8 January 2035 host save, minute 2,639,520, at Fastest with no new player orders. Each of two loads alternated Speed 3 (`Cedar`) and Speed 4 (`Wake4`) within the same game. Each randomized order was followed by its reverse. The positions were swapped in the second run. Both implementations had identical measurement overhead by design.

| Run | Pairing | Full windows | Measured minutes per build | Speed 3 s/day | Speed 4 s/day |
| --- | --- | ---: | ---: | ---: | ---: |
| [Beacon4](../evidence/speed/live4-Beacon4-windows.csv) | Four 5-minute blocks | 3,024 | 30,240 | 29.019 | 26.550 |
| [Anchor4](../evidence/speed/live4-Anchor4-windows.csv) | Four 7-minute blocks | 2,160 | 30,240 | 26.485 | 24.777 |

Each first day was used for validation. Across the two days 46,934 grid initializations passed. We excluded that time, alignment padding and trailing minutes outside the plan. An earlier attempt at the second run ended after user interaction and an exit-time access violation. We excluded its entire 57,231 minutes and used a complete replacement run. The cause of the exit failure is unresolved.

Elapsed time spans consecutive minute completions, including other simulation work and UI gaps. For each build, divide total elapsed seconds by assigned game minutes and multiply by 1,440. Throughput change is `100 × (old seconds / new seconds − 1)`. Elapsed time saved is `100 × (1 − new seconds / old seconds)`. Weight by assigned minutes across runs. The two builds each simulated 42 measured days.

| Generated entries per minute, averaged across both arms of each window | Minutes, both arms | Speed 3 s/day | Speed 4 s/day | Throughput | Main search time saved |
| --- | ---: | ---: | ---: | ---: | ---: |
| Under 15,000 | 80,300 | 23.686 | 23.361 | +1.39% | 11.99% |
| 15,000 to under 45,000 | 26,316 | 28.577 | 26.961 | +5.99% | 25.92% |
| 45,000 or more | 14,344 | 48.999 | 36.174 | +35.45% | 45.91% |
| **All windows** | **120,960** | **27.752** | **25.664** | **+8.14%** | **33.31%** |

Heavy windows took 11.9% of measured minutes and contributed 72.8% of the observed savings. Excluding all midnight windows yielded +8.35%. The [additional sensitivity checks](../evidence/speed/steady4.csv) found +6.36% after removing each run's busiest 28 hours and +6.61% after removing the busiest fixed week.

The [middle 95% ranges](../evidence/speed/live4-bands.csv) from 4,000 moving-block resamples stratified by run were +6.48% to +9.88% for roughly four-hour blocks and +5.32% to +11.56% for roughly one-day blocks. These describe variation within these runs. Two replicas of Speed 3 in a separate profile differed by 0.67% overall, so small gains during ordinary periods warrant caution.

## What we checked for behavior changes

- In a separate instrumented session, both searches ran on the same request before returning. Of 457,612 inputs, [282,866 eligible multi-entry naval requests](../evidence/speed/paired-FullTide4.json) were compared, covering 1,371,385,471 entries. There were **zero observed mismatches** in status, counts, context and route, active node and priority records, full cost grid or marker storage. Zero- and one-entry requests were excluded.
- Six [controlled suites](../evidence/README.md#speed) supplied another 148,424 comparisons with agreement, including both column parities, access changes, boundaries and ties. Some inputs overlap across suites. A separate [168-case limit check](../evidence/speed/edge4-final.json) included exhausted node and priority pools.
- The [final cargo checks](../evidence/speed/cargo-Speed4Final.csv) matched Cargo 2 in 32 cases. Each mode also [matched 31 routes and 4,027 scheduled visits](../evidence/speed/replay-Speed4Final.json). A [ship replay](../evidence/speed/voyage-ship4final.json) covered 26,904 modeled visits. These are limited regressions.
- A [quiet build](../evidence/speed/tide4-quiet.json) advanced the January save 1,742 minutes and saved it separately. The [recording build](../evidence/speed/tide4-resume.json) reopened it and advanced again. The [later two-player session](history.md#later-multiplayer-session) provides a different kind of evidence. There is no paired benchmark of online speed.

[Reproduction plan](reproduction.md) · [Source notes](../src/README.md) · [Verify the measurements](../tools/README.md)
