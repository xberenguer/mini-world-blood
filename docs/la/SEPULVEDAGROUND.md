# Both banks at Sepulveda Boulevard

| Feb 3 at 1:45 p.m. PST | Feb 5 at 1:45 p.m. PST |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1706996700000,-20481000,12257000,12000,wx"><img src="../gallery/weather-la-riverlow.webp" alt="River channel under Sepulveda Boulevard before the storm" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707169500000,-20481000,12257000,12000,wx"><img src="../gallery/weather-la-riverhigh.webp" alt="Brown runoff in the same channel during the rise" width="100%"></a> |

In the [river replay](SEPULVEDA.md), the small footbridge sits just west
of the boulevard. Its north approach meets a path, service streets run
between the larger buildings and four parking aisles lie south of the
channel. A local survey adds surfaces, curb edges and short access routes
where the [regional ground](BASIN.md) previously had 32 m cells.
The patch covers 448 × 448 m centred at UTM 11N 364807 E, 3781071 N.
The close camera sees 39 new crown clusters, 14 measured lighting sites
and 59 modeled parked vehicles.

## Compare the replay

With the optional layer enabled, use the public LA map, the
[weather archive](WEATHERPLAYBACK.md), `sepulveda.bin` and
`la-sepulveda-ground.bin`. Each command replaces `la.ppm`.

```sh
./projector --la-weather 1706996700000 -20481000 12257000 12000
./projector --la-weather 1707169500000 -20481000 12257000 12000
./projector --la-weather 1707116100000 -20481000 12257000 12000
```

| Pacific time in 2024 | What to inspect | New ground draw | Changed printable cells |
| --- | --- | ---: | ---: |
| Feb 3, 13:45 | Dry pavement and tree shadows | 8.06 ms | 75,037 |
| Feb 5, 13:45 | Darkened surfaces and higher water | 8.00 ms | 74,940 |
| Feb 4, 22:55 | Wet pavement around the LED poles | 8.28 ms | 75,032 |

These figures come from a local native release build of the weather
viewer at f65373e with the two ground calls added. Draw times average
four calls after the scene was loaded. At 2.35× the dry draw averaged
1.58 ms. Cache hits reuse the layer. The cell counts compare the full
ASCII scene at identical times with the patch enabled and absent.
They include changes to the ground visible between buildings.

## Placement and limits

