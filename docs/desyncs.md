# Where the simulations separated

The most reproducible fault is an automatic transport scan that sees a future deployment in one simulation. A separate escort failure involves a target disappearing during the command delay. Both mechanisms can produce different results from the same commands.

The evidence comes from Shattered World, campaign **Gorge**, seed `1631898638`, Windows **12.1.1376**. Ireland (168) hosted and Nigeria (8) joined. The command delay was 25 game minutes. Times below are simulation times. Three independent recording pairs were matched to six end saves. See the [save recheck](../evidence/history/paired-recheck.json) and [input fingerprints](../evidence/history/source-identities.csv).

| Session ending | Capture configuration | Minute frames per PC | Daily frames | Matching ordinary commands per PC |
| --- | --- | ---: | ---: | ---: |
| [20 Dec 2033](../evidence/escort/escort-recheck.json) | Compact observation | 28,800 | 20 | 73,789 |
| [8 Apr 2034](../evidence/cargo/land-recheck.json) | EscortTrial | 30,240 | 21 | 75,713 |
| [1 Jan 2035](../evidence/cargo/air-recheck.json) | Cargo 1 with escort correction | 146,136 | 102 | 344,367 |

The trace recheck matched order records, argument records and command digests frame by frame. Each ordinary command ran in its due minute. The tables describe processing at each end. They do not measure packet loss or prove that all possible command paths were covered. A matching command can still reach a different recipient or encounter a different passenger list.

## Cargo

### Three aircraft boarded 22 minutes early

**Observed in multiplayer.** The [daily comparison](../evidence/cargo/sync-history.csv) passed on turns 1725 through 1825. On 31 December 2034, an AI Philippine LST-542 (`0x8000EE87`) was adjacent to a port. Only Ireland recorded the following three assignments. These were the only unequal cargo assignments in the recording after separating local visit and random context.

| Time | Ireland, host | Nigeria, guest |
| --- | --- | --- |
| 18:06, minute 2,629,086 | Three OV-10s assigned to the ship. Zero ordinary commands this minute. | No assignments. Zero ordinary commands. |
| 18:07 | 108,654 scheduled slots | 108,657 scheduled slots |
| 18:25 | First observed difference in the random state after unit updates | Same unit ID counter as host |
| 18:28, minute 2,629,108 | The 19 orders produced carrier-linked movement and a ship route. | The same 19 orders produced direct flights. |
| 20:34 and 22:30 | Irish spy groups stayed separate. | Two Irish spy groups merged. |
| 1 Jan, 00:00, turn 1826 | 97,960 eligible units | 97,958 eligible units |
| 00:49 | One Irish group merged. | No corresponding merge. |
| 00:51 save | 97,968 eligible units. The aircraft were aboard. | 97,967 eligible units. The aircraft were at (1572,360). |

[Event timeline](../evidence/cargo/air-timeline.csv) · [Aircraft and weapons](../evidence/cargo/aircraft-links.csv) · [19 orders](../evidence/cargo/orders.csv) · [Spy merges](../evidence/cargo/spy-merges.csv)

**What the replay added.** A local deployment preview put the reserve planes on the port's tile list. The receiving side queued the same future orders without adding those candidates. On the issuing side the scan could pick up aircraft while they were still in live reserve. Each boarding also retired an attached P3T Sea Eagle in the replay. The host end save lacks the three weapons. All three survive on the guest. The preview flags and the exact retirement instructions were inferred from the replay, not recorded directly in the historical run.

The weapons take scheduled slots even though they do not count in the daily unit total. Their removal and the three later merges account for the host-minus-guest [slot count difference](../evidence/cargo/slot-counts.csv) for all 404 remaining ordinary minutes. Random states briefly agreed again at the end of 18:28. We cannot assign every intervening random draw or establish that every later event followed from the pickup.

**Decisive controls.** Hiding only the preview stopped early boarding in the previous build. Removing only the weapons still allowed all three early pickups. With the Cargo 2 rule, both recording and quiet variants had zero early pickups and zero early weapon removals in this setup. The ordinary active ground unit in the empty-hold control still boarded. The old host replay matched 89 of 93 selected events, missing four secondary navigation records. Each corrected test of the command sequence matched the 81 selected direct-flight records. This was a partial movement replay.

[56 aircraft results](../evidence/cargo/air-replays.csv) · [Command comparison](../evidence/cargo/command-replay.csv) · [Guard and recorder checks](../evidence/cargo/guard-tests.json)

At 00:51 the saves shared 97,966 eligible identities with matching owners and designs. Both had unit counter 405,253 and nominal spy strength 3,900. Of those shared units, 242 differed in the checked bytes across 42 countries. Only 241 differed in the corresponding short checksum. Positions differed for 172. The 772 regional warning lines at midnight and the 786 changed regional ranges in the later saves are separate measurements.

[Unit differences](../evidence/cargo/save-differences.csv) · [Save scope](../evidence/cargo/scope.json) · [Log counts](../evidence/cargo/checks-1725-1826.csv)

