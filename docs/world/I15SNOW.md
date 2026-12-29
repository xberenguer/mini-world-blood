# Snow on the approaches to Mountain Pass

| Feb 9 | Feb 12 |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1707500399968,88800000,3500,wx"><img src="../gallery/weather-drive-snow.webp" alt="Snow among shrubs beside the Mountain Pass bend" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1707759599968,88800000,3500,wx"><img src="../gallery/weather-drive-thaw.webp" alt="The same bend three days later with exposed ground" width="100%"></a> |

Use the [I-15 drive](DRIVE.md) at **88.4 km on February 9, 2024**. At 7×
look for pale ground between the shrubs, on either side of the carriageways.
At 1.5× the terrain shading continues across snow and bare ground. The car
reaches this point at 10:34:28 PST (18:34:28 UTC), within a second of the
Sentinel-2B acquisition. The first timestamp in each command is **departure**.

```sh
./projector --drive-at 1707500414516 88400000 7000
./projector --drive-at 1707500414516 88400000 1500
./projector --drive-at 1707500399968 88800000 3500
./projector --drive-at 1707759599968 88800000 3500
./projector --drive-at 1707499605533 111550000 1500
```

The middle pair shows the same bend at 88.8 km on February 9 and 12.
On the 12th only part of the slope towards the lower right retains support.
The last command looks beyond the road towards Halloran Summit on the 9th.
The nearest qualifying sites there are over 560 m away and disappear at
close zoom. The replay covers ground only. It makes no claim about lane
conditions, road clearance, active snowfall or driving restrictions.

## Evidence and limits

