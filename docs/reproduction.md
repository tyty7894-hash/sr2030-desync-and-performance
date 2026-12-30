# Reproduction plan for BattleGoat QA

**Start with the aircraft case.** It has a directly observed one-sided pickup, a specific 22-minute window and a negative control that removes only preview visibility. The minimum test is one reserve aircraft, one nearby transport and two simulations with different order-preparation roles.

Use a current internal build and an unmodified control. The identifiers and relative virtual addresses below locate the 12.1.1376 observations only. Locate the corresponding functions in source on any other build. The field names describe observed behavior.

See the [implementation guide](implementation.md) for the changes included in the final trial and the checks that depend on one another.

## Test setup

1. Start two peers from one transferred save. Confirm build, data, scenario, difficulty, seats, speed, command delay, simulation minute, ordered live identities, next ID and random state before input. Keep the normal sync checks active. The historical fixture used a 25-minute command delay.
2. Give the AI on one machine authority to prepare an order. Record submission and receipt separately. Compare staged state on the issuing PC with the receiving queue. Start before the preview and keep a rolling record through the first differing update.
3. Run the same case with the implementation change enabled on both peers. Repeat with the issuing role reversed where supported and with local UI preview and AI preparation paths. Restore the same initial state between variants.
4. Verify that each test actually reached its decision. A run in which no ship scanned a pending passenger or no target retired before execution cannot validate that fix.

## A. Pending deployment and automatic loading

| Input | Aircraft case | Land case |
| --- | --- | --- |
| AI owner | Philippines, 213 | Brazil, 239 |
| Cargo | Three OV-10 Bronco Upgrades at (1571,341) | SS-80 ASTROS `0x014E594E` at (608,527) |
| Transport | LST-542 `0x8000EE87` at (1571,342) | L-3005 `0x8000F85E` at (608,528) |
| Scan and due minute | 2,629,086 and 2,629,108 | 2,242,292 and 2,242,309 |
| Expected pre-deployment state | No carrier link, attached missiles retained | No carrier link, no ship route for this passenger |

The three aircraft and their weapons were `0x01024256 / 0x80040C5F`, `0x01105E35 / 0x8004383B` and `0x0121A961 / 0x8004076D`. The carrier already had two other passengers. See the [link table](../evidence/cargo/aircraft-links.csv).

1. Queue deployment and movement for a reserve unit at the port. Deliver the same future commands to the other peer. For the aircraft use the [recorded batch](../evidence/cargo/orders.csv). The land sequence was deploy `0x112`, full order `0x164` with mask `0x40000` to (519,536), then short order `0x161` with value 1. Serials ran from `0x014F7B2F` through `0x014F7B31`.
2. Before those commands are due, make the transport inspect its own tile and adjacent tiles. Record the full candidate list in order, including whether each unit is active in the simulation or visible only through a preview. Record every accepted link and weapon retirement.
3. On the uncorrected path, check whether only the issuing side boards the reserve candidate. Repeat after excluding just the preview from that scan. Also test unarmed aircraft. Removing weapons alone did not correct the early pickup.
4. Run the queued commands. Compare their selected units, order flags, routes, carrier membership in both directions, attached weapons and the ordered update list for the following minute. In the observed aircraft replay both corrected seats took the direct flight path. In the corrected artillery case both took the land route.

**Pass conditions.** Both peers wait until deployment. Both still load a valid, active waiting passenger exactly once. Exercise moving cargo, a full hold, an existing passenger, two competing transports, a cancelled order, an invalid record and a save during preparation. Confirm normal game rules and matching results on both peers after every branch. The additional cases form a proposed acceptance suite. See [tested aircraft cases](../evidence/cargo/air-replays.csv) and [land cases](../evidence/cargo/land-replays.csv) for completed coverage.

## B. Escort whose target retires

1. Create a temporary merchant landing craft carrying one unit. Queue a reserve ship's full escort order for that craft with mask `0x80000`. The example used region 172, ship `0x0142D366`, merchant `0x80052659`, cargo `0x011F8569` and request `0x0149657A`.
2. Deliver the numeric order to the other peer, then unload and retire the merchant before the order becomes due. The historical dispatch was at 05:54 on 18 December 2033. Check the order's stored object reference and numeric target separately at execution.
3. Compare lookup order, whether the target is still live, assigned target ID and escort bit after the first ship update. In the stock reconstruction the host kept the bit and the guest cleared it. Repeat after clearing only the sender's cached reference in the test fixture.
4. Resolve the ship and target by ID in the same order at execution on both peers. Repeat with a live target, an absent target, a different occupant of the same slot, prior target lookup and retirement just after execution.

