"""Recompute the handoff's principal comparisons using only Python's standard library."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evidence"


def check(value, context):
    if not value:
        raise ValueError(context)


def rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def report(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def one(items, **criteria):
    matches = [x for x in items if all(x[k] == v for k, v in criteria.items())]
    check(len(matches) == 1, f"Expected a single row for {criteria}")
    return matches[0]


def manifest():
    paths = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        wanted, name = line.split("  ", 1)
        file = (ROOT / name).resolve()
        check(ROOT in file.parents and name not in paths, f"Unexpected path {name}")
        check(hashlib.sha256(file.read_bytes()).hexdigest() == wanted, f"Changed file {name}")
        paths.add(name)
    check("README.md" in paths and "tools/verify.py" in paths, "Incomplete manifest")
    print(f"Integrity     {len(paths)} file hashes match")


def checks():
    for group, first, last, warnings in [
        ("spy", 1430, 1449, 881), ("cargo", 1538, 1558, 19),
        ("cargo", 1725, 1826, 773), ("history", 2135, 2299, 0)
    ]:
        records = rows(f"{group}/checks-{first}-{last}.csv")
        check(len(records) == last - first + 1, "Number of daily records")
        for turn, r in enumerate(records, first):
            err = warnings if turn == last else 0
            passed = int(not err)
            fields = ("turn", "peer", "unit_passes", "region_passes", "error_lines", "unattributed_errors")
            check(tuple(int(r[k]) for k in fields) == (turn, 8, passed, passed, err, 0),
                  f"Daily checks at {turn}")
    print("Host logs     881, 19 and 773 error lines at 1449, 1558 and 1826. 330 passes at 2135-2299")


def history():
    saves = rows("history/paired-audit.csv")
    small = one(saves, pair="645")
    check(small["same_identity_different_168"] == "6" and small["host_eligible"] == "72191",
          "Myanmar comparison")
    old, new = (one(saves, pair=p) for p in ["879", "879-reload"])
    check(old["matched_id_different_owner_or_design"] == "200", "Pre-transfer IDs")
    check(new["matched_id_different_owner_or_design"] == new["same_identity_different_168"] == "0",
          "Post-transfer comparison")
    wrong = rows("history/wrong-recipients.csv")
    other = rows("history/cross-owner-spies.csv")
    check(len(wrong) == 67 and len(other) == 36, "Historical recipient cases")
    check(all(r["host_design"] == "349" and r["peer_design"] != "349" for r in wrong),
          "Spy vs non-spy")
    check(all(r["host_owner"] != r["peer_owner"] for r in other), "Spy owner mismatch")
    print("History       67 non-spy and 36 cross-owner spy cases. Turn 879 transfer checked")


def recordings():
    identities = {r["input"]: r["sha256"] for r in rows("history/source-identities.csv")}
    pairs = report("history/paired-recheck.json")
    count = 0
    for title, name, n, first, changed in [
        ("Escort", "escort/escort", 73789, 2084035, 2388),
        ("Land", "cargo/land", 75713, 2242309, 14),
        ("Aircraft", "cargo/air", 344367, 2629087, 242),
    ]:
        rec = report(name + "-recheck.json")
        end = one(pairs, incident=title)
        check(rec["regions"] == [168, 8] and rec["delay"] == 25 and rec["seed"] == 1631898638,
              f"{title} session")
        check(rec["orders_off_due_minute"] == [0, 0], f"{title} due times")
        for i, role in enumerate(["host", "guest"]):
            key = f"{title} {role} "
            check(rec["sha256"][i] == identities[key + "recording"], key + "recording")
            check(end[role]["sha256"] == identities[key + "end save"], key + "save")
            check(rec["first_minute"] + rec["minute_frames"] == end[role]["minute"],
                  key + "endpoint")
        m = rec["comparisons"]
        check(m["orders"]["host"] == m["orders"]["guest"] == n, f"{title} order counts")
        for tag in ("orders", "arguments", "order_digest", "automatic_ids", "unit_counter"):
            check(m[tag]["different_frames"] == 0, f"{title} {tag}")
        check(m["unit_state"]["first_minute"] == first, f"{title} first unit sample")
        check(end["changedPayloads"] == changed, f"{title} save count")
        count += n
    print(f"Paired runs   {count:,} ordinary commands per side with no unequal order frames")


def escorts():
    # The recorder emitted each host/guest pair consecutively. The two cache
    # settings have the same exported fields if the target is entirely absent.
    matrix = rows("escort/offline-lookup-tests.csv")
    check(len(matrix) == 240, "Escort matrix")
    unequal = Counter()
    for host, guest in zip(matrix[::2], matrix[1::2]):
        check((host["role"], guest["role"]) == ("Ireland", "Nigeria"), "Missing escort role")
        check(all(host[k] == guest[k] for k in (
            "mode", "target", "prior_lookup_of_target", "sender_preview", "cached_reference_in_order"
        )), "Inconsistent pair inputs")
        unequal[host["mode"]] += any(host[k] != guest[k] for k in
                                     ("active_link", "guard_retained_flag", "route"))
        if host["mode"] == "EscortTrial" and host["target"] == "valid":
            check(host["active_link"] == host["guard_retained_flag"] == "True", "Valid escort lost")
    check(dict(unequal) == {"Stock": 14, "ObserveOnly": 14, "EscortTrial": 0}, "Escort mismatch counts")
    native = rows("escort/native-check.csv")
    check(len(native) == 1115 and all(x["different_bytes_of_168"] == "0"
          and x["different_escort_flag"] == x["different_link"] == "True" for x in native),
          "Escort fields outside Type 2")
    cases = rows("escort/full-update-cases.csv")
    for build, trial, diff in [("Stock", "timed", 1115), ("Stock", "clear_only", 0),
                               ("EscortTrial", "timed", 0), ("Stock", "untuned", 12),
                               ("EscortTrial", "untuned", 0)]:
        for role in ("host", "guest"):
            c = one(cases, build=build, variant=trial, role=role)
            check(int(c["unequal_ship_minutes"]) == diff, f"Escort {build}/{trial}/{role}")
    print("Escort        14/40 unequal stock pairs and 0/40 trial pairs. 1,115 matching Type 2 samples")


def cargo():
    for name, tick, due, load_ids, carrier in [
        ("land", 2242292, 2242309, ["0x014E594E"], "0x8000F85E"),
        ("air", 2629086, 2629108, ["0x01024256", "0x01105E35", "0x0121A961"], "0x8000EE87"),
    ]:
        rec = report(f"cargo/{name}-recheck.json")
        cmp = rec["comparisons"]
        check(cmp["cargo_links"]["first_minute"] == tick and
              cmp["cargo_links"]["different_frames"] == 1, name + " cargo minute")
        check(rec["first_unequal_cargo_frame_excess"] ==
              [dict(side="host", unit=uid, carrier=carrier, count=1) for uid in load_ids],
              name + " one-sided links")
        timeline = rows(f"cargo/{name}-timeline.csv")
        check(one(timeline, minute=str(tick))["commands"] == "0", name + " early scan")
        check(int(one(timeline, minute=str(due))["minute"]) - tick in (17, 22), name + " timing")
    land, air = rows("cargo/land-replays.csv"), rows("cargo/air-replays.csv")
    check(len(land) == 36 and len(air) == 56, "Replay coverage")
    for seat in ["Ireland", "Nigeria"]:
        for build in ["Stock", "EscortTrial", "CargoPlay", "CargoRecord"]:
            expect = seat == "Ireland" and build in ("Stock", "EscortTrial")
            cell = one(land, build=build, case="observed", seat=seat)
            check(cell["boarded"] == str(expect), "Land pickup")
        for build in ["CargoPlay", "CargoRecord"]:
            check(one(land, build=build, case="active waiting", seat=seat)["boarded"] == "True",
                  "Legal boarding")
        for build in ["Stock", "Escort", "Quiet1", "Cargo1", "Quiet2", "Cargo2"]:
            expect = seat == "Ireland" and build not in ("Quiet2", "Cargo2")
            cell = one(air, build=build, case="observed", seat=seat)
            check(cell["loaded"] == cell["retired_missiles"] == ("3" if expect else "0"),
                  "Aircraft pickup and weapons")
            if build in ("Quiet2", "Cargo2"):
                check(cell["air_route"] == "C5A80046406ECA9C" and not cell["ship_route"],
                      "Cargo 2 primary flight")
    check(len(rows("cargo/orders.csv")) == 19, "Aircraft order batch")
    timings = rows("cargo/slot-counts.csv")
    check([int(r["minute"]) for r in timings] == list(range(2629085, 2629491)), "Slot record coverage")
    for r in timings:
        m = int(r["minute"])
        delta = -3 * (m >= 2629087) + (m >= 2629235) + (m >= 2629351) - (m >= 2629490)
        check(int(r["host_slots"]) - int(r["guest_slots"]) == delta, f"Scheduled slots {m}")
    changed = rows("cargo/save-differences.csv")
    for key, n in (("checked", 242), ("checksum", 241), ("position", 172), ("parent", 3)):
        check(sum(r[key] == "True" for r in changed) == n, key)
    check(len({r["country"] for r in changed if r["checked"] == "True"}) == 42, "Owner count")
    check(sum(bool(x["midnight_index"]) for x in rows("cargo/land-warnings.csv")) == 13,
          "Midnight land warning map")
    print("Cargo         17 and 22 minutes early. 36 land and 56 aircraft rows. 404 later slot deltas")


def spy_evidence():
    misplaced = rows("history/wrong-recipients.csv")
    others = rows("history/cross-owner-spies.csv")
    check(Counter(r["pair"] for r in misplaced) == {"672": 10, "791": 35, "879": 22},
          "Saved non-spy recipient counts")
    check(Counter(r["pair"] for r in others) == {"672": 8, "791": 11, "879": 17},
          "Saved cross-owner counts")
    check(all(r["host_passes_spy_flag"] == "True" and r["peer_passes_spy_flag"] == "False"
              and 61 <= int(r["order"]) <= 66 for r in misplaced), "Spy-only orders and capabilities")
    check(sum(r["host_action_minute"] == r["peer_action_minute"] != "0" for r in misplaced) == 47,
          "Matching nonzero action minutes")
    replayed = rows("spy/dispatcher-replay.csv")
    check(len(replayed) == 103 and all(r["test_input"] == "inferred"
          and r["pending_id_in_saved_orders"] == "False" for r in replayed), "Reconstructed inputs")
    for group, is_spy in [(misplaced, "False"), (others, "True")]:
        for rec in group:
            result = one(replayed, pair=rec["pair"], id=rec["id"], is_spy=is_spy)
            check(result["result_order"] == rec["order"] and result["recipient_owner"] ==
                  rec["peer_owner"], "Reconstructed order and recipient")
    controls = rows("history/queued-recon-controls.csv")
    check(len(controls) == 2 and all(x["order"] == "61" and x["due"] == x["active_minute_both"]
          and x["stored_target"] == x["replay_target"] == x["observed_target_both"]
          for x in controls), "Original queued controls")
    notices = rows("spy/capture-impact.csv")
    check(len(notices) == 13 and all(
        (float(r["host_intelligence"]) - float(r["peer_intelligence"])) *
        (1 if r["seen_on"] == "host" else -1) < 0 for r in notices), "Capture reports")
    saves = rows("history/paired-audit.csv")
    before, after = (one(saves, pair=p) for p in ("879", "879-reload"))
    check(before["peer_nonspies_with_spy_order"] == "22" and after["peer_nonspies_with_spy_order"]
          == "0" and after["host_eligible"] == after["peer_eligible"] == "75707", "Recovery")

    identity = {r["input"]: r["sha256"] for r in rows("history/source-identities.csv")}
    recording = report("spy/restart-recheck.json")
    comp = recording["comparisons"]
    check(recording["minute_frames"] == 1155 and recording["daily_frames"] == 1 and
          recording["orders_off_due_minute"] == [0, 0], "Restart coverage")
    check(comp["orders"]["host"] == comp["orders"]["guest"] == 2657 and
          comp["orders"]["different_frames"] == comp["order_digest"]["different_frames"] == 0,
          "Restart order comparison")
    check(comp["arguments"]["different_frames"] == 159 and
          recording["argument_payload_different_frames"] == 0, "Local counter context")
    check(comp["unit_counter"]["first_minute"] == 2038036, "Initial counter difference")
    states = report("spy/restart-saves.json")
    conflicts = rows("spy/identity-conflicts.csv")
    check(Counter(x["pair"] for x in conflicts) == {"1415-start": 18, "1416-end": 105},
          "Conflicting identity counts")
    start, finish = (one(states, phase=v) for v in ("start", "end"))
    old = one(conflicts, pair="1415-start", id="0x80050EFC")
    check((old["host_owner"], old["friend_owner"]) == ("Bulgaria", "North Caucasus"),
          "Initial owner conflict")
    dispatch = rows("spy/recon-dispatch.csv")
    check(len(dispatch) == 2, "Expected two sides of one dispatch")
    for i, side in enumerate(("host", "guest")):
        check(recording["sha256"][i] == identity[f"Restart {side} recording"], "Restart hashes")
        for snap, phase, ids, fields, minute in [(start, "start", 18, 1376, 2037936),
                                                (finish, "end", 105, 3286, 2039091)]:
            check(snap["reassignments"] == ids and snap["changedPayloads"] == fields and
                  snap[side]["minute"] == minute and snap[side]["nonspy_spy_orders"] == 0 and
                  snap[side]["sha256"] == identity[f"Restart {side} {phase} save"], "Restart saves")
        check(start[side]["counter"] == 331568 and finish["sample"][side] is None, "ID lifetime")
        d = one(dispatch, side=side)
        check(d["requested"] == d["selected"] == d["active_unit"] == start["unit"] == "0x80050EFC"
              and d["issuer"] == "139" and d["serial"] == "0x0147AA62" and d["command"] == "0x161"
              and d["requested_order"] == d["active_order"] == "61" and d["minute"] == "2038128"
              and d["time"] == "2033-11-16 08:48", "Recon write")
        owner, design, flag = ((139, 349, 1), (104, 680, 0))[i]
        check(start["sample"][side] == dict(owner=owner, design=design, order=0) and
              (int(d["selected_owner"]), int(d["selected_design"]), int(d["spy_flag"])) ==
              (owner, design, flag), "Same ID, different unit")
    writes = rows("spy/all-counter-stores.csv")
    counted = Counter((x["side"], x["design"]) for x in writes if x["site"] == "0x006ECCDE")
    totals = [sum(n for (owner, design), n in counted.items() if owner == name)
              for name in ("Ireland", "Nigeria")]
    check(len(writes) == 488 and totals == [220, 208], "Automatic ID counts")
    net = {d: counted["Ireland", d] - counted["Nigeria", d] for d in ("332", "680", "349")}
    check(net["332"] + net["680"] == 9 and net["349"] == 3, "Garrisons and spies")
    check(sum(r["time"] == "2033-11-16 07:16" and r["side"] == "Nigeria"
              and r["design"] == "332" for r in writes) == 4, "Guest garrisons")

    for p in report("history/paired-recheck.json"):
        counts = {"Escort": [2809, 2808], "Land": [2811, 2811], "Aircraft": [2622, 2621]}
        check([p[who]["spy_groups"] for who in ("host", "guest")] == counts[p["incident"]]
              and p["reassignments"] == 0, "Ending group counts")
        check(all(p[who]["nominal_agents"] == 3900 and p[who]["nonspy_spy_orders"] == 0
                  for who in ("host", "guest")), "Strength and ending orders")
    for name, n, k, cases in [
        ("land", "friend", "frames_differ", [("15", 35), ("16", 490), ("17", 404)]),
        ("air", "guest", "different_frames", [("15", 205), ("16", 2166)]),
    ]:
        events = rows(f"cargo/{name}-events.csv")
        for tag, number in cases:
            event = one(events, tag=tag)
            check(event["host"] == event[n] == str(number) and event[k] == "0", "Spy event agreement")
    captures = rows("spy/one-sided-captures.csv")
    check(len(captures) == 3 and min(x["time"] for x in captures) == "2033-12-19 01:47",
          "First one-sided capture")
    check([r["time"] for r in rows("cargo/spy-merges.csv")] ==
          ["2034-12-31 20:34", "2034-12-31 22:30", "2035-01-01 00:49"], "Air return merges")
    print("Spies         Recon 61 reached a spy and a garrison. Restart conflicts 18 to 105")
    print("              103 reconstructed inputs, two queued controls, three later save pairs checked")


def selections():
    runs = report("speed/trial-selections.json")
    check(set(runs) == {"Ridge", "OrchardRepeat", "Beacon4", "Anchor4"}, "Original trial plans")
    versions = {name: r["versions"] for name, r in runs.items()}
    # Cargo 2 selects the reference directly despite sharing some setup defaults.
    check(one(versions["OrchardRepeat"], name="Cargo2")["stock"] is True, "Reference selection")
    dash = one(versions["Ridge"], name="Dash")
    check({**dash, "name": "Max"} == one(versions["OrchardRepeat"], name="Max"), "Max selection")
    cedar = one(versions["OrchardRepeat"], name="Cedar")
    check(cedar["country"] == 3 and cedar["stream"] == 32 and cedar["body"] == "DashLoop"
          and cedar["sparse"] and cedar["foreign"], "Cedar configuration")
    check(versions["Beacon4"] == versions["Anchor4"][::-1], "Reversed slot assignment")
    for run in ("Beacon4", "Anchor4"):
        check(one(versions[run], name="Cedar") == {**cedar, "wake": 0}, "Cedar settings")
        check(one(versions[run], name="Wake4") == {**cedar, "name": "Wake4", "wake": 4},
              "Wake4 retained the earlier changes")
    print("Trial options Four timing plans. Final comparison isolated naval variant 4")


def baseline():
    audit = rows("speed/baseline-clock-audit.csv")
    check(len(audit) == 12, "Expected version totals from four runs")
    totals = defaultdict(Counter)
    for run, count, width, minutes, versions in [
        ("OrchardRepeat", 1008, 40, 10, {"Cargo 2", "Speed 1", "Speed 2 Max", "Speed 3 Preview"}),
        ("Ridge", 243, 24, 6, {"Speed1", "Stable", "Dash", "Map"}),
        ("Beacon4", 3024, 20, 10, {"Speed 3", "Speed 4"}),
        ("Anchor4", 2160, 28, 14, {"Speed 3", "Speed 4"}),
    ]:
        windows = defaultdict(dict)
        if run in ("OrchardRepeat", "Ridge"):
            is_ridge = run == "Ridge"
            filename = "windows-Ridge.csv" if is_ridge else "live-windows-OrchardRepeat.csv"
            for r in rows("speed/" + filename):
                t = int(r["minute" if is_ridge else "start_minute"])
                v = r["build" if is_ridge else "version"]
                check(v not in windows[t] and r["run"] == run, "Duplicate or unexpected arm")
                # Ridge reports mean milliseconds per minute. Orchard reports total milliseconds.
                elapsed = Decimal(r["wall"]) * minutes if is_ridge else Decimal(r["duration_ms"])
                windows[t][v] = round(elapsed * 10000)
        else:
            for r in rows(f"speed/live4-{run}-windows.csv"):
                t = int(r["first"])
                check(t not in windows and int(r["minutes_per_arm"]) == minutes, "Final run coverage")
                windows[t] = {"Speed " + i: int(r["ticks" + i]) for i in "34"}
        start = min(windows)
        check(sorted(windows) == list(range(start, start + count * width, width)), run + " minutes")
        for arms in windows.values():
            check(set(arms) == versions and min(arms.values()) > 0, run + " measured versions")
            totals[run].update(arms)
        for version in versions:
            a = one(audit, run=run, version=version)
            check([int(a[k]) for k in ("first_included_minute", "last_included_minute",
                  "window_width", "windows", "minutes_for_version", "ticks_for_version",
                  "ticks_per_second")] == [start, start + count * width - 1, width, count,
                  count * minutes, totals[run][version], 10000000], run + " clock totals")
    rates = {k: 7 * 3600 * 10000000 / t for k, t in totals["OrchardRepeat"].items()}
    ridge = totals["Ridge"]
    last = totals["Beacon4"] + totals["Anchor4"]
    rates["Speed 2 Stable"] = rates["Speed 1"] * ridge["Speed1"] / ridge["Stable"]
    rates["Speed 4 Trial"] = rates["Speed 3 Preview"] * last["Speed 3"] / last["Speed 4"]
    chart = rows("speed/baseline.csv")
    check(len(chart) == len(rates) == 6, "Chart coverage")
    for version, rate in rates.items():
        v = one(chart, version=version)
        basis = "estimated" if version in ("Speed 2 Stable", "Speed 4 Trial") else "measured"
        gain = 100 * (rate / rates["Cargo 2"] - 1)
        check(v["basis"] == basis and v["game_days_per_hour"] == f"{rate:.1f}" and
              v["percent_gain_vs_cargo_2"] == f"{gain:.1f}", version + " chart value")
    path = "evidence/speed/Gorge-speed-comparison.png"
    source = one(rows("provenance.csv"), path=path)
    check(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == source["original_sha256"],
          "Original speed chart")
    print("Baseline      All six Cargo 2 comparisons match across 6,435 timing windows")
    print("              100.3 days/hour. Speed 3 measured +33.6%. Speed 4 estimated +44.4%")


def previous_speed():
    windows = rows("speed/timed-windows.csv")
    old, new = [sum(float(r["wall_seconds"]) for r in [v for v in windows if v["mode"] == m][:12])
                for m in ("Compare", "Candidate")]
    check(round(100 * (old / new - 1), 1) == 31.5, "Speed 1 first day")
    blocks = defaultdict(dict)
    for r in rows("speed/windows-Ridge.csv"):
        blocks[r["block"]][r["build"]] = float(r["wall"])
    check(len(blocks) == 243, "Speed 2 windows")
    gains = [median(100 * (b["Speed1"] / b[v] - 1) for b in blocks.values()) for v in ("Stable", "Dash")]
    check([round(x, 2) for x in gains] == [4.11, 10.58], "Speed 2 gains")
    check(report("speed/shadow-Summit.json")["nonzero"] == 235, "Rejected clear")
    ridge = report("speed/shadow-Ridge.json")
    check(ridge["checked"] == 21678 and ridge["nonzero"] == 0, "Corrected clear")
    for run, gain, n in [("OrchardFinal", 8.97, 1440), ("OrchardRepeat", 8.68, 1008)]:
        seconds = Counter()
        samples = Counter()
        for r in rows(f"speed/live-windows-{run}.csv"):
            seconds[r["version"]] += float(r["duration_ms"]) / 1000
            samples[r["version"]] += 1
        check(set(samples.values()) == {n}, "Incomplete Speed 3 run")
        check(round(100 * (seconds["Speed 2 Max"] / seconds["Speed 3 Preview"] - 1), 2) == gain,
              run + " throughput")
    print("Speed 1-3     First day, 243 paired windows and both Speed 3 comparisons agree")


def timing():
    plan = report("speed/live-plan4-final.json")
    totals = rows("speed/live4-effects.csv")
    audit = rows("speed/cross-check4.csv")
    clock = report("speed/cross-check4.json")
    check(clock["timer_hz"] == 10_000_000 and len(audit) == clock["verified"] == 15,
          "Timer audit coverage")
    verified = set()
    pool = []
    validations = 0
    for run, spec in plan["runs"].items():
        raw = rows(f"speed/live4-{run}-windows.csv")
        meta = report(f"speed/live4-{run}.json")
        validations += meta["checks"]
        check(meta["validation_failures"] == 0, "Grid validation")
        width = 4 * spec["block"]
        first = plan["start"] + spec["skip"]
        check(len(raw) * width == spec["end"] - spec["skip"] == 60480, "Measured minutes")
        for i, r in enumerate(raw):
            m = first + i * width
            dt = datetime(2030, 1, 1) + timedelta(minutes=m)
            check(r["run"] == run and int(r["first"]) == m and
                  r["start"] == dt.strftime("%Y-%m-%d %H:%M"), "Minute series")
            check(int(r["width"]) == 2 * int(r["minutes_per_arm"]) == width, "Unbalanced window")
            mean = (float(r["nodes3"]) + float(r["nodes4"])) / 2
            bucket = "heavy" if mean >= 45000 else "middle" if mean >= 15000 else "ordinary"
            check(bucket == r["level"], f"Demand bucket at {m}")
            check(bool(int(r["midnight"])) == (m % 1440 == 0 or m % 1440 + width > 1440),
                  "Midnight inclusion")
            check(min(int(r["ticks3"]), int(r["ticks4"])) > 0, "Invalid elapsed time")
        pool.extend(raw)
    check(validations == 46934, "Validation count")
    for ref in totals:
        run, category = ref["run"], ref["category"]
        sample = [r for r in pool if run in ("combined", r["run"]) and (
            category in ("all", r["level"], r["first_build"], "week" + r["week"]) or
            (category == "excluding_midnight" and r["midnight"] == "0"))]
        minutes = sum(int(r["minutes_per_arm"]) for r in sample)
        check(len(sample) == int(ref["windows"]) and minutes == int(ref["minutes_per_build"]),
              f"Window count {run}/{category}")
        ticks = {i: sum(int(r["ticks"+i]) for r in sample) for i in "34"}
        days = [ticks[i] / clock["timer_hz"] * 1440 / minutes for i in "34"]
        primary = [sum(float(r["primary"+i]) * int(r["minutes_per_arm"]) for r in sample) for i in "34"]
        gain = 100 * (days[0] / days[1] - 1)
        reduction = 100 * (1 - days[1] / days[0])
        if category in ("all", "ordinary", "middle", "heavy", "excluding_midnight"):
            raw_clock = one(audit, tag=run, category=category)
            for i in "34":
                check(int(raw_clock["ticks"+i]) == ticks[i] and
                      int(raw_clock["minutes"+i]) == minutes, f"Audit {run}/{category}/{i}")
                if run == "combined" and category == "all":
                    check(clock["counts"]["ticks"+i] == ticks[i] and
                          clock["counts"]["minutes"+i] == minutes, "Clock totals")
            check(abs(float(raw_clock["gain"]) - gain) < 1e-7, f"Audit gain {run}/{category}")
            verified.add((run, category))
        for key, value in [("seconds3", days[0]), ("seconds4", days[1]), ("gain", gain),
                           ("reduction", reduction), ("primary_reduction", 100*(1-primary[1]/primary[0]))]:
            check(abs(float(ref[key]) - value) < 0.00001, f"{key} {run}/{category}")
        if run == "combined" and category in ("all", "ordinary", "middle", "heavy"):
            print(f"  {category:<11} {minutes*2:>7,} min   {days[0]:6.3f} -> {days[1]:6.3f} s/day"
                  f"   {gain:+6.2f}% throughput")
    check(len(totals) == 39 and len(pool) == 5184 and len(verified) == 15, "Final trial scope")


def routes():
    live = report("speed/paired-FullTide4.json")
    check((live["inputs"], live["checked"], live["entries"], live["mismatches"]) ==
          (457612, 282866, 1371385471, 0), "Same-request comparison")
    tests = []
    for name in ("campaign4-CompleteTide", "campaign4-TideRec", "stress4-TideReal",
                 "stress4-TideEdges", "neighbors4", "channel4"):
        d = report(f"speed/{name}.json")
        tests.extend(d if isinstance(d, list) else [d])
    check(sum(t["checked"] for t in tests) == 148424 and all(t["exact"] for t in tests),
          "Separate route tests")
    limit = report("speed/edge4-final.json")
    check(limit["exact"] and limit["cases"] == 168, "Pool edges")
    canal = one(rows("speed/saved-routes4-groups.csv"), area="Panama")
    check(canal["distinct"] == canal["allowed_direct"] == "420" and
          canal["denied_direct"] == "0", "Canal access")
    saved = report("speed/saved-routes4-record.json")
    check(saved["same_outputs"] and saved["calls"] == saved["stats"]["checked"] == 1036,
          "Recording-mode access comparisons")
    replay = report("speed/replay-Speed4Final.json")
    check(replay["all_same"] and replay["paired_commands"] == 32 and
          replay["quiet"]["hash"] == live["candidate"], "Speed 4 replay")
    check(report("speed/voyage-ship4final.json")["equal"], "Modeled ship cases")
    batches = rows("speed/panama-time4.csv")
    t = [median(int(r[c]) for r in batches) / 1e9 for c in ("reference_ns", "new_ns")]
    check([round(x, 3) for x in t] == [2.947, 1.467], "Canal replay timing")
    print("Routes        282,866 same-request checks and 148,424 controlled comparisons reported equal")


def final_trial():
    replay = report("speed/replay-Speed4Final.json")
    cases = rows("speed/cargo-Speed4Final.csv")
    reference = rows("cargo/air-replays.csv")
    check(len(cases) == 32 and len({(r["build"], r["seat"], r["case"]) for r in cases}) == 32,
          "Final cargo coverage")
    # The replay used the Cargo 2 recording variant as reference for BOTH modes.
    # The quiet program does not export the local preview skip counter.
    for r in cases:
        ref = one(reference, build="Cargo2", seat=r["seat"], case=r["case"])
        check(r["name"] == "Speed4Final" and r["build"] in ("Cargo2", "Quiet2") and
              r["as_before"] == r["full_text"] == "True", "Final cargo mode or result")
        check(all(r[k] == v for k, v in ref.items() if k not in ("build", "skips")),
              f"Final cargo {r['build']}/{r['case']}/{r['seat']}")
        check(r["skips"] == (ref["skips"] if r["build"] == "Cargo2" else ""),
              "Recording-only preview count")
    for mode in ("quiet", "recording"):
        case = replay[mode]
        check(case["compared"] and case["routes"] == 31 and case["visits"] == 4027,
              f"Scheduler {mode}")
    program = one(rows("history/source-identities.csv"), input="Speed 4 quiet program on host")
    check(program["sha256"] == replay["quiet"]["hash"], "Quiet program identity")
    first, second = (report("speed/tide4-" + phase + ".json") for phase in ("quiet", "resume"))
    check(first["files"] == second["files"] and len(first["files"]) == 1 and
          first["campaign"] == second["campaign"] and first["campaign"]["advanced"] == 1742,
          "Quiet save and recording reload inventories")
    print("Final trial   32 cargo results match Cargo 2. Same save identified in both modes")


if __name__ == "__main__":
    manifest()
    history()
    spy_evidence()
    recordings()
    escorts()
    cargo()
    checks()
    selections()
    baseline()
    previous_speed()
    routes()
    final_trial()
    print("Final change  Paired timings used for the Speed 4 estimate (two single-player runs)")
    timing()
    print("PASS. Checks use the supplied results. No game, raw recording or network required.")
