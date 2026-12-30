# Turnarounds at LAX

[Early morning](https://xberenguer.github.io/mini-world-blood/la/#view=1798635600000,-15300000,-12000000,1600) · [Afternoon](https://xberenguer.github.io/mini-world-blood/la/#view=1798668000000,-15300000,-12000000,1600) · [Cart at gate 73](https://xberenguer.github.io/mini-world-blood/la/#view=1798644662041,-14689000,-12253000,16000) · [Push at 76A](https://xberenguer.github.io/mini-world-blood/la/#view=1798645151000,-14578000,-12378000,15000)

Watch the plane at 76A for forty seconds. It starts parked with its lights
off, enables the position lamps and red beacon, and rolls back along the
yellow line. The bridge stays at the gate. The aircraft fades during the
last seven seconds. At the airport overview on December 30, 2026, the
simulation has 83 aircraft on stands at 05:00 Pacific and 36 at 14:00.
The links use the public viewer and need a build with the stand survey.

## Where the aircraft fit

The [dated Overpass query](lax.osmql) covers the airport.
Map geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [packed derivative](../../src/laxstandmap.blood) carries the same license.
The December 30, 2026 01:50:36 UTC snapshot contains 148 gate nodes and
385 parking lines across passenger, service and cargo areas. The builder
matches 123 terminal or remote positions by reference and proximity. It
requires a line at least 38 m long with one end at least 12 m closer to
the gate. It accepts that endpoint within 60 m, or within 80 m if a
boarding bridge tip is less than 12 m away. The aircraft points along
the final 10 m. Positions use the [LA projection](../../src/laprojection.blood),
20 cm line simplification and 12.5 cm coordinate increments.

| Largest allowed envelope | Positions | Example types |
| --- | ---: | --- |
| Regional | 8 | E175 |
| Short narrow-body | 1 | A320 |
| Narrow-body | 74 | A321, 737-800, 737-900 and MAX 8 or 9 |
| Medium wide-body | 8 | 787-9 |
| Large wide-body | 29 | 777-300ER |
| Paint only | 3 | 30A, 34A and 52B |

The placement check uses the full [shared aircraft outline](../../src/airportdetail.blood)
including engines, wing sweep and stabilizer. Each occupied stand has at
least 1 m clearance from [rendered roofs](../../docs/la/BASINBUILDINGS.md#sources)
including the [international terminal](LAX.md#terminal-complex-and-courtyards),
1.5 m between adjacent aircraft envelopes, and 3 m to the nearest taxiway
or taxilane axis throughout the modeled 7.5 m of motion. The roof margins
rule out 30A and 34A. Another commuter position leaves too little space at
52B. All 116 surveyed bridge axes are included. The builder retracts 23
tips along those axes to avoid the wing and body sweeps. Bridge height,
width, finish and static extension are approximations. Gates and aircraft
are shown at their mapped scale through the zoom range.

## What determines a visit

The [BTS reporting carrier series](https://www.transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=FGJ)
provides local actual times, delays, carrier and aircraft pairing keys.
The [field definitions](https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ)
and the September 2026 archive below are sufficient to reconstruct both
hourly curves. Of 30,900 records involving LAX, 194 were cancelled or
diverted. The central 28 days, September 2–29, had 14,414 eligible arrivals.
The following departure had to be the next observation for the same
aircraft and reporting carrier. That excludes 255 unmatched arrivals and
300 intervals outside 10 minutes to 24 hours. The 13,859 retained stays
include 2,655 overnight, with an observed median of 83 minutes. Mean
domestic occupancy ranges from 44.82 at 14:00 to 102.29 at 05:00.

[Blood](../../src/laxvisits.blood) interpolates the two cumulative hourly
counts. It assigns tickets in time order across a nominal 148 positions
times 28 days, using the [LAWA planning inventory](https://www.lawa.org/sites/lawa/files/2025-04/LAX%20Series%202025DEF%20OS.pdf#page=205)
as a reference. The 120 eligible stands sample that pool. They receive
the same deterministic reservations on rewind. On clock-change Sundays
the model stretches or compresses 01:00–04:00 to preserve continuity.
The curves describe a typical day. Individual durations, international
activity, operators and flight-to-gate assignments are simulated. The
boarding clock runs independently of [runway operations](LAX.md). The
missing tow route, tug, taxi clearance and gate-to-runway handoff still
need local evidence.

The [July 2026 airline map](https://www.flylax.com/sites/lax/files/2025-07/LAX%20Airline%20Location%20Map.pdf#page=1),
[Terminal 2 information](https://www.flylax.com/terminals/terminal2) and
[preferential use table](https://www.lawa.org/sites/lawa/files/2025-12/FY%202025%20LAX%20Annual%20Financial%20Report.pdf#page=108)
inform the choices. The September pairs give Southwest 1,932 of 2,516
combined Southwest and JetBlue visits for the Terminal 1 mix. Other mixes
illustrate compatible airframes for Delta at 2 and 3, American at 4,
Alaska and Air Canada at 6, United at 7 and 8 and occasional British
Airways and Volaris at Bradley. Unassigned operators, the separate
commuter pier and [remote positions](https://www.lawa.org/sites/lawa/files/2026-02/ASM%202026.02.pdf#page=1)
use neutral colors. The [Terminal 5 closure](https://www.lawa.org/news-releases/2025/LAX%20ANNOUNCES%20TERMINAL%205%20CLOSURE%20TO%20MAKE%20WAY%20FOR%20MAJOR%20TRANSFORMATION)
excludes its main concourse for all replay dates. The layout uses one
survey edition even during historical weather replays.

## Reproduce

Keep downloads outside the checkout. The geometry check uses Python 3.11
or later with Shapely 2, pyproj and the [LA basin checker](check_la_basin_color.py)
dependencies. Set `LA_MAPS` to the folder with the published
`la-basin-buildings.bin` and `la-basin-repairs.bin`. The archive check uses
standard Python. The runtime reads only the compiled geometry and curves.

```sh
scratch=$(mktemp -d)
curl -fsS -A 'MiniWorldBlood/0.1 (https://github.com/xberenguer/mini-world-blood)' \
  --data-urlencode data@tools/terrain/lax.osmql \
  https://overpass-api.de/api/interpreter -o "$scratch/lax.json"
python3 -B tools/terrain/lax_stands.py "$scratch/lax.json" "$LA_MAPS"
curl -fsS 'https://www.transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2026_9.zip' \
  -o "$scratch/month.zip"
python3 -B tools/terrain/lax_dwell.py "$scratch/month.zip"
blood test --release --guard -k 'LA LAX' -k 'KLAS flight lights'
```

From the prepared public LA data directory, check these fixed printable
ASCII frames with the native binary. The last two share the same camera.

```sh
./la --la-view 1798635600000 -15417000 -12240000 435
./la --la-view 1798668000000 -15417000 -12240000 435
./la --la-view 1798644600000 -14630000 -12300000 4900
./la --la-view 1798644662041 -14689000 -12253000 16000
./la --la-view 1798645151000 -14578000 -12378000 15000
./la --la-view 1798645190000 -14578000 -12378000 15000
```