**Pass conditions.** Both peers reject a retired target consistently, keep a valid escort active and agree on the initial route and next movement. Check active escorts separately when targets retire later. Compare the link and escort bit explicitly. The standard unit checksum missed both in this test.

## C. Recipient identity and reload

1. In a diagnostic fixture, first give both PCs the same Bulgarian spy. Run a full and short Recon order with the same recipient, then confirm the same owner, design, active order and outcome on both PCs. Keep issue, lookup, order write and mission result as separate observations.
2. Reproduce the [08:48 case](../evidence/spy/recon-dispatch.csv). Arrange the same ID `0x80050EFC` on both peers, with host owner 139 and design 349 and guest owner 104 and design 680. Begin with active order zero. At minute 2,038,128 issue the due commands `0x164` and `0x161` from owner 139 with short order 61. Both sides wrote 61 in the recording. Verify whether the guest selects a unit without spy capability and whether the execution path later rejects it.
3. Repeat with two spies of different owners, a deleted ID and a legitimate transfer. Include a group merge without allocation and a split with allocation. Compare creation sequence, owner, design, flags, parent and capability. Check whether a later snapshot hides a transient assignment.
4. Starting from equal worlds, replay the ship cases above. Record ordered visits, both random words, captures, returns, merges, academy decisions and all new IDs. Preserve both histories at the first difference. A normal ending strength or matching next ID can conceal different groups.

**Diagnostic goal.** Detect a recipient conflict before applying a wrong-unit order and preserve both states for coordinated recovery. Silently dropping an order on one peer can deepen the split. This is a proposed safeguard. Our trials did not add a spy-specific rule.

For recovery, back up both originals, load one host copy with **Always Transfer**, and verify the seat assignment and pending order policy after the command delay. For example, the January save contained a queued control change for Nigeria at 01:16. The [isolated multiplayer load loop](../evidence/cargo/load-order-gate.csv) skipped insertion, but the full lobby and post-load paths deserve a separate test. Use a fresh save name.

## D. Route equivalence and speed

Use the [timing protocol](performance.md). On the same request, compare success, returned endpoint, step order, costs, live queue entries, closest candidate, marker state and grid contents. Include blocked passage, changed rights, ties, map edges, a goal on the next step and queue limits. A success return alone is insufficient. A route can end short of its requested tile. Compare speed only after equivalence checks pass.

For a direct follow-up benchmark, alternate the build with only the desync corrections and the full Speed 4 candidate on the same campaign. Keep validation overhead, speed setting and input constant. Give both versions the same number of simulated minutes, swap their order and report game days per real hour. Retain an untouched retail control if available. The [existing chart](../evidence/speed/Gorge-speed-comparison.png) uses Cargo 2 as the baseline and estimates Speed 4 from separate trials.

## Locations in the 1376 Windows image

| Area | Relative virtual address or record field |
| --- | --- |
| Local preparation and receiving queue | `0x4C4D70`, `0x4C4DB0`, receive `0x6CA370` |
| Deployment preview and port insertion | `0x7B4CE0`, `0x7B5626`, `0x72DEE0`. Live deployment near `0x7B3065` |
| Passenger eligibility | Live reserve at unit `+0x1CC & 1`, pending at `+0x178 & 0x400`, preview reserve at `+0x214 & 1` |
| Scan and link | Neighborhood `0xACCA82`, candidate `0xACCFA4`, link `0xAF8392` |
| Escort dispatch | Remote reference clearing `0x4C518F`, ship and target `0x4C844E`, `0x4C8475`, live lookup `0xBFBF00` |
| Merchant and follower | Retirement from `0xB42A84`, follow check `0xB1AC74`, clear `0xB1AE57`. Link `+0x1A8`, movement mask `+0x1B8` |
| Route refresh | Setter call `0x91318F`, discard `0x7EBB4B`, route test `0x913230`, escort request `0x917E04` |
| Primary map search | Entry `0x6D8C20`, candidate step `0x6D90F8`, regional access `0x6D95F2`, final approach near `0x6D9CD7` |

## Capture the first difference

For each update record the minute, phase, visit ordinal, issuing side, order serial and due time, recipient and target identities, owner, design, retirement state, live and preview flags, parent and child links, weapon changes, route inputs and result, next ID, and both random words before and after. For replay, keep the most recent matching checkpoint and both first-failure saves from the same minute.

Compare stable IDs across peers. Resolve addresses inside their own process or save first. Keep thread-local metadata, preview bookkeeping and diagnostic counters separate from shared decisions. If a warning appears, pause before reload and preserve the logs before another launch overwrites them.

[Incident analysis](desyncs.md) · [Source notes](../src/README.md) · [Offline tools](../tools/README.md)