### An earlier land pickup exposed the same timing problem

On 7 April 2034 at 03:32, minute 2,242,292, Ireland recorded Brazilian SS-80 ASTROS `0x014E594E` boarding L-3005 Sir Galahad `0x8000F85E`. Nigeria did not. Neither executed an ordinary command that minute. At 03:49 both applied the same three orders for that unit in a larger batch. Both targeted (519,536).

| Outcome | Artillery order | Artillery route digest | Ship route digest |
| --- | --- | --- | --- |
| Host | `0x40008` | `8EA5C22495855D97` | `B6F12A5CC61C9E43` |
| Guest | `0x40000` | `ED1F6873D30B98A4` | None |
| Both with the preview excluded, offline | `0x40000` | `ED1F6873D30B98A4` | None |

The measured update schedule and unit state differed for the remaining 1,262 minute updates. At turn 1558 the log contained 13 unit and six regional warnings. At 00:51 all 89,379 eligible identities agreed, yet 14 units differed in the checked bytes, all Brazilian. The random words, counter and spy strength still agreed. All 70 recorded escort resolutions agreed.

The original 1376 and escort-only code reproduced the pickup in isolation. Hiding just the local preview corrected it. **Cargo 1** added the land check. During the subsequent aircraft session the host skipped a [pending land unit twice](../evidence/cargo/host-cargo.csv), demonstrating that the earlier check was active. **Cargo 2** extended the decision to aircraft. This change applies to eligible candidates regardless of country.

[Land timeline](../evidence/cargo/land-timeline.csv) · [Warning map](../evidence/cargo/land-warnings.csv) · [Initial land tests](../evidence/cargo/land-first-replays.csv) · [Land regression tests](../evidence/cargo/land-replays.csv)

## Escort

On 18 December 2033 at 05:28 both machines created temporary merchant landing craft `0x80052659`. The AI requested an escort for it. The [reconstructed naval list](../evidence/escort/naval-slot.csv) places the craft in its slot through 05:34. That slot appears empty from 05:35 through 05:53. At 05:54, both machines deployed ship `0x0142D366`, ran the same escort order and set the same first route. The first unequal ship sample appeared at 05:55, minute 2,084,035.

**Reconstructed mechanism.** During the delay the merchant unloaded and could retire. A locally queued order could keep a reference to the old object. Received orders resolved the target by ID and found no live craft. One ship kept the escort flag and the other cleared it. The historical recorder did not log the two pointers or the exact time of removal. The observation supports this reconstruction without proving either pointer value.

In isolated stock code, clearing **only** the sender's remembered target before dispatch made the normal lookup agree. The trial resolved the ship first and the target second on both sides. All valid targets in the test matrix remained linked.

| Test | Unequal modeled ship updates |
| --- | ---: |
| Stock, merchant retired before execution | 1,115 / 1,115 |
| Observation only | 1,115 / 1,115 |
| Stock, sender's stored target cleared | 0 / 1,115 |
| EscortTrial | 0 / 1,115 |

Two fitted scalar values were used to match the historical checks. An independent 12-update test with the untuned value also split in stock and agreed in the trial. The fit ends before the next waypoint transition. All 168 bytes used by the ordinary unit checksum matched in each of the 1,115 modeled samples. The target link and escort bit sit outside that range.

The schedule first differed on 19 December at 00:34, the random state at 00:58 and spy captures at 01:47. The warning arrived on 20 December at midnight. In the later Cargo 1 capture, one stale host reference was replaced and all 550 paired escort resolutions agreed. That demonstrates the change ran on a real order. It gives no count of warnings prevented.

[Milestones](../evidence/escort/milestones.csv) · [Paired test matrix](../evidence/escort/offline-lookup-tests.csv) · [Full update controls](../evidence/escort/full-update-cases.csv) · [Unit checksum coverage](../evidence/escort/native-check.csv) · [Later host observations](../evidence/cargo/host-trace.json)

## Where spies enter the sequence

The [spy investigation](spies.md) separates three signals. In the escort case the ship sample changed before the first one-sided capture. In the land case all 35 captures and 490 splits agreed. In the aircraft case all 205 captures and 2,166 splits agreed, but three later return merges differed. None of those ending save pairs had conflicting identities at a shared ID.

A separate November 2033 restart began with conflicting IDs. One [recorded Recon order](../evidence/spy/recon-dispatch.csv) went to a Bulgarian spy on the host and a North Caucasus garrison on the guest. Those starting conditions prevent us from using that recording to identify the original cause.

## Other discrepancies worth keeping separate

There were earlier recipient differences for a retired Greek craft in April and retired Hindustan garrisons on 22 December 2034. A different order application can be important even when it leaves no lasting schedule difference. No causal link to either pickup was established. The September-to-January session still passed nine daily checks after the garrison event. Investigate those cases separately before generalizing the escort check to all order types.

[Reproduction steps and source locations](reproduction.md) · [Earlier incidents](history.md) · [Speed measurements](performance.md)
