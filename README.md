# Supreme Ruler 2030 multiplayer desyncs and late-game speed

**Independent player investigation · Shattered World · Windows 12.1.1376**

In our two-player Shattered World campaign, a ship loaded three reserve aircraft on the host **22 game minutes before deployment**. Both computers then ran the same orders. One moved the ship with the planes aboard. The other flew the planes directly. This is the first case we recommend testing on a current build.

[Five-page brief](docs/BattleGoat-brief.pdf) · [Plain-language explanation](docs/what-happened.md) · [QA steps](docs/reproduction.md) · [Evidence index](evidence/README.md)

**For BattleGoat engineers** · The [implementation guide](docs/implementation.md) connects each change to its source and regression tests. Start with the [automatic loading rule](src/Cargo.asm) and [escort lookup](src/follow.asm).

## What we found and changed

Ireland hosted the Gorge campaign, Nigeria joined and orders had a 25-minute delay. In the three incident recordings, both PCs ran the same **493,869 ordinary commands** on their due minutes. We compared the state each command encountered by lining up recordings, daily checks and independent saves.

| Finding | What we tried | What the evidence shows |
| --- | --- | --- |
| [Early pickup of land units and aircraft](docs/desyncs.md#cargo) | Excluded reserve units visible through a local deployment preview from automatic loading until deployment. | The replays prevented one early artillery pickup and three early aircraft pickups. An eligible waiting unit could still board. |
| [Delayed escort order](docs/desyncs.md#escort) | Looked up the ship and its target by live ID when the order ran. | 14 of 40 modeled pairs disagreed in stock code. All 40 agreed in the trial, including valid targets. |
| [Spy losses and orders reaching the wrong unit](docs/spies.md) | Traced orders to their recipients. Used **Always Transfer** to recover from the host save when the two worlds had already diverged. | In one recording the same Recon order reached a Bulgarian spy and a North Caucasus garrison. Earlier saves contained 67 cases of non-spies holding spy orders. We made no separate change to spy behavior. |
| [Slow unit updates and repeated naval searches](docs/performance.md) | Reduced repeated calculations, kept route refreshes and preserved movement rules. | All 282,866 eligible same-request naval comparisons agreed on the checked outputs. See the speed comparison below. |

**Did transports explain the spies?** In the aircraft case, early boarding preceded different spy merges. In the escort case, the ship differed before any one-sided spy capture. The land case showed early boarding with matching captures and splits. The earliest spy incidents lack the paired recording needed to identify their first cause. [Follow the evidence](docs/spies.md).

## Simulation speed against Cargo 2

We used **Cargo 2** as the base-game speed reference. It includes the desync fixes and predates all four speed changes. At Fastest on one PC, Cargo 2 measured **100.3 game days per real hour**. The original chart estimates **144.8 for Speed 4 Trial, a 44.4% gain**. The largest gain measured directly alongside Cargo 2 was **33.6%** with Speed 3 Preview.

![Original Gorge campaign comparison of game days per hour against Cargo 2. Speed 2 Stable and Speed 4 Trial are estimates.](evidence/speed/Gorge-speed-comparison.png)

The striped bars use ratios from separate trials. We did not time an untouched retail build, run Cargo 2 and Speed 4 together or measure online speed. [Chart values](evidence/speed/baseline.csv) · [How we calculated them](docs/performance.md) · [Timing audit](evidence/speed/baseline-clock-audit.csv)

## Later multiplayer play

The players confirmed **Speed 4 Trial on both PCs** for the 28 December 2026 session. The [host log](evidence/history/checks-2135-2299.csv) shows both daily checks passing on **165 consecutive turns**, 2135–2299, with no sync errors. It identifies build 1376 and player 8. It does not name the launcher. No paired recording is available for that session.

This result covers one campaign. We cannot tell how often each trigger recurred, whether all fields agreed or whether newer builds behave the same way.

## For engineering review

1. [Reproduce the cases](docs/reproduction.md) from a common starting state. Monitor the first unequal update and the unit that actually receives each order.
2. [Review the timelines](docs/desyncs.md), [spy findings](docs/spies.md) and [investigation history](docs/history.md). All event dates use the game clock unless identified as real dates.
3. [Inspect the selected trial source](src/README.md) and [benchmark protocol](docs/performance.md). The game's sync checks stayed enabled throughout the trials.
4. [Verify the results](tools/README.md) with `python tools/verify.py`. No game installation, network or third-party packages are needed. Open the [save checker](tools/compare-saves.html) locally after extraction.

This is independent player research for engineering review. The included code consists of selected trial source excerpts. This repository has no installer and contains no game executable, assets, player saves, raw logs, recordings or binary patches. The [evidence index](evidence/README.md) identifies the retained results and their sources.