[The NWS Las Vegas storm report archived by Iowa State](https://mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py?wfo=VEF&sts=2024-02-08T09:00Z&ets=2024-02-08T10:00Z&fmt=csv)
places snow near Halloran Summit at 09:20 UTC on February 8. A separate
[hourly estimate](HALLORANGROUND.md) covers that morning only in the
Halloran replay. During the February 4–6 rain event
all 1,797,120 sampled 32 m sites across the drive had zero modeled depth
at each 06 UTC analysis. This layer stays off for that event.

All subsets were accessed December 29, 2026. The snow analyses are served
by the National Snow and Ice Data Center, Boulder, Colorado, USA.

* National Operational Hydrologic Remote Sensing Center (2004),
  [Snow Data Assimilation System (SNODAS) Data Products at NSIDC, G02158 v1](https://doi.org/10.7265/N5TB14TC).
  Masked February 4–6 and 9–14, 2024, member 1036, modeled depth in mm.
  The header gives 06 UTC. The code uses signed big-endian 16-bit cells,
  6,935 columns, WGS84, 1/120° spacing and a northwest origin. These
  roughly kilometre-scale estimates cannot resolve roadside drifts.
* U.S. National Ice Center (2008),
  [IMS Daily Northern Hemisphere Snow and Ice Analysis at 1 km, 4 km, and 24 km Resolutions, G02156 v1](https://doi.org/10.7265/N52R3PMC).
  February 9–14, 2024, daily 00 UTC ASCII analysis, 1 km, v1.3. Class 4
  denotes snow-covered land. Use the filename's analysis date. Its header
  also gives the preceding processing date. In the [IMS grid](https://noaadata.apps.nsidc.org/NOAA/G02156/metadata/Ims1km.gpd)
  the central meridian is −80° and true scale is at 60° N. The packed
  digit rows start at the southwest corner.
* **Contains modified Copernicus Sentinel data 2024.** [Sentinel-2 Level-2A scene classification](https://sentiwiki.copernicus.eu/web/s2-processing),
  tile 11SPV, processing baseline 05.10. Use only the categorical SCL band,
  class 11 (snow or ice), from the [February 9 S2B scene](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_11SPV_20240209_0_L2A)
  at 18:34:27.933 UTC and the [February 14 S2A scene](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_11SPV_20240214_0_L2A)
  at 18:34:25.330 UTC. No source imagery is rendered or included.
* The [I15B route](I15ROUTE.md) supplies the study corridor. ©
  [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  under ODbL 1.0. Elevations and materials come from the existing
  [TRH1 relief and TRL1 survey](TRIPRELIEF.md).

The study covers local ground in EPSG:32611 between easting 602,000 and
639,000 and northing 3,910,000 and 3,935,000. Keep February 9 class-11 sites
within 1,650 m of an I15B point sampled every 10 m, requiring at least four
positive sites including the centre in a 3 × 3 neighbourhood. Intersect
these 29,519 candidate centres with **both** daily snow tests, positive
SNODAS depth and IMS snow-covered land. On February 14 also require class
11 in the second scene. The intervening days reuse the February 9 spatial
constraint. Clouds, classification errors and disagreement among grids
can leave gaps. An unpainted site carries no assertion of bare ground.

| Date, February 2024 | Mountain Pass sites | Halloran sites | Mountain Pass elevation range, m |
| --- | ---: | ---: | ---: |
| 9 | 23,042 | 5,774 | 1,322–1,804 |
| 10 | 23,007 | 2,061 | 1,322–1,804 |
| 11 | 23,007 | 2,061 | 1,322–1,804 |
| 12 | 2,539 | 0 | 1,420–1,802 |
| 13 | 2,539 | 0 | 1,420–1,802 |
| 14 | 568 | 0 | 1,512–1,654 |

Each site represents a 20 m classification cell before ground filtering.
The nearest route samples span 81.15–91.78 and 110.54–114.75 km on the
9th. The Halloran sites span roughly 1,233–1,401 m elevation.

## Rendering

The one-time interval runs from **February 9 at 06 UTC until February 15
at 00 UTC exclusive**. A two-hour visual fade starts at the first analysis.
Depth interpolates between consecutive supported analyses. If the next one
loses support, the patch fades from 20 UTC to midnight, before that day's
negative analysis takes effect. This interpolation illustrates a transition.
Snowfall onset and melt rates between overpasses are unknown.

The helper computes a local mask from the daily histories. A two-way
distance sweep softens opacity inwards for up to six 20 m sites near
unconfirmed ground. The extra border keeps that operation stable while
panning. The 8 m terrain sample must itself be in a supported cell, on
valid ground, outside water and developed material classes. The display
models opacity using depth, fixed ground texture and relative height between
the February 9 elevation percentiles (5th and 95th) for each area. The
local terrain normal, sun direction, cloud attenuation and night palette
control the snow colour. These are illustrative shading choices.

Load optional `i15-snow.bin` alongside `i15-height.bin` and check
`trip_snow_valid` before admitting it. In `trip_land`, pass the optional
array as `snow` and call the helper once just before `let rough`.

```blood
if measured {let _=trip_snow(mut sheet,profile,d,snow,v,sun,day,ms,beam)}
```

Use the car's current UTC milliseconds and the same direct light factor
as the terrain. Missing snow data or relief leaves the normal renderer
unchanged. Vegetation, paved roads, traffic, structures and the final
printable ASCII pass follow the ground.

## Rebuild and audit

Run outside a release archive with Python 3.12, NumPy 2.3.5, SciPy 1.18.1,
Pillow 13.0.0, pyproj 3.8.0, Shapely 2.2.0 and curl. Use an external
scratch folder and an atlas containing the pinned route, land and height
files. The [input pins](../../tools/terrain/trip_snow_inputs.txt) include
only hashes and byte ranges. The explicit fetch uses about 68 MB of
compressed downloads. It reads just the two SNODAS members of interest
per date and streams the compressed IMS grids. Remove `--fetch` to
rebuild offline.

```sh
python3 tools/terrain/trip_snow.py "$scratch/i15-snow.bin" --build "$scratch/sources" "$atlas" --fetch
python3 tools/terrain/trip_snow.py "$scratch/i15-snow.bin"
blood test --engine native --release --guard -k 'Trip snow' -k 'TRH1'
```

TSN1 is 53,078 bytes, SHA-256
`726cbbf911f94d3caec762eaf5d017ca8ade71e01500bcd87073a100ad423bff`,
CRC32C `da05c5d7`. The 64-byte little-endian header gives magic, EPSG,
start and end UTC seconds, spacing, tile side, two window origins and
dimensions, tile and history counts. A south-to-north directory of 3,072
u16 entries holds one-based tile numbers, zero when absent. At byte 6,208
there are 89 six-byte histories (daily depth in mm, zero for unsupported).
At byte 6,742 there are 724 occupied tiles of 8 × 8 unsigned bytes.
Each site indexes a one-based history or zero. Rebuilding also decodes
every site back to its UTM centre and checks all six dates independently.

The isolated native release probe compared 65 views at 1.5×, 2×, 3.5×, 7×
and 14× across both areas, night, controls and the expiry. It checked
121,856 printable cells after drawing, advanced 740 ms and sought back to
the same keys. All 10,465 projected centreline samples remained identical
in the working frame with and without snow. At 88.4 km, full direct
light changed 63,209 and 101,862 cell keys at 1.5× and 7×. A 32-call
local timing sample for the helper averaged 2.69 and 0.29 ms at those
zooms. Cloud attenuation at 0.18 changed daytime snow contrast and left
night unchanged. These measurements isolate this layer before any
additional weather effects in the host.
