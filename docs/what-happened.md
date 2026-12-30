# Why our two games drifted apart

In a long Supreme Ruler 2030 campaign, we could play for weeks of game time before a warning said our computers disagreed. Some days also took much longer to finish. We investigated the two problems separately on Windows build 12.1.1376.

## What we saw

Some of our first clues involved spies. A spy could be captured on one computer and still be working on the other. Later we found ordinary units with spy orders. We needed to know whether the spies were starting the problem or showing us that the two games had already drifted apart.

Each computer keeps its own copy of the world. They exchange orders and work out the results locally. Even when the orders arrive on time, the results can differ if the two computers disagree about which unit an order refers to or where that unit is.

## How we found the cause of two kinds of desync

We paused at the same game minute, kept both saves and compared the units, their orders and their passengers. The host’s daily checks told us when the game first noticed a difference. We then recorded what each computer did minute by minute and worked backward from the warnings.

Across three sessions, both computers ran the same 493,869 ordinary commands at the scheduled times. The clearest clue came from a ship that loaded three planes when neither computer was running a new order.

On 31 December 2034 at 18:06 in the game, a Philippine landing ship picked up three reserve aircraft on the host. The guest’s ship picked up nothing. The planes were due to deploy 22 minutes later.

In a replay, the computer preparing the order could already see a preview of the planes at the port. Its ship treated them as available. When the orders took effect, the host moved the ship with the planes aboard. The guest sent the planes by air.

Boarding also removed three attached missiles in the replay. Each missile had a place on the game’s list of things to update. The next minute the host had three fewer entries. The recorded random values began to differ, and hours later the computers combined some spy teams differently. By the time we paused, 242 units across 42 countries differed in the fields we checked.

## What we changed

**Loading.** A Brazilian artillery unit had also boarded a transport 17 minutes early. We made ships wait for the real deployment before loading a unit shown only in a preview. Cargo 1 covered land units. Cargo 2 extended the check to aircraft. The replays stopped the early pickups, and a unit that was ready and waiting could still board.

**Escorts.** A temporary transport could disappear while an order to escort it was waiting. One computer could remember the old target while the other found nothing. We made both computers look up the ship and its target again when the order ran. They agreed in all 40 test cases, and valid escorts still worked.

## Were the spy problems real?

Yes. In a separate recording, both computers gave the same Recon order to the same unit number. On the host it belonged to a Bulgarian spy. On the guest it belonged to a North Caucasus garrison. The garrison received the order. We have no evidence it carried out the mission.

The starting saves already disagreed about that number. Across three earlier save pairs, we found 67 cases of ordinary units holding spy orders and 36 cases where the same number belonged to different countries’ spies.

In the aircraft and escort cases, the ships differed first. In the artillery case, the computers agreed on spy captures and splits throughout. We can explain how ship problems can lead to spy differences. The earliest spy incidents have too little evidence to say what started them.

We left the spy rules alone. For a campaign that had already split, we backed up the host’s save and chose **Always Transfer** so both players restarted from that copy. At turn 879, the 200 conflicting unit numbers and 22 misplaced spy orders were gone after the reload. This kept the host’s history. It could not undo earlier losses or combine both versions of the world.

## How much faster was the game?

We used Cargo 2 as our starting point. It had the desync fixes and none of our speed changes. In the January 2035 single-player test at Fastest, it ran **100.3 game days per real hour**.

We cut down on repeated work when the game updated units and looked for routes. In one test, five ships took about half the time spent in the main route finder. We made each search cheaper and kept the same movement rules, route updates and sync checks.

Speed 3 Preview reached **133.9 days per hour**, a **33.6%** improvement measured alongside Cargo 2. Our earlier chart puts Speed 4 Trial at **about 144.8 days per hour**, an **estimated 44.4% gain** over Cargo 2. We estimated that last figure using a separate test of the final change. We did not time the untouched retail game or measure the speed gain in multiplayer.

## Did it hold up in multiplayer?

Both players used Speed 4 Trial in our 28 December 2026 session. The host recorded **165 consecutive turns with both daily checks passing**. That is encouraging for this campaign. We lack a paired recording for that session, and we know the daily checks can miss some differences.

We’d like BattleGoat to check automatic loading, retired escort targets and the identity of units receiving orders on the current build, then repeat the speed tests on other campaigns.

[Reproduction steps](reproduction.md) · [Spy evidence](spies.md) · [Technical timeline](desyncs.md) · [Timing details](performance.md) · [Repository overview](../README.md)
