# Investigation history and recovery

This is a record of one campaign with several restarts. Some observations come from different attempts at the same game dates. A host log records when the game detected a difference. A save comparison tells us what still differed at the pause. A paired recording can put those changes in order.

## From the first warnings to a repeatable test

| In-game checkpoint | Evidence and decision |
| --- | --- |
| Turn 206 and later saves 224 / 231 | An early warning included seven unit discrepancies and 121 regional check differences across 84 records. At 224 four checked unit records differed, all in Myanmar. At 231 the count was 107. The later saves cannot date the original change. |
| Turns 641–646, October 2031 | All 72,090 comparable units matched in the selected bytes at 642. At 645, six of 72,191 differed. A Myanmar truck had a ship on the host and a land route on the guest. The two random words, counter and spy totals agreed. A separate turn 646 attempt showed the same truck with another host ship. |
| Turns 669–672, November 2031 | The checks passed on turns 656–669. At 670 the host reported 72,670 eligible units against 72,671. The first well-supported spy outcomes were three host-only losses. In the later 672 pair, 101 shared IDs referred to different owners or designs and another 5,044 matching identities differed in the checked bytes. |
| Turns 683, 791 and 793 | More incidents included count discrepancies and wide regional drift. Turn 791 was already heavily divergent. Different capture times matter when comparing the log to a later save. |
| Turn 879, May 2032 | The allocation counters differed by 1,730. There were 200 conflicting shared IDs, another 62,287 records with altered checked bytes, and 22 non-spies with spy orders on the guest. After transfer, 75,707 eligible records per side matched in the measured fields. |
| Turns 917, 922 and 1023 | Further paired saves agreed on the inspected fields. This showed that recovery was possible, with no guarantee of continued agreement. |
| Turns 1415–1416, November 2033 | An initial file comparison and later recordings [identified an inherited mismatch](../evidence/history/restart.csv). At 05:36 the counters matched, but 18 shared IDs already conflicted and another 1,376 records differed. By 00:51 the next day the identity conflicts reached 105. |
| Turns 1449, 1558 and 1826 | In three separate sessions with shared starts, paired traces isolated the delayed escort, land pickup and aircraft pickup cases. The [incident report](desyncs.md) separates each direct observation from its replay. |
| Turns 2135–2299 | Both checks passed on every turn captured in the later host log. See the session notes below. |

[Historical paired saves](../evidence/history/paired-audit.csv) · [Warning counts](../evidence/history/first-checks.csv) · [Myanmar routes](../evidence/history/transport-routes.csv) · [Reloaded transports](../evidence/history/reload-transports.csv)

## Why the spies mattered

The [full spy investigation](spies.md) distinguishes captures, changes in group membership and orders reaching the wrong unit. The 08:48 [Recon assignment](../evidence/spy/recon-dispatch.csv) is direct evidence from a later restart. The earlier save comparisons below have different limits.

On 1 November 2031, the host logged losses of English, Roman and Cuban spies at 03:24, 10:10 and 10:13. Their IDs were `0x8002D141`, `0x80029E5D` and `0x80026197`. All three were still present on the guest in the later pair. The [checkpoint reconstruction](../evidence/history/capture-timing.csv) gives candidate inputs. It cannot reconstruct every draw in that session.

A [controlled two-spy test](../evidence/history/schedule-replay.csv) changed which unit received the first draw. The original order produced a capture and reversing it produced none, even though both tests ended with the same random state and ID counter. This explains how an end-of-minute comparison can overlook an earlier difference. It does not show that these historical visits ran in reverse.

After a capture, a new group can consume an ID while merging agents into an existing group may consume none. Garrison creation can shift the same counter. In the November 2033 restart, [nine net extra garrison allocations and three spy splits](../evidence/history/counter-breakdown.csv) accounted for the host's 12 extra increments. At 07:44 the ID `0x80050EF1` selected a North Caucasus garrison on the host and an Ontario spy on the guest. The [recipient records](../evidence/history/different-recipients.csv) show how the disagreement propagated.

Across saves at 672, 791 and 879, [67 non-spies](../evidence/history/wrong-recipients.csv) carried orders matching a spy at the same ID on the other side. Another [36 cases](../evidence/history/cross-owner-spies.csv) involved spies with different owners. Reconstructed order inputs reproduced the assignments. The original disputed orders had left the queue. Two [unmodified pending Recon controls](../evidence/history/queued-recon-controls.csv) corroborated the dispatch path. Receiving an order and successfully performing that mission are separate decisions.

We left the random generator, ID allocation and spy rules alone. Resetting the counter would leave conflicting existing identities in place. Removing a country would not address the same pattern in other regions.

## How we resumed play

1. Pause at the first warning. Save independently on both machines at the same simulated minute. Keep the host log and rotating autosaves before another launch.
2. Back up the host's chosen checkpoint. Use identical builds, assets and diagnostic settings on both PCs. In the lobby, clear **Use Savegames from Players** so it reads **Always Transfer**. Both players should use that one host file.
3. Confirm the date, both human seats and the initial state. Check again after the 25-minute delay. A saved control command may be treated differently by different load paths.
4. Continue under a fresh save name. If the state separates again, retain both recordings before reloading. For rollback, restore the prior version on both PCs and reload the host backup.

On the turn 879 reload, both copies created seven transports and agreed with one another. Reload changed the pending queue and random state. A shared reload retains the host's history and can change the next sequence of events. It cannot reconstruct the world that would have existed without the original discrepancy.

## Later multiplayer session

The players confirmed that both machines used **Speed 4 Trial** during the session played on **28 December 2026**. The host log identifies Windows 12.1.1376 and the same campaign seed. Its [165 rows](../evidence/history/checks-2135-2299.csv) span turns 2135–2299 without gaps. Each has one Type 2 unit pass and one Type 3 regional pass for player 8. There were 330 pass messages, no sync error lines and no unassigned errors.

We also compared the local quiet Speed 4 program's [file digest](../evidence/history/source-identities.csv) with the [tested version](../evidence/speed/replay-Speed4Final.json). They matched. The log itself does not name the program, and a file on disk cannot prove which executable ran on each machine.

The [latest host snapshot](../evidence/history/later-host-saves.json) is dated 19 April 2036 at 12:18 in the game, with 148,638 unit records and 114,416 eligible units. The reader found no unresolved carrier links among eligible units and no non-spies with spy-only orders under the tested rule. This is a local plausibility check. There is no matching guest save or diagnostic pair for that endpoint in this review.

The clean interval is useful field evidence. It cannot establish that the original triggers recurred, that every field agreed, that the changes prevented any specific number of warnings, or that a newer retail release behaves the same way.

[What changed](../src/README.md) · [Reproduction plan](reproduction.md) · [Performance tests](performance.md)
