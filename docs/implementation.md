# What went into the final trial

**Speed 4 Trial kept both multiplayer corrections and the earlier speed work.** It ran as a single test build on each PC, with the normal synchronization checks enabled. The steps below describe how the changes fit together for an engineer working in the game source. All identifiers refer to the Windows 12.1.1376 investigation.

The [16 source excerpts](../src/README.md) preserve the logic we authored. They rely on game functions, symbols, data and calling conventions that are outside this repository. We excluded the launcher, binary edits and game files. The offline tools let reviewers check the measurements without installing the game.

## 1. Establish the multiplayer baseline

| Decision point | Change and limits | Regression to check |
| --- | --- | --- |
| A delayed escort order takes effect | [Escort resolution](../src/follow.asm) uses a live lookup of the escort ship first, then the target. Apply only at execution of a multiplayer full order with the exact escort mask and both IDs present. Bypass saved local object references. Keep the ordinary missing-target behavior. | [Lookup tests](../evidence/escort/offline-lookup-tests.csv) cover retired, absent and live targets. Check the link and escort flag explicitly. The unit checksum can agree while both fields differ. |
| A ship scans for a passenger | [Cargo 2](../src/Cargo.asm) skips a land or aircraft candidate still in live reserve, pending deployment and locally previewed as active. Check design and exclusions. Keep walking the list using the successor saved before the decision. All ordinary boarding and capacity checks still apply. | [Land](../evidence/cargo/land-replays.csv) and [aircraft](../evidence/cargo/air-replays.csv) fixtures cover a pending preview and legal loading. Check carrier links, attached weapons, the first route and the next update list on both PCs. |

Cargo 1 covered land units. Cargo 2 extended the same decision to aircraft. The two fixes together define the baseline used in the [original speed comparison](performance.md). There was no need to disable warnings or change the network delay.

The eight placeholder bytes in the cargo excerpt stand for the original candidate load. That instruction and the caller’s saved successor matter. In a source port, use the live candidate and advance the original traversal. The recording-only counters must stay outside shared simulation decisions.

## 2. Add the performance changes in order

| Measured version or internal name | What changed | What must stay consistent |
| --- | --- | --- |
| Speed 1 · `AheadRegion` | [Regions](../src/regions.asm), [terrain](../src/terrain.asm), simpler address calculations and prefetch during unit updates. | Clamp lookahead to a valid list entry. Fetch the current unit from the live list when it is visited. Preserve read and callback order. |
| Speed 2 Stable · `PaceLoop` | [Schedule](../src/schedule2.asm), [neighbor calculations](../src/neighbors2.asm) and [direction tests](../src/masks2.asm). | Preserve timers, visit order, edge wrapping and the full cost-grid reset. Stable was a comparison candidate. |
| Speed 2 Max · `DashLoop` | Additional unit and map work plus [selective cost-grid clearing](../src/sparse2.asm). This is the branch carried forward into Speed 3. | Track first reads of each 16-entry block, invalidate shared workspace metadata at all other writers and keep the full clear as fallback. |
| Speed 3 Preview · `Cedar` | [Modifier](../src/bonus3.inc), [rights](../src/rights3.inc), [membership](../src/members3.asm), [region](../src/region3.asm), [secondary cell](../src/cell3.asm), [road](../src/junction3.asm) and [list](../src/stream3.asm) work. | Preserve external reads, rounding, permissions, iteration order and the first matching live ID. The region variant was 3. Historical list addresses serve only as prefetch hints. |
| Speed 4 Trial · `Wake4` | [Naval search](../src/NavalPathfinding.asm) variant 4 handles one eligible cell at a time. | Keep refresh frequency, ship speed, access checks, tie ordering, closest endpoint, queue capacity and fallback calculations. |

The [recorded selections](../evidence/speed/trial-selections.json) show the choices used in the four timing runs. The fields are internal trial options. The `stock` flag in the Cargo 2 row selected the Cargo 2 reference directly, bypassing inherited speed options. The final two runs swapped order. Within each, the Cedar and Wake4 rows differ only in the name and the naval variant.

### The grid fix needed more than a faster clear

The first experiment left data from other users of the same buffer. We discarded it after [235 nonzero checks](../evidence/speed/shadow-Summit.json). In the corrected implementation, each alternative grid user still clears the whole buffer and invalidates the optimization. The next primary search must also clear the entire buffer. The historical build had nine additional clear sites, eight in navigation and one in a map-wide operation. A port should inventory all writers in the target build.

Restrict selective clearing to the expected scheduler scope, map, buffer, fill value and size. The 1,850 × 760 grid contains 1,406,000 two-byte costs in 87,875 blocks. Reset all tags for the next search, erase blocks used in the previous search and zero a block before its first cost read. On scope exit or a buffer change, discard tracking state. The [other-writer check](../evidence/speed/other-writers-Ridge.json) found 380 cases the old tracking would have missed. The [corrected validation](../evidence/speed/shadow-Ridge.json) passed 21,678 checks.

### The naval step relies on valid grid data

Use the shortcut only for movement class 10 on the supported wrapped world grid, away from the boundary and possible arrival. Check the price context before using a shared outgoing price. Examine the six neighbors in the original order for the current column parity. Skip a non-goal neighbor only if its current initialized cost cannot be improved. Use the original path on uncertainty. Repeated requests still run even when their endpoints match.

## 3. Verify behavior and recover existing saves

1. Start both PCs from one transferred save with matching builds, assets, seats, command delay and recording mode. The original trial used separate quiet and recording versions with the same gameplay changes. Both players confirmed Speed 4 Trial in the [later session](history.md#later-multiplayer-session).
2. [Exercise the ship cases](reproduction.md) with both issuing roles. Confirm that the intended decisions actually ran. Compare the first differing update as well as the daily checks.
3. [Check dispatch separately](spies.md). Owner, design and creation history can differ at a shared ID. No spy-specific patch, counter reset or general command filter was part of the trial. For an already divergent campaign, keep both originals and use **Always Transfer** with the chosen host backup.
4. Run the [route equivalence tests](performance.md#what-we-checked-for-behavior-changes) before measuring speed. The [final regression](../evidence/speed/replay-Speed4Final.json) retained all 32 cargo results and matched 31 routes and 4,027 scheduler visits in each mode. The [paired searches](../evidence/speed/paired-FullTide4.json) matched on 282,866 eligible requests.
5. Run `python tools/verify.py` and `python tools/test_readers.py` in an extracted copy to verify the retained evidence. These checks do not run the game. A current-build port still needs independent testing.

[Overview](../README.md) · [Trial source](../src/README.md) · [Incident timelines](desyncs.md) · [QA steps](reproduction.md) · [Speed comparison](performance.md)
