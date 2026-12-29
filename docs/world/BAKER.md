# Baker's roadside thermometer

At **142,020 m** on the [southbound drive](I15ROUTE.md), look to the
left of the car, next to a small white roof on Baker Boulevard. A red
column rises from the round base. The field above it stays dim and the
glow spreads farther after dark. The scale represents Fahrenheit.
At 5× the face spans about two printable cells. The changing height
carries the reading, with no floating label or legible fine print.

## Compare the seasons

The following departures all reach the same camera. Each produces a
new `drive.ppm`. The readings are **modeled**. These examples require
only the drive surveys.

| Pass in local Pacific time | Reading | Replay |
| --- | ---: | --- |
| December 27, 2026, 05:05:56 PST | 33°F | `./projector --drive-at 1798371720000 142020000 5000` |
| December 27, 2026, 09:57:07 PST | 42°F | `./projector --drive-at 1798389000000 142020000 5000` |
| July 15, 2026, 15:23:56 PDT | 113°F | `./projector --drive-at 1784149200000 142020000 5000` |
| July 15, 2026, 22:23:56 PDT | 91°F | `./projector --drive-at 1784174400000 142020000 5000` |

For the moving approach, try the 08:30 PST departure from Las Vegas
and run through `./projector --drive-view 1798389000000 5227803 5000`.
The column stays in view for about 20 seconds at 5×. At 7× it grazes
the left edge. At 14× it is outside the car camera. The nearest point
on the I15B line lies 228 m from the tower.

## What anchors the scene

