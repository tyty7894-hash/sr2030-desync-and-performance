# Spy orders, captures and unit identity

**The spy discrepancies were real.** We saw different captures, groups merging at different times and spy orders reaching ordinary units. These are three different outcomes. In two well-recorded incidents the first ship discrepancy came earlier. The evidence for the older failures starts too late to attribute every spy problem to transport.

**What changed in the trials?** We corrected early automatic loading and delayed escort lookup. We used a shared host save for recovery. We made no separate change to spy missions, capture odds, academy logic, random draws, unit numbering or the general order dispatcher. A peer can still select the wrong unit if its local ID table already differs. We recommend testing that condition separately.

## One order, two recipients

On 16 November 2033, the two PCs resumed from [different starting states](../evidence/spy/restart-saves.json). At 05:36 both counters read 331,568. Yet [18 shared IDs](../evidence/spy/identity-conflicts.csv) already referred to different owners or designs. Another 1,376 matching identities differed in the selected unit bytes. The random state and update schedule disagreed from the first recorded minute.

At **08:48**, both PCs processed the same Bulgarian full order and short order, serials `0x0147AA61` and `0x0147AA62`. The [recorded lookup and active order](../evidence/spy/recon-dispatch.csv) show what happened.

| Field | Ireland, host | Nigeria, guest |
| --- | --- | --- |
| Unit number requested and selected | `0x80050EFC` | `0x80050EFC` |
| Owner and design at 05:36 and at dispatch | Bulgaria, 139 · Spy, 349 | North Caucasus, 104 · Garrison, 680 |
| Active order at 05:36 | 0 | 0 |
| Spy capability at dispatch | Yes | No |
| Active order written at 08:48 | 61, Recon | 61, Recon |
| ID counter alongside the order | 331,621 | 331,626 |

**Assignment is confirmed. Mission execution is unproven.** The recorded order change shows the garrison received the Recon value. The separate spy capability check failed for all 67 non-spies in the earlier tests. Treat a stored order, an attempted action and the result of a mission as separate observations.

At 07:44 the [reverse case](../evidence/history/different-recipients.csv) had already occurred. ID `0x80050EF1` selected a North Caucasus garrison on the host and an Ontario spy on the guest. Later, [four lookup records](../evidence/spy/one-sided-lookups.csv) show only one side finding the requested Bulgarian IDs. These counts include both parts of an order.

By 00:51 on 17 November, the [conflict count had reached 105](../evidence/history/restart.csv). Neither save had a non-spy holding a spy order at that pause. The 08:48 ID was absent from the eligible unit list on both PCs. An end-save scan alone would have missed the assignment.

### How to read this recording

The [restart comparison](../evidence/spy/restart-recheck.json) covers 1,155 minute updates plus one daily frame. The 2,657 ordinary command records on each PC matched and ran on time. They are separate from the 493,869 in the three later incident comparisons.

In this recording, event 10 contains the command. Event 11 includes arguments and a final word with the local unit counter. Comparing the complete event yields 159 unequal frames. Comparing the first seven words yields zero. We retained both results. Events 12 and 13 record short and full recipient lookups. Event 27 records the order write. The selected design and owner, plus the active order after lookup, distinguish the failure from a different network command.

## What the earlier saves establish

At turn 670, after 14 passing turns, the host alone reported the capture of English, Roman and Cuban spies. All three IDs were still present on the guest in a later save. In [13 paired capture reports](../evidence/spy/capture-impact.csv), the side reporting the loss also showed the lower intelligence component for that owner. The reports cannot isolate a financial effect or tell us which event started the drift.

| Paired save | Non-spy with a spy order | Same ID held by spies of different owners |
| --- | ---: | ---: |
| 672 | 10 | 8 |
| 791 | 35 | 11 |
| 879 | 22 | 17 |
| **Total across saves** | **67** | **36** |

These are cases across snapshots. They need not represent distinct units, completed missions or separate desyncs.