* The [City of Los Angeles sidewalk inventory](https://services5.arcgis.com/7nsPwEMP38bSkCjy/arcgis/rest/services/Sidewalks_Mapped_Areas/FeatureServer)
  supplies alley sidewalks, curbs, driveway aprons, parkways and walks.
  Its 2017 inventory used 2014 LARIAC imagery. A parkway polygon identifies
  a strip beside the pavement. Its tint is illustrative.
* © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The
  [February 5, 2024 21:45 UTC query](../../tools/terrain/la_sepulveda_ground.ql)
  supplies paths, service ways and the river axis. The generator clips
  access surfaces against buildings and a river buffer, joins 115
  contributing segments and triangulates the combined areas to avoid dark
  overlaps. Assumed half-widths range from 0.83 m for a footway to 2.85 m
  for a service way. A visible way implies neither public access nor a
  drivable connection. Distribute SPG1 with this credit, the ODbL and
  access to the numeric data.
* County of Los Angeles, LARIAC and Dudek
  [2020 land cover](https://arcgis.gis.lacounty.gov/image/rest/services/LARIAC6/LANDCOVER_2020/ImageServer/info/iteminfo)
  supplies categorical votes from 16 quarter-metre samples per ground
  cell. [LARIAC7 canopy](https://image.gis.lacounty.gov/image/rest/services/LARIAC7/TREE_CANOPY_2024/ImageServer)
  and elevated laser returns support 153 crown clusters. The renderer
  reserves the first 41 m on both banks for the existing channel grove.
  [County terms](https://egis-lacounty.hub.arcgis.com/pages/terms-of-use)
  apply. Data are supplied without warranty or endorsement.
* [USGS 3DEP Los Angeles B23](https://www.fisheries.noaa.gov/inport/item/80274/full-list)
  provides 1,689,569 local returns on October 15, 2023 UTC. Median
  classified-ground return intensity guides paving brightness. Laser
  intensity is affected by the scan angle and material. It cannot identify
  exact colors or painted lines. The estimated crown height uses elevated
  returns above five nearby ground returns.
* At [ways 724303362](https://www.openstreetmap.org/way/724303362),
  [1185532043](https://www.openstreetmap.org/way/1185532043),
  [1185532044](https://www.openstreetmap.org/way/1185532044) and
  [1185532045](https://www.openstreetmap.org/way/1185532045), each parked
  shape needs a separate cluster with at least 23 elevated returns and
  a compatible length, width and height. These are generic stationary
  silhouettes inferred from one survey. Their types, colors, facing
  directions and presence during the storm are unknown. No parking paint
  or occupant information is inferred.
* The [City Bureau of Street Lighting](https://maps.lacity.org/lahub/rest/services/Bureau_of_Street_Lighting/MapServer/0)
  supplies the locations and nominal wattages of 26 LED sites marked
  AsBuilt. Soffit lights are excluded. Pole heights, white balance, pool
  size and operation are modeled. The City and County services were
  queried December 29, 2026 UTC. They may reflect later conditions.
* The active [building](BASINBUILDINGS.md), [repair](NORTHBUILDINGS.md)
  and [regional road](../../tools/terrain/LA_REGIONAL_ROADS.md) files
  screen placement. This checks 119 nearby footprints. A parked outline
  touching a building, crossing a road buffer or reaching the river
  fails preparation. No changes are made to traffic or the river record.

## Integration and reproduction

Call [`la_sepulveda_ground`](../../src/lasepulvedaground.blood) with
`mut frame.base,v,light,frame.air.surface,map.sepground` immediately
before both `la_sepulveda` calls in the backdrop. This places all new
work below the river, roads, buildings and final printable conversion.
The wetness input spans 0–256. Missing or unrecognized data, distant
cameras and zooms below 1.15 have no effect.

Use Python 3.12, NumPy 2.3.5, Pillow 13.0, pyproj 3.8.0, Shapely 2.2.0
with GEOS 3.14.1, SciPy 1.18.1, laspy 2.7.0, lazrs 0.9.0 and Blood
0.0.22. Set `atlas` to the directory with the public LA packs.
Keep all files produced by these commands outside Git. The
[manifest](../../tools/terrain/la_sepulveda_ground.txt) pins 77 LAZ
files (17.7 MB), class grids by decoded values and vector inputs by
canonical feature rows. The [generator](../../tools/terrain/la_sepulveda_ground.py)
checks all inputs and the final digest before writing a new output.

```sh
work=$(mktemp -d)
tool=tools/terrain/la_sepulveda_ground.py
curl -fsSL -A 'MiniWorldBlood/1.0 (+https://github.com/xberenguer/mini-world-blood)' \
  --data-urlencode 'data@tools/terrain/la_sepulveda_ground.ql' \
  https://overpass-api.de/api/interpreter -o "$work/ways.json"
python3 "$tool" --sources | while read -r name url
do
  curl -fsSL --retry 2 --max-time 60 "$url" -o "$work/$name" || exit 1
done
python3 "$tool" --build "$work" "$atlas" "$work/la-sepulveda-ground.bin"
python3 "$tool" --verify "$work/la-sepulveda-ground.bin"
bash tools/check_la_sepulveda_ground.sh "$atlas/la-regional-roads.bin" \
  "$work/la-sepulveda-ground.bin" "$atlas/sepulveda.bin"
blood test --engine native --release --guard -k 'LA Sepulveda'
```

The [standalone probe](../../tools/sep_ground_probe.blood.in) compares
black and white backgrounds to find opaque road and river samples.
Every such sample must remain unchanged over the new layer. The checks
cover 2.35×, 7×, 12× and 48× at all three replay times, damaged data, a
distant camera and the final printable 5 × 7 cells.

SPG1 is 124,248 bytes, CRC32C `52123456`, SHA-256
`b4143b19fa7360219ac4dd3abda450028731b550626fef75f249fe9d706fd899`.
After the 64-byte little-endian header come 448² north-first four-bit
material codes, 1,071 sidewalk and curb triangles, 504 access triangles,
26 lamp sites, 153 crown estimates and 59 parked shapes. All vector
positions are signed centimetres about the centre. There are no textures
or captured frames.
