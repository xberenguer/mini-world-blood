# How much additional traffic travels each Vegas road

A measured route, a local trip and an extra stream can all cover the same pavement.
The old supplemental timetable filled thousands of places where other schedules
already carried most or all of the intended traffic. Preserve the timed surveys,
vehicle identities, junction reservations and route connections. Admit fewer
additional bookings at their origins. The result is a game estimate.

## Which cars make the trip

[The offline tool](../tools/terrain/valley_demand/README.md) estimates a
remaining budget from road class, counts, local access and scheduled traffic.
It includes a reason for each path in its optional audit. The [reader](../src/flowdemand.blood)
accepts 171,095 little-endian integers in path order, 684,380 bytes in all,
only with the matching VLF1 edition. Each value is a chance in a million.
The packet stays beside the private road survey as `valley-demand.bin`. Its
SHA-256 is `7dd44e061c01cdb8e33280f5598ecb6008b831c8586c08dd125b628e6a5b43db`.
The reader checks the length, CRC32C, range, number of zeroes and held paths.
Without a compatible companion the app reports a fallback to class estimates.
The six access holds stay closed in that mode. A fallback lacks the detailed
overlap check and cannot be used for the weekly results below.

The draw uses the path and original unwrapped booking. All sections, camera
positions, service vehicles and queue checks use that same draw. Existing
attendance, access gates, weather and road restrictions still apply.
An omitted responder cannot make a follower yield. A responder cannot claim
a departure slot already used by another car. No priority vehicle is added
to replace an omitted one. [Response duty](SERVICE-COUNTS.md) uses the
remaining population. [I-15 inner lane timing](INNERPACE.md) is separate.

## Repeating the test

* Run `./projector --valley-flow-check` for the original geometric coverage.
  It probes the Commerce turn on both the full timetable and the admitted one
  when the additional table is present.
* Run `./projector --demand-week` for the January 4–10, 2027 Pacific origin
  week. Use `./projector --demand-ledger 2> week.log` to include one CSV row
  per path with `lane,rank,keep_ppm,baseline,retained,mon,tue,wed,thu,fri,sat,sun`.
  These are departures with a common origin clock. A downstream count at a
  fixed point can include cars that departed the previous week.
* Run the four-day and three-day [service checks](SERVICE-COUNTS.md) to
  measure time occupied, distance and positive light pulses. Count a section
  once for distance, a departure once for demand and a whole journey once
  for assigning duty.

Of 4,298,588,083 candidate bookings after normal attendance, 191,940,602
remained. That averages about 27.42 million short supplemental path starts
and 9.80 million vehicle miles per day. A path start is often a fragment of
a trip. It cannot be used to count people, registered vehicles or complete
journeys. The schedule keeps 65 paths empty under full regional coverage
and six pending access review. Thirteen other residential dead ends had
zero supplemental starts in one direction this week. Each had a two-way
household or regional schedule and four to eight reverse supplemental starts.
All thirteen quiet directions resumed by January 13 in a second origin check. The first and last weekday and weekend bookings produced
851,570 section checks with zero missing poses, before camera occlusion.

## Limits on comparisons

At 225 positions already covered by regional through allocations, summing
the scheduled daily budgets and mean supplemental origin counts gave
0.92% weighted absolute deviation from the same 2025 NDOT daily targets.
All 225 estimates were within 10%. This is a check on double counting using
the calibration data. It does not validate actual crossings for those dates.
At 62 partially allocated positions, only 23 were within 10% and 39 fell
short. Missing streams, turns and other populations need separate accounting.
The remaining 541 candidates are still under review. Do not extrapolate
from the allocated positions to the valley or treat a quiet street as closed.
