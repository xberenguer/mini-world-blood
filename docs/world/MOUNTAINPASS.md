# Mountain Pass passenger inspection

The southbound drive fans out into six bays, pauses before the third
bay from the left, then passes under the canopy. Look for the paired
islands, amber end beacons and green light above the selected lane.
The car is visible at the pause. The full roof then covers it briefly
before the booths recede behind it.

## Replay

With the [drive survey](I15ROUTE.md) loaded, these examples put the
camera halfway through the modeled six-second wait. The first shows
June 16, 2026 at 13:44:14 PDT. The second shows September 25 at
21:24:14 PDT. To see more of the approach, use 7000 for the zoom.

```sh
./projector --drive-view 1781640000000 2654304 14000
./projector --drive-view 1790394000000 2654304 14000
```

For the same route by distance, keep a fixed departure time and
zoom. Each command writes a fresh `drive.ppm`.

```sh
./projector --drive-at 1781640000000 73284000 14000
./projector --drive-at 1781640000000 73330000 14000
./projector --drive-at 1781640000000 73344000 14000
./projector --drive-at 1781640000000 73361000 14000
```

## Survey and model

* [CDFA opened the Mountain Pass station on August 24, 2018](https://plantingseedsblog.cdfa.ca.gov/index.php/2018/08/24/cdfa-opens-new-border-inspection-station-near-nevada-border/).
  The [2018–19 project description, page 85](https://lao.ca.gov/reports/2018/3883/supplemental-language-2018.pdf#page=85)
  specifies a 5,600 sq ft inspection structure, six passenger lanes,
  six booths and a separate truck facility. This scene covers the
  passenger side. The [adjacent traffic](TRIPCAR.md) stays clear
  of the inspection lane.
* The [route's chosen lane](I15ROUTE.md#mt-pass-inspection-lanes)
  passes through 642245.29 E, 3931424.09 N in UTM 11N at 73,344 m.
  The local forward direction is (−0.32959, −0.94412). Across the road
  increases toward the driver's right. The roof outline is
  [way 971201262](https://www.openstreetmap.org/way/971201262), the
  office is [way 971201274](https://www.openstreetmap.org/way/971201274)
  and the six covered ways are 971201267, 971201266, 971201265,
  971201263, 971201264 and 971201273. The mapped outer roof spans
  approximately 41.1 × 13.4 m. Its outline includes the edges and
  need not equal the budgeted floor area. The existing building
  survey draws the adjoining office.
* The [USGS 3DEP point cloud, tile 11SPV420310](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/CA_FEMAR9Southeast_D24/CA_FEMAR9Southeast_3_D24/LAZ/USGS_LPC_CA_FEMAR9Southeast_D24_11SPV420310.laz)
  has June 28, 2024 returns here. The tile uses NAD83(2011) UTM 11N
  and NAVD88 heights. Fitting the central two roof planes gave
  851.86 m at the ridge, falling about 0.038 m per metre toward the
  eaves. The local road plane at the reference point was 844.91 m.
  The model uses a ridge 6.95 m above grade and a 0.25 m drop.
  The survey supports a largely uninterrupted pale roof. Relative
  brightness also agrees with four-band [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  measurements, California tile `m_3511529_se_11_060_20240430`.
* The two surveys differ by a few metres. Comparing the roof centre
  and island row with the registered road puts lidar samples about
  3.9 m forward and 3.5 m to the left. The scene keeps the I15B route
  fixed. It uses local heights and the measured spacing of roughly
  6.1 m between islands. In the lane frame, island centres run from
  −15.23 to +21.43 m, with supports near −7 and +7 m along the lane.
  The [lane profile](I15PROFILE.md) treats the single chosen path
  separately. Its neighbouring approaches are drawn locally over that
  mainline strip. The farther tapers, paint, booth interiors, materials
  and light fittings are modeled.
* [CDFA lists variable seasonal hours](https://www.cdfa.ca.gov/plant/PE/ExteriorExclusion/links/mtpass.html).
  Open-lane combinations, the six-second wait at 73,330 m and alternating
  600 ms caution beacons are illustrative. The two centre indications
  stay green, with additional lanes lit during daytime and on weekends.
  The renderer makes no live claim about delays or which lanes are open.

### Recheck the measurements

Road and footprint data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [Overpass](https://overpass-api.de/) survey requested December 29,
2026 at 09:35:05 UTC. The response reported a base of 09:52:20 UTC.

```
[out:json][timeout:30][date:"2026-12-29T09:35:05Z"];
(
  way(35.514,-115.434,35.519,-115.427);
  node(35.514,-115.434,35.519,-115.427)[amenity];
  node(35.514,-115.434,35.519,-115.427)[barrier];
);
out body geom;
```

The 3DEP tile SHA-256 is
`a2cf126e4f3eed58252f9850c7e3acd49e702c415f34b85d71155bc333322f8c`.
For the road plane, use class 2 returns within 52 m along the road and
−19 to +21.5 m across. Refit after rejecting residuals larger than
3, 1, 0.45 and 0.25 m in sequence. For the ridge, use a plane on each
side of the measured roof centre with a common intercept. Ignore the
outer parapet. Keep the point cloud, rasters and captures outside Git.

Run `blood test --release --guard -k "Mountain Pass"` for registration,
solar shade, signals, car visibility, pan, repeat and rewind. Integration
draws `trip_station_ground` before the driver and `trip_station_roof` after
the driver, both before the shared 5 × 7 ASCII projection.
