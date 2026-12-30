# LA roads in the public edition

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798513200000,-17647000,-2258000,4000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-freeway.webp"><img src="../gallery/la-freeway.gif" alt="Headlights and tail lights crossing the I-10 and I-405 interchange after dark" width="100%"></picture></a>

[First and Broadway at 7 p.m.](https://xberenguer.github.io/mini-world-blood/la/#view=1798513200000,-242000,-11000,11000) · [I-10 at I-405](https://xberenguer.github.io/mini-world-blood/la/#view=1798513200000,-17647000,-2258000,4000) · [Welcome at Council](https://xberenguer.github.io/mini-world-blood/la/#view=1797552309427,-1753938,1335375,14000)

The [public check](../../src/roadpublicla.blood) verifies specific roads, trips,
lamps and access restrictions that work without the local street graph. **It
cannot certify neighborhood coverage.** The [complete street check](LOCALTRIPS.md)
still needs four matching files and its own tests. Never use the public result
to clear a failed private check.

## Which data ran

Select the edition before loading traffic. The public check inspects each
of `la-graph.bin`, `la-graph-windows.bin`, `la-graph-opposed.bin` and
`la-demand.bin` without following symlinks. Only four missing paths qualify.
A partial install, an empty file, a dangling link or another inspection error
fails. A complete install belongs to the original [private checks](../../src/roadordercheck.blood).

The [native loader](../../src/viewproof.blood) and [LA validator](../../src/lacity.blood)
must accept these 21 registered files together. Names below omit `.bin`.

| Owner | Required files |
| --- | --- |
| Regional geography and roads | `la-basin`, `la-regional-roads`, `la-regional-traffic` |
| Regional buildings and ground | `la-basin-buildings`, `la-basin-ring`, `la-orange-buildings`, `la-basin-repairs`, `la-yards`, `la-freeway-plants`, `sepulveda`, `la-sepulveda-ground` |
| Civic Center and Echo Park | `la-ground`, `la-cover`, `la-roads`, `la-echo-roads`, `la-buildings`, `la-echo-buildings`, `la-roofs` |
| South Park | `la-south-roads`, `la-south-cover`, `la-south-buildings` |

Optional material, imagery, weather and ship observations do not supply
road coverage. The release check for [I-710 port traffic](../ROADCHECKS.md#la-harbor-approaches)
runs separately.

## What to expect on the roads

The clock checks use Thursday December 17 and Saturday December 19, 2026,
in Pacific time. The reference counts below come from earlier surveys.
The scene models individual trips. A booked ticket may be hidden by a
deck, fall outside the camera or share a low-detail representation.

* [Regional freeways](../../tools/terrain/LA_REGIONAL_TRAFFIC.md) use the
  [2026 Census roads and July 2024 Caltrans classification](../../tools/terrain/LA_REGIONAL_ROADS.md).
  LRS1 has 883,534 segments. LRT1 selects 4,954 links on 30 directed paths.
  For each of 15 paired Caltrans 2024 sections the test conserves both
  directions' combined daily reference and both weekday peak hours.
  All 3,450,000 tickets per test day must have unique in-range ordinals
  and valid spacing. These are section totals, so one journey could count
  at several sections. The [lane checks](../../src/roadfreewaycheck.blood)
  retain 179 supported spans covering 400.00459 of 1,044.53829 directional
  km. Extra lanes remain unverified elsewhere. Twenty registered Monterey
  Park crossings include ten ladders. Their local approaches need LST1.
* [US 101](../../tools/terrain/LA_ROADS.md#us-101-through-traffic) uses
  165,750 through trips daily, 75% of the 2024 Caltrans daily reference of
  221,000. Three lanes each way pass nine deck exclusions per lane and an
  exposed control. The model limits the busiest hour to 10,125 trips.
* [Broadway](../../tools/terrain/LA_ROADS.md#historical-counts) uses LADOT
  quarter-hour counts from April 16, 2015 and February 1, 2014, with
  through shares inferred from March 23, 2017. Northbound and southbound
  totals of 8,815 and 8,009 yield 5,922 and 4,795 weekday through trips.
  Weekend totals of 8,863 and 6,186 yield 5,954 and 3,702. Test the
  modeled discharge phases at 12 stops per direction. The [New Year order](../ROADCHECKS.md#freeways-and-dated-access)
  closes 15 records each way between Second and Temple from December 30
  at 5 p.m. until January 1 at 6 a.m. Replay forward and backward at
  First, including the empty interval immediately after reopening.
* [Central routes](../../src/lacentral.blood) use 2024 HPMS references
  for Main northbound, Third westbound, Spring southbound and Fifth
  westbound. Modeled daily admissions are 2,779, 5,733, 3,122 and 3,895.
  At Welcome and Council, paired LADOT approaches on July 28, 2015
  bound the through scenario at 81 northbound, 104 southbound, 179
  eastbound and 160 westbound. Both test days reuse those totals.
  The test holds the first northbound Welcome car at Council for two
  matching images 500 ms apart and checks that it moves after release.
* [Sawtelle](SAWTELLE.md) and [Alameda](ALAMEDA.md) use eight registered
  links for February 4, 2024. Hold light and test rain fixed, then switch
  to the same time a week later. The extra water disappears. With no rain
  both images must match. Only the selected eastbound I-10 and
  [I-210 Arcadia](ARCADIA.md) paths have the additional slowdown at their
  respective report times. Timing, spray and speeds are estimates.

## Visible controls

These are isolated road renders with the complete public data and no
building occlusion. Coordinates are metres east and north of City Hall.
Day and night use UTC milliseconds `1798473600000` and `1798513200000`.
For Welcome use `1797552314827` and `1797567011410` after the stop.
Each pair below records the first day and night draws in the native
release build of the check. The test compares 500 ms of movement in
both working pixels and printable ASCII, a five-hour backward seek, an
identical return and a fully masked frame.

| Camera | East, north | Close zoom | Close draws | 1× draws |
| --- | --- | ---: | ---: | ---: |
| I-10 at I-405 | −17647, −2258 | 4× | 139 / 134 | 545 / 536 |
| US 101 and Broadway pass | −532, 992 | 12× | 48 / 37 | 549 / 474 |
| Broadway only | −242, −11 | 11× | 9 / 9 | 48 / 57 |
| Central streets | −350, −100 | 4× | 13 / 9 | 23 / 20 |
| Welcome at Council | −1753.9375, 1335.375 | 14× | 1 / 1 | — |

The [earlier isolated I-10 example](../../tools/terrain/LA_REGIONAL_TRAFFIC.md#load-and-replay)
lists 544 and 602 at 1×. On source `4c9d5241` with this check,
both district masks 0 and 7 produced 545 and 536, then 544 and 535 two
seconds later. The exact contribution from changes in lane visibility,
timing and clipping remains unresolved. Preserve both measurements.

[Hermosa and Manhattan Beach](SOUTHBAY.md) use July 18, 2026 and the
[Long Beach Passport](PASSPORT.md) uses Friday December 18 at 12:10:34 p.m.
Test the registered public pavement, 1.2 s of movement, another owner, an
excluded date and complete occlusion. Only the curb remains at the
Passport stop on Christmas. None of these windows receives LRT1 traffic.

[Fixed lamps](../../tools/terrain/LA_ROADS.md#street-lighting-after-dusk)
are tested with traffic absent. LAR1 uses OpenStreetMap contributors'
December 28, 2026 road snapshot and December 29 Bureau of Street
Lighting selections. Civic Center, Echo Park and South Park respectively
carry 6,957, 2,731 and 6,007 mapped fixtures. Compare the full frame to
the same pavement with lamps removed at light levels 0, 128, 224 and
256. Check three LED cores, sodium and a fifth fixture in the remaining
family. Civic segment 158 at 706.6875, 162.6875 must stay unchanged at
32×. Lamp colors are estimates. Regional LRS1 has no pole inventory.

## Release limits

A native release probe rejected 21 missing files and 21 single-bit
changes, one per public input. For each private filename it rejected
an empty file, a one-byte file, a directory, a dangling symlink and a
symlink to a file. The unmodified set passed before and after those
62 failures. Run the [packaged release procedure](../ROADCHECKS.md#release-procedure)
separately, including guarded tests, road, ASCII and camera checks.

The public data cannot verify the 178,399 LST1 paths, the 177,836 full
and seven partial schedules, opposing geometry, all Monterey Park
approaches, 136 local and ten Spring closure edges, local admission after
reopening or reachability of every residential street. The
[demand builder](../../tools/terrain/la_local_demand.py) needs an existing
matching graph and source tables. It cannot regenerate missing geometry
from LRS1. Keep these gaps open in the [network audit](../ROADNETWORK.md).
