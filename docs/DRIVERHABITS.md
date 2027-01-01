# Driver habits and road pace

A driver keeps a pace preference on both legs of a trip. A clear stretch
lets it show. A slower predecessor, a booked crossing or a short approach
takes priority. These are simulation estimates. No real driver, violation
or live speed is identified.

## Identity and history

[DrivingHabit](../src/driverhabit.blood) is a pure function of a positive
identity. `driving_habit(key)` returns a score from 0 to 999, a base reaction
of 0–300 ms, preferred stopping room and line setback in thousandths of
a source sample, and a 1–9% coasting preference. Zero or negative keys
give an empty result. Check `.key` because zero is a valid risk score.

| Source | Habit key | Scope |
| --- | --- | --- |
| Paired street or I-15 trip | `trip.id` | Same outward and returning driver |
| [County inventory](VEHICLES.md) | `driving_vehicle_key(v)` | Existing I-15 alias when linked, otherwise the sparse vehicle key. Keep `v.key` for the physical ledger |
| Survey approach | `road_habit_key(ticket,stream)` | Recurring illustrated body on its original positive dispatch stream. Different streams can reuse a ticket |
| Explicit driver assignment | Assigned operator’s stable habit key | A temporary driver can have different habits while the vehicle keeps its odometer |

Only the registered I-15 links have a county identity in the paired road
model. A survey body can recur without proving ownership. A camera move,
calendar change, skipped frame, new paint or cache eviction never reseeds
a trait. A roster slot and a registration number are unsuitable keys.

[History](../src/driverhabithistory.blood) has two independent sources.
`driving_history(trip)` reads admitted earlier legs, the previous departure
and the red at that leg’s first free arrival. This red excludes the rest
of a queue. With at least two earlier legs, each full second beyond 14 s
adds 1 ms to an ordinary stopped through leader’s reaction, up to 45 ms.
Total reaction stays within 300 ms. The existing two-thirds weighting
moves the start of rolling by at most 30 ms. Timed sites, special releases,
turns, short holds and emergency services keep their established treatment.

`driving_motor_history(q)` projects one validated motor checkpoint on
demand. It reports distance since the opening reading in millimetres,
legs including partial travel, unmeasured time and a blocked flag. The
vehicle key remains separate from the habit key. Keep the original
equipment, opening reading and scenario on a seek. Neither source infers
missing trips or writes a lifetime event log. The frame loop never scans
the register or opens a motor history.

## Speed references

`driving_target_mmps(risk,mph)` converts a representative reference in
1–100 mph to a desired free speed in mm/s. Invalid input returns zero.
Scores 0–937 request 90–100% and 938–999 request 103–112%. The latter
preserves the original one-in-sixteen I-15 draw. These fractions describe
preferences. A high score alone cannot establish an actual speeding event.

| Road family | Representative mph | How the model uses it |
| --- | ---: | --- |
| [I-15](I15FLOW.md) through lanes | 65 | Limit additional open-road motion using the projected span or surveyed lane clock |
| Illustrated Strip and Desert Inn | 30 and 45 | Soften Strip variation and bound the two outer portions of each long Desert Inn run |
| Flamingo, Paradise, Sands and Spring Mountain | 35 | Estimate for each mixed route pair with a fixed timetable |
| [Washington and Rancho](WESTTRAFFIC.md) | 35 and 45 | Change the approach to a known red |
| [West Russell](HACIENDATRAFFIC.md) and [Durango](DURANGO.md) | 45 | Same approach rule |
| South Strip, Tropicana, Sinatra and southern Russell | 30 on the Strip, 35 elsewhere | Estimated approach references |
| [Downtown tracks](NORTHROADS.md) and airport approaches | 25 | Estimated approach reference |

The Nevada OpenStreetMap snapshot dated 2026-12-26 supplies the local
road evidence. [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. The sampled I-15 mainline has a consistent 65 mph tag. Surface
tags vary along routes. These constants are for the illustrated corridors
and do not resolve individual signs, temporary restrictions, ramps or
vehicle classes. Other cities require their own routing and speed evidence.

## Limits of the motion model

* [Freeway following](../src/freewayfollow.blood) retains the actual
  predecessor, personal gap, 72 ms blend and 10.5 s lookback. Ordinary
  drivers get no long pulse where the reference clock already reaches
  65 mph. The short signed correction and emergency timing remain.
* [Street pace](../src/streetstyle.blood) acts only above the existing
  280 ms following allowance and gives back the entire advance before
  the next protected boundary. The fast middle bend on the uninterrupted
  Desert Inn path gets no additional ordinary advance.
* [Survey coasting](../src/roadpace.blood) requires a long enough approach
  and at least 12 s of hold. It may increase lift or begin coasting later,
  never accelerate into a red. Replay keeps the original stored width and
  percentage format. Unknown speed references retain the previous lift.
* These are bounded changes inside an existing schedule. They cannot
  enforce a hard maximum. For example, the faster illustrated I-15 pair
  already averages roughly 77 and 73 mph over the fixed path. A different
  end-to-end speed requires joint changes to dispatch, detector times,
  joins and dependent reservations.

## Checks

Run `blood test --release --guard -k 'Driver habits'` for the
[identity and motion](../src/driverhabittests.blood) and
[survey replay](../src/roadpacehabittests.blood) cases. Also exercise
I-15 following, street style, survey bookings, responder releases and
motor history. Recheck the projected chord tests after any change to the
path, projection or lane clocks. Compare the same bookings in cold and
warm frames, after a rewind and on both sides of a zoom transition.

## The bend on Desert Inn

The [linked road clock](../src/roadlimit.blood) redistributes travel time over the original 32 knots. The isometric map represents more ground per vertical sample than per horizontal sample. Using equal drawing speed on the bend made ordinary drivers briefly accelerate. The fit preserves endpoints, controlled spans, queue reservations and the whole journey time. It rejects edited source knots and unfamiliar offsets.

On the two clear runs a one-second sliding speed test sampled every 20 ms across 4,408 recurring identities. Peak ordinary eastbound speed went from 51.84 to 44.91 mph and westbound from 49.36 to 44.81 mph. Upper-band drivers can still exceed the 45 mph reference. Peaks in that group were 47.78 and 45.93 mph. These are modeled ground distances at the linked approach offset, with no queues. No inference about the posted limit on another link follows from this test.

A person's [custody record](CUSTODY.md) carries their own preferences. [Dispatch selection](SERVICE-COUNTS.md) distinguishes an active response from a return in the same vehicle.
