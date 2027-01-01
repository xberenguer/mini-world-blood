# Del Sol High School

<a href="gallery/readme-russell.webp"><img src="gallery/readme-russell.webp" alt="Del Sol High School and the surrounding streets east of McLeod Drive"></a>

Find the running track around the football field below and to the right of center.

The campus is [OSM 27710183](https://www.openstreetmap.org/way/27710183)
on the east side of McLeod Drive between Oquendo and Patrick. Coordinates
below are metres east and north of **671000, 3995000 in UTM 11N**.
The site polygon limits coverage. Unassigned space keeps the old plate.

## Integration

Call `delsol.finish(grid, data, roads)` with the Pecos grid, the four-byte
plan and the public carriageway mask. It returns a changed sample count.
Reserve school ways **382961540, 382961541, 382961542** for this pass.
Run it before generic elevated fits on those ways. It only accepts open
or plain grade cells with kind below 16, zero rise and zero detail.
It leaves existing roof records, protected roads and the two red shelter
sites alone. No activity or lighting schedule is added.

Route 86–89 to `pecos_campus(kind,h,s,detail,u,v,z,old)` on the Pecos
plate. Use signed absolute half-sample positions and the common
`pecos_metres` conversion. The grade branch needs the old night RGB.
The projector owns the height byte and moving sunlight. A wall returns
its outward direction plus one in the high day byte.

| Kind | Rise | Skin |
| --- | --- | --- |
| 86 | 0 | 2 west infield, 3 east infield, 4 track, 5 inside bends, 6 stadium football, 7 red rim, 8 tennis, 9 basketball, 10 court surround |
| 86 | 0 | 11 green outfields and west island, 12 practice turf, 13 gravel and planted beds, 14 tan triangles. Former 0 and 1 are unused |
| 87 | 0 | 0 parking rows, 1 west parking, 2 bus loop, 3 concrete |
| 88 | 1–6 | 0 west seats, 1 east seats, 2 raised west back |
| 89 | 2–8 | 0 lower deck, 1 main roof, 2 high returns, 3 detached strip |

Call `pecos_campus_plants(mut map.solar.plants,plan,heights)` once after
`pecos_houses_install` and before `replace_roof_window` consumes the
receiver window. Use the headerless PCS1 plan. The older valley register
would otherwise shift the outfield by (−11,−27,+22) in daylight **after**
the native plate is drawn. Only clear a vegetation type byte on four
winning ground quarters with the new field or landscaping skins. Preserve
the sorted coordinates, partial pixels, other fields and night exposure.

## What is measured

* [September 12, 2025 overhead](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=670260,3994420,670800,3994810&bboxSR=32611&imageSR=32611&size=900,650&format=jpg&f=image)
  shows two deep green fans with red infields and narrow red rims.
  The west diamond 134658219 has a green island and red mound near
  (−494,−322). The east diamond 134658206 has a smaller solid infield.
  The new fence fits use the mapped pitch envelopes and rounded corners.
  Rim widths about 3–4 m and paint widths are approximate.
* A separate striped field runs from roughly (−392,−232) to (−324,−343).
  Its lines centre near (−360,−287), slightly west of the turf centre.
  Pale transverse marks repeat at about 4.57 m. Gravel separates it
  from both diamonds. The open sand east of the stadium stays outside
  the field fit. The old lawn 134658189 south of the courts now has
  low staggered planting and two tan triangles. The planting pattern
  is a surface approximation. No shrub height or light is inferred.
  These observations supersede the May 2024 patchy grass. The
  [Vantor record 634098](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/9/query?where=OBJECTID%3D634098&outFields=OBJECTID,SRC_DATE,SRC_RES,SRC_ACC,NICE_DESC&returnGeometry=false&f=json)
  gives 0.34 m resolution and 8.47 m source accuracy. Use local
  alignment with the unchanged courts and track for the field edges.
* The football turf and track are absent from the matched OSM ways.
  The survey shows an oval centred near (−366,−442), tilted about 1.3°
  west of north. Two bends of roughly 48 m outside radius flank a
  78 m straight section. The red track includes the northwest extension
  and a small return into the south end.
  The shared ink pass receives subdued yard lines and soccer markings.
  End-zone words and individual running lanes are below useful resolution.
* The two banks of seats rise away from the track. At N−437 the west
  bank rises from roughly 1 m at E−415 to 7 m at E−429. The east bank
  rises from about 1 m at E−311 to 5 m at E−303. A short higher section
  reaches about 11 m at the west rear. The profile limits individual
  laser spikes. No lamp height or floodlight state was inferred.
* OSM 134658202 surrounds eight green tennis courts
  1434959085–92. Six grey courts occupy 134658207. Parking follows the
  rows south of the buildings and the west lot and bus loop. Fine paint,
  wear and bay spacing are approximate. Survey vehicles are omitted.
* The original three school outlines stay separate around the open court.
  The east hall has an approximately 11 m centre and lower sides. The
  west classroom deck is near 9.8 m. The rounded hall reaches 14 m.
  Rear edges retain at least the old lift, preventing a second visible
  roof behind lower steps. The detached strip near (−473,−411) rises
  about 4.2 m. The later continuation west lacks verified relief.

Evidence checked January 1, 2027 against the
[Nevada extract of December 26, 2026](https://download.geofabrik.de/north-america/us/nevada/nevada-261226.osm.pbf)
© OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright),
[USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
raster 126216 from May 16, 2024 at 0.6 m, and
[USGS Clark B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json).
Heights use local grade. No photographic shade or texture is copied.

## Checks

At scale 128, use the original pan **(5407,−1145)** and the centred
stadium pan **(5761,−627)**. Check the sides at (5762,−626), widen
through 129 and 160, then return at noon, low sun and night. Inspect
the shared ASCII output for a continuous oval, opposed slopes, clean
street edges, distinct infields and retained night lamps.

| Absolute plan u,v | Feature | Kind / rise / skin |
| --- | --- | --- |
| 6905,183 and 7004,102 | west and east outfields | both 86 / 0 / 11 |
| 6963,141 and 6985,125 | practice midfield and east gravel | 86 / 0 / 12 and 13 |
| 6857,240 and 6842,248 | large tan triangle and planting bed | 86 / 0 / 14 and 13 |
| 6980,114 | east red rim | 86 / 0 / 7 |
| 7041,205 | midfield | 86 / 0 / 6 |
| 7015,220 | west straight | 86 / 0 / 4 |
| 6905,205 and 7006,115 | two clay infields | 86 / 0 / 2 and 3 |
| 6815,213 and 6832,225 | tennis and basketball | 86 / 0 / 8 and 9 |
| 7072,284 | south parking | 87 / 0 / 0 |
| 7008,230 and 7076,183 | high west back and east seating | 88 / 6 / 2 and 88 / 2 / 1 |
| 6964,231 | detached roof | 89 / 2 / 3 |
| 6981,257 and 6901,301 | east and west decks | 89 / 6 / 1 and 89 / 5 / 1 |

The isolated empty-plan check with filled, 3×3 median B22 input covered
all 8,109 registered school plan samples plus 64 detached roof samples.
The projected roofs and walls covered all 9,152 former school samples.
No protected housing or public road samples intersected the new geometry.
The revised crop contains 5,419 green outfield and island taps, 3,071
connected practice turf taps and 971 red rim taps. Both outfield probes
match the old TURF_BALL ramp. Verify that the old colour shift is absent
at native zoom and the greens survive the transition to the wider view.
Integrated counts can differ where an earlier pass already owns cells.
