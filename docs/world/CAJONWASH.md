# Cajon Wash in the February 2024 storm

At 00:30 Pacific on February 5, 2024 the National Weather Service recorded
flooding on Keenbrook Road west of Cajon Boulevard near Cajon Wash. See the
[SGX report from Fire Dept/Rescue archived by Iowa State](https://mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py?wfo=SGX&sts=2024-02-05T08:15Z&ets=2024-02-05T08:45Z&fmt=csv)
and [NWS San Diego's 2024 review](https://www.weather.gov/media/sgx/climate/Yearly/2024.pdf#page=2).

Look west of the [drive](DRIVE.md) at 332.500 km. At 1.5× both low
crossings of the side road are visible. At 2× one remains in frame.
At 337.789 km the wash passes under the freeway near Devore. Use 7× or
14× to see streaks carried around the bends and under the bridge.
The flood report identifies the road and instant. It does not distinguish
the two fords or give a duration. Both show surface water with a 15-minute
visual fade on each side of the report. There is no simulated closure,
speed restriction, rescue or change to any vehicle.
Farther north, compare the [Mojave River at Victorville](VICTORVILLE.md)
under a different bridge during the same storm.

## Replay

The optional `i15-wash.bin` uses **UTC at the car**, including elapsed
drive time. For a host with the layer enabled, these are the start clocks
and `--drive-at` arguments for the current [timetable](DRIVE.md).

| View | Start UTC ms | Distance mm | Zoom × 1000 | UTC at car |
| --- | ---: | ---: | ---: | --- |
| Keenbrook Road | 1707109961109 | 332499700 | 1500 | Feb 5 08:30 |
| Devore near the upstream peak | 1707116922937 | 337789320 | 14000 | Feb 5 10:30 |
| Devore by day | 1707150697747 | 337770120 | 14000 | Feb 5 19:56 |
| Same daylight view one week later | 1707755497747 | 337770120 | 14000 | Feb 12 19:56 |

Call [`trip_wash(mut field,v,raw,day,wet,now)`](../../src/tripwash.blood)
after ground vegetation and before secondary roads. Call
`trip_wash_ford(mut field,v,raw,day,wet,now)` immediately after the secondary
roads and before `trip_trunk`. Both use the projected 1280 × 832 working
field. The first returns the count of submitted survey chords, the second
the count of low crossings. Use the usual 0–256 daylight and wetness inputs
and `now` in UTC milliseconds. Absent or invalid data and times outside the
archived window leave the scene unchanged. This is a historical replay.

## Measurements and assumptions

* [USGS 11063510](https://waterdata.usgs.gov/monitoring-location/USGS-11063510/)
  measures Cajon Creek below Lone Pine Creek near Keenbrook. The file covers
  **2024-02-04 00:00 through 2024-02-08 00:00 UTC**, inclusive, with 385
  approved 15-minute discharge readings in cubic feet per second, parameter
  00060. The [USGS series](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&monitoring_location_id=USGS-11063510&parameter_code=00060&datetime=2024-02-04T00:00:00Z/2024-02-08T00:00:00Z&limit=500)
  drives the entire reach without an assumed downstream lag. Only the
  upstream measurement is observed. The same interval never loops.
* © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The
  [dated query](../../tools/terrain/i15_wash.ql) uses the report instant,
  February 5 at 08:30 UTC. Waterways [165583509](https://www.openstreetmap.org/way/165583509)
  and [466422452](https://www.openstreetmap.org/way/466422452) share ford
  nodes [9622939996](https://www.openstreetmap.org/node/9622939996) and
  [54550686](https://www.openstreetmap.org/node/54550686), respectively,
  with [Keenbrook Road](https://www.openstreetmap.org/way/7457882).
  Distribute the TCW1 database with this attribution, the ODbL and access
  to the numeric file. All runtime imagery is drawn in Blood.
* [2026 Census TIGER/Line](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html)
  provides the visible road through TRS1. The generator checks that each
  ford has a unique local-road crossing within 1.5 m, then registers the
  highlights to those intersections. All other roads pass over the water.
  At Devore, bridge tags agree with FHWA and BTS
  [National Bridge Inventory](https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0)
  structures 54 0781L, 54 0781R and 54 1311G, June 20, 2025. The three
  carry I-15 south, I-15 north and the I-215 connector over Cajon Creek
  and Cajon Boulevard.
* The 6,505 m main reach and 318 m secondary channel follow mapped bends.
  [USGS 3DEP relief](TRIPRELIEF.md) in the 8 m ground grid constrains the
  illustrative banks. Each side samples the first rise over 0.6 m at 4, 8
  and 12 m from the bed. A smoothed limit of 13 m per side is reduced to
  40% on the smaller branch. No local depth or inundation area was measured.
* The renderer interpolates discharge Q linearly. Opacity fades in from
  90 to 155 ft³/s to isolate the sustained pulse. This artistic cutoff
  carries no flood-stage meaning. Width grows with the square root of Q.
  The assumed advection speed is 0.55 + 0.0025 Q metres per second.
  Its integral supplies continuous motion through the quarter-hour samples
  and after a seek. Surface streaks move more slowly along the banks.
  Weather wetness affects ripples only. Rain alone cannot create the event.

## Reproduce and test

Run from the project root with Python 3.12, NumPy 2.3.5, Shapely 2.2.0,
pyproj 3.8.0 and Blood 0.0.22. Set `atlas` to a local directory with
the released `i15-route.bin`, `i15-streets.bin`, `i15-land.bin` and
`i15-height.bin`. Keep the downloads and numeric output outside Git.

```sh
scratch=$(mktemp -d)
curl -fsSL --data-urlencode 'data@tools/terrain/i15_wash.ql' \
  https://overpass-api.de/api/interpreter -o "$scratch/stream.json"
curl -fsSL 'https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&monitoring_location_id=USGS-11063510&parameter_code=00060&datetime=2024-02-04T00:00:00Z/2024-02-08T00:00:00Z&limit=500' -o "$scratch/gauge.json"
curl -fsSL 'https://mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py?wfo=SGX&sts=2024-02-05T08:15Z&ets=2024-02-05T08:45Z&fmt=csv' -o "$scratch/report.csv"
python3 tools/terrain/i15_wash.py "$scratch/stream.json" "$scratch/gauge.json" \
  "$scratch/report.csv" "$atlas" "$scratch/i15-wash.bin"
bash tools/check_i15_wash.sh "$atlas/i15-route.bin" "$scratch/i15-wash.bin" \
  "$atlas/i15-streets.bin"
blood test --engine native --release --guard -k 'Cajon Wash'
```

Two separate fetches reproduced the 2,322-byte TCW1 file. CRC32C
`d5473565` and SHA-256
`37a59528aa1c4f881cb5c4b8d09d7dc61f97f1f4b16f3e8007567d369cadab32`.
The [generator](../../tools/terrain/i15_wash.py) rejects changes to the
pinned geometry, the underlying road or terrain packs and the output digest.

The 48-byte little-endian header contains the magic, EPSG code 32611,
UTM origin, start seconds, interval seconds, sample count, report seconds,
two point counts and offsets to the geometry and discharge. Two 8-byte ford
records hold east and north offsets in decimetres and signed channel tangent
components scaled by 10,000. At byte 64, each of the 175 main and 11 secondary
channel records stores unsigned east, north and running distance in
decimetres (three u16), then right and left bank limits (two u8). At
byte 1,552 the u16 series uses hundredths of a cubic foot per second.

The [isolated probe](../../tools/i15_wash_probe.blood.in) uses both real
road layers over a neutral field. It checks all five scales, the two
ford time limits, playback after seeking, corruption handling, an unchanged
driving lane, a one-week control and motion in printable 5 × 7 cells.
