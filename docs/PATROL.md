# Fictional roadside stops

On the joined Las Vegas map, watch for an existing car and a patrol vehicle moving together toward the outside shoulder. The lead car signals, both brake, and the patrol vehicle waits behind it. The lead car signals back into its own lane before the second vehicle follows. With the optional pursuit scene enabled, the lead car sometimes hesitates, briefly picks up speed and yields a little farther along the same shoulder.

Both participants are fictional computer-controlled drivers. The scene takes no control of a player. No real patrol positions, calls, enforcement patterns or individual records are used. Times, gestures and the choice of participants are game design decisions. The simulation makes no claim about a real event or a place to stop.

## Replay after integration

Use the joined valley survey at scale 128. Begin at the first time and follow the pair for about 45 seconds. The clock values are Unix milliseconds.

| Scene | Camera x,y | Begin | Parked together |
|---|---|---:|---:|
| Ordinary stop in daylight | 4480,3766 | 1792189552000 | 1792189572000 |
| Brief pursuit in daylight | 4508,3786 | 1787851142000 | 1787851167000 |
| Brief pursuit at night | 4508,3786 | 1791455220000 | 1791455247000 |
| Following traffic rules out a stop | 4508,3786 | 1787591913000 | None |

## What the model checks

- [Booking](../src/patrol.blood) admits at most one candidate pair per UTC release hour. Both must already have consecutive reservations in the same outer stream. The lead must be a passenger vehicle and the follower an existing synthetic patrol unit. A missed trip, another stop on the same side, a close follower or an incompatible survey cancels the scene. A separate one-in-six draw among eligible pairs requires explicit pursuit permission. Passing `false` to `patrol_watch` keeps ordinary stops.
- [Geometry](../src/valleyi15.blood) comes from the joined map. The existing exposed pavement, its approach and the uninterrupted outside margin were checked against the local May 16, 2024 aerial survey and the 2022 USGS Clark County elevation survey. The model uses that shoulder and adds no turnout, lane, sign or permanent light. The exact stopping positions are illustrative. A short map, covered rows or changed registration fails the check.
- [Motion](../src/patrolflow.blood) uses the original order, paint, identity and following clock. A single nondecreasing progression serves both cars. The rear rest point trails by 800 ms of road distance, about 7.38 source samples. Neither car advances past its original reservation. The maximum delay is 22 seconds. The next admitted booking needs at least 4.3 seconds of additional room, leaving 1.78 seconds after the underlying model’s worst relative pace variation. The delay returns to zero before the map handoff.
- [Driving preference](../src/driverhabit.blood) uses the lead car’s persistent ID. Higher risk increases the brief pickup after the hesitation. Risk alone never selects a stop or a pursuit.
- [Lamps](../src/patrolink.blood) use one small corner indicator and normal brake lighting. The existing native patrol bar keeps its own phase. The overview adds its light through the normal area filter. Both views use the same poses and the shared printable ASCII pass.

## Review

[Six isolated tests](../src/patroltests.blood) cover admission, refusal, survey damage, separation, recovery, seeks, indicator sides, native damage tracking and overview clipping. Run the guarded Blood tests matching `Patrol stop` and the normal road and ASCII checks after adding the hooks. Compare moving and held cameras, odd offsets, daylight, dusk and night, changes of scale and a reverse seek. Check the stop, restart and subsequent return to the ordinary schedule.

An independent numerical replay of the 2026 UTC roster found 26 eligible pairs, including six with the optional variant. Sampling every 20 ms gave 4.7–12.5 seconds with both cars at rest. These are model checks awaiting visual verification in the integrated game. Los Angeles and other cities remain disabled pending their own verified geometry, traffic reservations and visual checks.