[The operator](https://worldstallestthermometer.com/the-story) describes
the 134-foot, three-sided instrument, its maximum display of 134°F and
the neighbouring gift shop. [San Bernardino County's September 2026
history](https://main.sbcounty.gov/2026/09/17/san-bernardino-county-history-baker/)
also records its height. [PBS SoCal](https://www.pbssocal.org/history-society/return-of-the-desert-wayfinder-worlds-tallest-thermometer-in-baker-ca)
describes the 2014 LED restoration and perimeter lights at dusk.
[Roadside America](https://www.roadsideamerica.com/story/2893)
documents the picnic area.

* [Way 1374836733](https://www.openstreetmap.org/way/1374836733)
  supplies the triangle at 584336.89 E, 3902989.84 N in WGS84 / UTM
  11N. Ways 175488262 and 175488263 locate the road and adjoining
  shop. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
  The local Overpass comparison is dated December 29, 2026, 10:30:58 UTC.
* [USGS 3DEP](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_FEMALevee_2_D23/ept.json)
  measurements from May 31, 2023 UTC reach 325.38 m near the tip.
  The six ground samples within 5 m have a median of 284.64 m.
  The observed difference of 40.74 m supports the published 40.8432 m.
  The four local nodes appear in the [TRB1 source inventory](../../tools/terrain/trip_buildings.txt)
  as `baker-9-{302,303}-{415,416}-254.laz`. The
  [building survey](TRIPBUILDINGS.md) already contains the shop.
* [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  tile `m_3511648_sw_11_060_20240512` gives four nearby vegetation
  clusters, using red and near-infrared samples with NDVI above 0.31.
  Their heights approximate the 95th percentile of unclassified 3DEP
  returns within 4 m of each centre. Crown shape, concrete, table
  positions, lamp spread, light bands and the linear scale are
  illustrative. No sign artwork is included.

## Temperature input and fallback

[NOAA's monthly 1991–2020 normals for Baker, USC00040436](https://www.ncei.noaa.gov/access/services/data/v1?dataset=normals-monthly-1991-2020&stations=USC00040436&dataTypes=MLY-TMAX-NORMAL%2CMLY-TMIN-NORMAL%2CMLY-TAVG-NORMAL&includeStationName=true&includeStationLocation=true&format=csv&units=standard)
come from a station 1.40 km away. The [fallback](../../src/tripbakerclock.blood)
interpolates the normal daily highs and lows between month centres.
An illustrative warm or cool spell shifts both by up to 4°F. The
minimum occurs at local sunrise, the maximum three hours after solar
noon. A smooth cooling curve meets the following sunrise. Absolute
instants prevent a jump during Pacific daylight-saving changes.

`trip_baker` uses this seasonal estimate. The optional
`trip_baker_reading` accepts a caller-selected local temperature in
degrees Fahrenheit. The caller determines provenance, freshness and
geographic suitability. Missing or nonfinite readings and
values outside −60 to 160°F fall back to the model. The indicator rounds the
reading and limits its span to 0–134°F. Neither path performs I/O.

Run `blood test --release --guard -k 'Baker thermometer'` for the
calendar, input selection, shadows, camera motion, clipping and ASCII
checks. Across 162 drive samples the scene left the freeway untouched.
An arm64 release probe took 0.026–0.050 ms for the modeled layer at
5× and about 11 ns off screen. The elapsed and distance replays gave
identical ASCII frames for all four times above.

## Follow the boulevard

| December morning | July night |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1798389000000,142004660,14000,baker"><img src="../gallery/drive-boulevard-day.webp" alt="The morning tower shadow crosses the gift shop court toward Baker Boulevard"></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1784174400000,142004660,14000,baker"><img src="../gallery/drive-boulevard-night.webp" alt="The red tower column lights the round base beside the dark boulevard"></a> |

In Drive, choose **Baker Boulevard · tower camera** for a 14× look at the
tower and courtyard. Resume or move the slider to follow the road. The
camera rejoins the freeway at the far end. Choose **Baker thermometer ·
freeway** or another stop to return to the car. Outside the two ramps,
the ordinary view stays unchanged. The desktop wallpaper never navigates
here by itself.

The camera runs along the surveyed road at the same fraction of the
branch as the car has covered on I-15. The dashboard still shows the
car's speed, mileage and clock. At freeway metre 142,004.66 the camera
is 3,119.16 m along the branch, about 25 m from the thermometer.
Weather and the Earth link follow the view. The red column shows a
seasonal model. Both images use the same camera.

```sh
./projector --drive-at 1798389000000 142004660 14000 --baker
./projector --drive-at 1784174400000 142004660 14000 --baker
```

Append `--baker` after any `--weather` option on distance, elapsed or
section captures. Browser bookmarks append `,baker` after any `,wx`.
To reproduce the camera geometry, use the original San Bernardino County
[TIGER/Line roads](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/tl_2026_06071_roads.zip)
and [I15B](I15ROUTE.md). Set `BAKER_ZIP` and `BAKER_I15B` to their external
paths. The audit uses Python 3.12, pyshp 3.2.0 and pyproj 3.8.0.

```sh
export BAKER_ZIP BAKER_I15B
python3 tools/terrain/baker_branch.py "$BAKER_ZIP" "$BAKER_I15B"
python3 tools/terrain/baker_branch.py "$BAKER_ZIP" "$BAKER_I15B" --blood | cmp - src/tripbakerpath.blood
python3 tools/terrain/test_baker_branch.py -v
```

The audit checks four exact source joins, the duplicate business route
name, both freeway tangents and separation along every segment. Vertices
are 3.17 to 294.88 m apart. Centimetres are the encoding precision.
The public drive layers supply the streets, roofs and ground.

## Southbound through Baker

The [TIGER/Line camera path](../../tools/terrain/baker_branch.py) connects
109 points over **5,388.50 m**. Its endpoints match the freeway survey
at 138,884.13 and 144,275.00 m. Those joins establish geometry alone.

[Caltrans, page 1](https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/exit/f0017849-15-a11y.pdf#page=1)
and the [2022 county study, page 71](https://files.ceqanet.lci.ca.gov/283956-1/attachment/_8wXZB7iH9FsAv_sz6iAKNGC8KqAUZEXw6mmmfm_Fn0gW_omSkfMz_DajMXIo1IgUpo26Fsiwa46_6F00#page=71)
confirm the southbound sequence. The [Exit 248 ramp](https://www.openstreetmap.org/way/7403193)
leads west along Baker Boulevard past the thermometer and across
SR-127. The [western ramp](https://www.openstreetmap.org/way/470566451)
rejoins southbound I-15 near Exit 245. Exit 245 itself serves northbound
traffic. Exit 246 is the separate interchange for SR-127 and Kelbaker Road.

The December 29, 2026, 10:30:58 UTC [OpenStreetMap](https://www.openstreetmap.org/copyright)
snapshot places the split about 100 m earlier and the merge about 38 m
later along the freeway. Its **5,522.69 m** chain in UTM 11N follows
29 connected ways without violating a mapped turn restriction.

Before moving a car, verify the split, merge and through lanes. Model
the [Caltrans Avenue signal](https://www.openstreetmap.org/node/54639837)
before the thermometer and the [through stop at SR-127](https://www.openstreetmap.org/node/7668085539)
after it.
The county study assigns the yield to the westbound right turn only.
Signal timing and ramp speeds remain unverified.
