# Trial source and porting notes

[Implementation order and required integration steps](../docs/implementation.md) · [Reproduction fixtures](../docs/reproduction.md)

These are selected original Windows x64 source fragments from the private 12.1.1376 experiments. They preserve the decision logic and the relevant build-specific conditions for review. Symbols, register conventions, address mappings and the surrounding functions belonged to the original test environment. There is no stand-alone build target. The binary edit packages, launcher machinery, game instructions supplied at build time and game executable are excluded.

For a current engine build, implement and test the rules in the corresponding source functions. The addresses and field layouts refer only to 1376. The following pseudocode describes the behavior of the experiments. It uses descriptive names, independent of the game's internal naming.

## Delayed escort resolution

[follow.asm](follow.asm) contains the two lookup decisions and the associated diagnostic events. The rule applied only at live execution of a multiplayer full order with the exact escort mask and both identifiers. The receiver's normal path already used live lookup. The trial gave the issuing side the same behavior.

```text
if live_execution and multiplayer and full_order
   and mask == 0x80000 and ship_id != 0 and target_id != 0:
    ship = find_live_unit(ship_id)
    if ship exists:
        target = find_live_unit(target_id)
        continue_normal_order_handling(ship, target)
else:
    continue_original_resolution()
```

Resolve the ship first to avoid retaining an old target in a last-lookup cache. A missing target follows the ordinary missing-target path. Valid targets stay linked. The follow-up decision for an escort already underway when its target retires needs a separate test. Events 37 and 38 distinguish the chosen result from local pointer history. [Recorded cases](../evidence/escort/full-update-cases.csv)

## Automatic cargo selection

[Cargo.asm](Cargo.asm) contains the Cargo 2 check. Cargo 1 considered land candidates only. The final trial covers land and aircraft. In the 1376 scan the next candidate has already been saved before this decision. Continue walking the list if a candidate is skipped.

```text
for candidate in nearby_passengers:
    if multiplayer and candidate.has_design
       and candidate.class in {land, aircraft}
       and not candidate.invalid_retired_spy_missile_or_facility
       and candidate.in_live_reserve
       and candidate.deployment_pending
       and not candidate.in_preview_reserve:
        continue
    run_original_loading_rules(candidate)
```

The check avoids boarding a preview-only passenger. It grants no passenger permission to board. The normal rules still decide capacity, ownership, compatibility and movement. The flags excluded by the experiment used mask `0x4000A820`. The first eight bytes of the fragment are a placeholder for a candidate load in the private test builder. They are not complete executable code.

In recording mode, a local count and last skipped unit ID used the unused fields at the end of event 29. The earlier marker was `0xC2` and Cargo 2 used `0xC3`. The count can legitimately differ between peers because only one peer prepared the preview. Compare final choices and links. [Land cases](../evidence/cargo/land-replays.csv) · [Aircraft cases](../evidence/cargo/air-replays.csv)

## Spy orders and unit identity

The [spy findings](../docs/spies.md) describe a separate risk when a shared number identifies different units. The escort lookup applies to an escorting ship and its target. The cargo check excludes spies from the pending passenger rule. Neither rule checks all order recipients or repairs an existing identity conflict. We left spy missions, random draws, academy decisions, ID allocation and the general dispatcher unchanged. The [QA plan](../docs/reproduction.md#c-recipient-identity-and-reload) describes a separate diagnostic test.

## Simulation speed changes

Cargo 2 contains the two multiplayer corrections and serves as the [speed baseline](../docs/performance.md). All speed changes below came later. The chart marks which versions ran in the common comparison.

| Iteration | Source fragments | Review focus |
| --- | --- | --- |
| Speed 1 | [regions.asm](regions.asm), [terrain.asm](terrain.asm) | Preserve region order and repeated reads around callbacks. Keep wrap and bounds calculations at the edges. |
| Speed 2 | [schedule2.asm](schedule2.asm), [neighbors2.asm](neighbors2.asm), [masks2.asm](masks2.asm) | Keep timer semantics and visit order. The scheduler hint brings data closer to the CPU without making a decision about the unit. |
| Speed 2 Max | [sparse2.asm](sparse2.asm) | Maintain first-read zeroing for 16-entry blocks and reset the tracking state around every other user of the same cost grid. The helper alone does not cover the nine alternate clear sites. |
| Speed 3 | [bonus3.inc](bonus3.inc), [rights3.inc](rights3.inc), [members3.asm](members3.asm), [region3.asm](region3.asm) | Preserve factor order, external reads, writes and the region recheck after a match. The chosen region variant was 3. |
| Speed 3 | [cell3.asm](cell3.asm), [junction3.asm](junction3.asm), [stream3.asm](stream3.asm) | Keep original fallback calculations and the forward first-match list walk. Prior addresses may guide prefetch only. A hint cannot supply an identity. |
| Speed 4 | [NavalPathfinding.asm](NavalPathfinding.asm) | The selected candidate was `VERSION=4`. It optimizes one eligible expansion at a time. Earlier variants in the file are comparison paths. |

### Cost-grid reset contract

Only use the selective clear in the supported scheduler scope, for the verified map, matching buffer, zero fill and original size. First use, pointer changes and out-of-scope accesses require a full clear. Clear all first-touch tags for each eligible search. Erase the last search's touched blocks and initialize a block before reading a cost from it. Any other writer invalidates the tracking state. Validate the complete grid against a full reset with scans enabled before collecting timings. The [earlier failed experiment](../evidence/speed/shadow-Summit.json) is a useful control.

### Naval step contract

```text
if movement_class != 10 or grid_is_unsupported or near_seam_or_goal
   or price_context_is_unsupported:
    use_reference_step()
else:
    compute_outgoing_price_once()
    for neighbor in original_order_for_column_parity:
        if reference_would_skip_direction(neighbor):
            continue
        if current_cost_is_known_nonzero_and_no_better_price_is_possible(neighbor):
            continue
        check_access_and_passability_before_accepting(neighbor)
        apply_original_grid_write_priority_tie_and_limit_rules_if_accepted()
```

Possible arrival steps use the reference path, including its alternate-endpoint logic. The optimized calculation keeps every accepted entry and places a new tie ahead of equal-cost nodes. Do not cache by endpoints, skip escort refreshes, change access rights or increase the entry cap to reproduce these timings. See the [equivalence tests and benchmark](../docs/performance.md).

[Main report](../README.md) · [Source-level reproduction plan](../docs/reproduction.md) · [Provenance](../evidence/provenance.csv)