- In the [67 non-spy cases](../evidence/history/wrong-recipients.csv), the host had a spy at the same ID and the guest had a different design. In 47 cases the two records shared a nonzero action minute. The [36 other cases](../evidence/history/cross-owner-spies.csv) involved two spies, so checking capability alone would miss them.
- The original disputed orders had left the queue. We [reconstructed 103 inputs](../evidence/spy/dispatcher-replay.csv) from saved fields. They reproduced the assignments. This tests a mechanism with inferred inputs. The November 2033 recording supplies direct evidence of a later occurrence.
- We also retained [two original queued Recon orders](../evidence/history/queued-recon-controls.csv) between turns 641 and 642. In the [controlled ID swaps](../evidence/history/recipient-id-controls.csv), the selected unit followed the requested number even when the identity holding that number changed.
- A [controlled test](../evidence/history/schedule-replay.csv) reversed the order in which two spies received random draws. The outcome changed from one capture to none, even though the final generator state and counter matched. The historical visit order is unknown.

## How small differences grow

A group can split and consume a new ID, return and merge with another group, or be replaced. An [academy comparison](../evidence/spy/academy-branches.csv) shows how 49 versus 50 agents can lead to a different decision if evaluated. These rows are predictions from saved state. Group count and total strength also measure different things. At turn 791 the two sides had 3,091 versus 2,795 groups, yet nominal strength differed by only five.

Spies share the numbering sequence with other units. In the November 2033 restart the first new counter gap came at 07:16, when the guest created four extra garrisons. Across the whole recording the host made 220 automatic assignments and the guest made 208. Their [net difference](../evidence/history/counter-breakdown.csv) was nine garrisons and three spy splits. There were also 30 other [counter writes](../evidence/spy/all-counter-stores.csv) on each side. Equalizing the next number cannot repair an existing ID conflict.

## Did a ship diverge first?

| Incident | Earliest relevant difference | Spy evidence |
| --- | --- | --- |
| [Escort](../evidence/escort/milestones.csv), 18–20 December 2033 | Ship sample at 05:55 on the 18th. Schedule at 00:34 on the 19th, random state at 00:58. | The first of [three one-sided captures](../evidence/spy/one-sided-captures.csv) came at 01:47 on the 19th. The original target pointer was unavailable. The retired-target mechanism comes from a replay. |
| [Land cargo](../evidence/cargo/land-events.csv), 7–8 April 2034 | A Brazilian artillery unit boarded 17 minutes early on the host. | Both recordings agreed on 35 captures, 490 splits and 404 return merges. Both ended with 2,811 groups. A transport desync can occur without different spy outcomes. |
| [Aircraft](../evidence/cargo/air-events.csv), 31 December 2034 to 1 January 2035 | Three host-only pickups at 18:06. The next update had three fewer entries on the host. Random values first differed at 18:25. | The 205 captures and 2,166 splits matched. [Return merges](../evidence/cargo/spy-merges.csv) differed at 20:34, 22:30 and 00:49. The saves showed 2,622 versus 2,621 groups with nominal strength 3,900 on both PCs. |

The [three ending save pairs](../evidence/history/paired-recheck.json) all had zero conflicting shared identities and zero non-spies holding spy orders under our test. The timing supports a downstream explanation for the later spy outcomes. Those runs do not establish that early pickup created the ID conflicts in the older saves.

## Recovery and a test for BattleGoat

At turn 879 there were 200 conflicting shared IDs and 22 misplaced spy orders on the guest. After [Always Transfer](history.md#how-we-resumed-play), each side had 75,707 eligible units, no conflicting IDs and no misplaced orders in the checked fields. The reload preserved the host’s history. It did not reconstruct the missing guest history or remove the conditions that can cause future divergence.

For QA, record the first moment that owner, design or creation history differs at a shared ID. Compare the unit resolved at issue and at dispatch, then the actual write and mission outcome. Include a same-design, different-owner control. Preserve both states before deciding how to recover. A rule that silently drops the order on only one PC could widen the disagreement.

[QA plan](reproduction.md) · [Ship timelines](desyncs.md) · [Source scope](../src/README.md) · [Offline checks](../tools/README.md) · [Overview](../README.md)
