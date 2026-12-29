# The Mojave River at Victorville

| February 4 · 9 a.m. | February 6 · 9 a.m. |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1707055645987,291364000,7000,wx"><img src="../gallery/weather-drive-victorville-quiet.webp" alt="Trees and pale riverbed at the two openings beside the interstate" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1707228445987,291364000,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-victorville.webp"><img src="../gallery/weather-drive-victorville.gif" alt="Muddy current passes under the freeway as cars cross the bridge" width="100%"></picture></a> |

[Still of the river below the deck](../gallery/weather-drive-victorville.webp) · Look just beyond the trees on either side of the bridge. The flow is based on a downstream gauge. Its width and sediment color here are estimates.

Follow the [I-15 drive at 09:00 PST on February 6, 2024](https://xberenguer.github.io/mini-world-blood/drive/#trip=1707228445987,10354013,14000,wx).
Water moves between the trees and under both carriageways. Compare
[the same crossing two mornings earlier](https://xberenguer.github.io/mini-world-blood/drive/#trip=1707055645987,10354013,14000,wx).
The strongest contrast is in the two openings beside the deck at 14×.
At 7× more of the channel is visible through the trees.

## Evidence

The USGS [Lower Narrows station 10261500](https://waterdata.usgs.gov/monitoring-location/USGS-10261500/)
is **about 4 km downstream** along the Mojave River. Its
[continuous discharge record](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&monitoring_location_id=USGS-10261500&parameter_code=00060&datetime=2024-02-04T00:00:00Z/2024-02-09T00:00:00Z&limit=750)
has 481 approved quarter-hour readings for the five days beginning at
00:00 UTC on February 4, including the final endpoint. The local crossing
has no equivalent measurement in this survey.

| Pacific time | Discharge at Lower Narrows, ft³/s |
| --- | ---: |
| February 4 at 09:00 | 20 |
| February 6 at 05:00, peak in this window | 8,460 |
| February 6 at 09:00 | 6,140 |
| February 7 at 09:15 | 966 |

Two USGS [channel measurements](https://api.waterdata.usgs.gov/ogcapi/v0/collections/channel-measurements/items?f=json&monitoring_location_id=USGS-10261500&datetime=2024-02-04T00:00:00Z/2024-02-10T00:00:00Z&limit=50)
near that gauge on February 7 record a sandy bed, a width of 110 ft and
mean velocities of 3.63 and 3.94 ft/s at 1,010 and 944 ft³/s respectively.
The [field records](https://api.waterdata.usgs.gov/ogcapi/v0/collections/field-measurements/items?f=json&monitoring_location_id=USGS-10261500&datetime=2024-02-04T00:00:00Z/2024-02-10T00:00:00Z&limit=20)
rate **both measurements poor**. They provide a rough visual scale only.

The gauge's [continuous readings during the crest and field visit](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&monitoring_location_id=USGS-10261500&datetime=2024-02-06T12:00:00Z/2024-02-07T21:00:00Z&limit=1500)
do not establish water color or suspended sediment. As a separate check,
sample the 20 m `scl` band of the [February 7 Sentinel-2A scene](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_11SMU_20240207_0_L2A)
at the 63 channel centers below. At 18:44 UTC the matching cells were
[classified](https://sentiwiki.copernicus.eu/web/s2-processing) as cloud
shadow or non-vegetated ground. None was class 6 (water). This check
cannot distinguish the narrow, tree-lined channel from its surroundings
or establish that it was dry. The scene supplies no colors to the viewer.
Classification check contains modified Copernicus Sentinel data 2024.

The USGS [upstream mainstem](https://api.water.usgs.gov/nldi/linked-data/nwissite/USGS-10261500/navigation/UM/flowlines?distance=10)
connects reaches 22655435, 22655403, 22655395 and 948090919 in downstream
order. The gauge location projects 15.3 m from this line, 3,994 m beyond
the first crossing. The [National Bridge Inventory](https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0)
identifies structure 54 0483 carrying I-15 over the Mojave River, 175.3 m
long with a 45.7 m deck. The road surveys include © [OpenStreetMap
contributors](https://www.openstreetmap.org/copyright) under
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

| Intersection on reach 22655435 | Distance from route start | UTM 11N east, north in m |
| --- | ---: | ---: |
| [Southbound I15B](I15ROUTE.md) | 291,388.05 m | 472942.58, 3823069.61 |
| [Northbound I15N](I15RETURN.md) | 135,175.12 m | 472948.69, 3823050.27 |

## How to read the water

The [shared renderer](../../src/tripvictor.blood) takes the car's UTC
time from 00:00 February 4 to 00:00 February 9, end excluded. It uses the
same historical clock as [Cajon Wash](CAJONWASH.md), independent of weather
file selection. No current conditions, closure, road treatment or travel
speed changes follow from this layer. At the February 6 daylight camera
the archive has no fresh local sky sample. A river pulse alone supplies
no evidence of rain directly overhead.

* Use the downstream hydrograph without guessing a travel-time correction.
  For each discharge Q in ft³/s, take 1.15 times the cube root of Q/1,000
  in m/s as an illustrative motion scale. Store rounded mm/s. Interpolate
  linearly and integrate each partial interval so current continues across
  sample boundaries and seeking backward gives the same frame.
* Fade in the storm effect between 0.425 and 0.620 m/s on this scale and
  taper over the final four hours. These are visual choices. The off state
  says nothing about whether the river was dry. There is no repeat.
* Sample 310 m each way from I15B at 10 m along the mainstem. The
  [8 m USGS 3DEP survey](TRIPRELIEF.md) descends from 823.04 to 821.64 m.
  At each section sample every 2 m on each side. Where terrain first
  rises more than 0.25 m above the center, stop 0.5 m inside that sample.
  Otherwise cap the half-width at 16.7 m. The resulting 28.2–33.4 m
  limits narrow with slower flow and vary along the banks.
* Taper the drawing over 70 m at both ends. The central current blends
  equal parts modeled sediment color and reflected skylight, with moving
  glints over the surface. This mix is illustrative. Width and color do not
  represent an observed inundation boundary or depth. The pass precedes
  vegetation, local streets, both carriageways and vehicles.

## Reproduce and check

USGS data accessed December 29, 2026. Use the [drive files](DRIVE.md)
and the [preparation script](../../tools/terrain/i15_victor.py) with
Python 3.12, NumPy, pyproj and Shapely 2 with GEOS 3.11 or later.
Keep the JSON inputs outside the checkout. The optional first retrieval
reads only the four USGS links above for the channel, field visit,
discharge and upstream mainstem. The second command works offline.
Use `--print-arrays` to emit the derived numbers instead of comparing them.

```sh
python3 -B tools/terrain/i15_victor.py "$CACHE" "$DRIVE" --fetch
python3 -B tools/terrain/i15_victor.py "$CACHE" "$DRIVE"
blood test --engine native --release --guard -k Victorville
./projector --drive-view 1707228445987 10354013 14000 --weather
./projector --drive-at 1707055645987 291364000 14000 --weather
```

The active capture reaches 291,363.995 m at 17:00 UTC. The
[worker test](../../tests/drive.cjs) compares native pixels at 7× and 14×
and switches the archive off at 14×. Both modes report 27,758 mm/s and no
road notice. At 09:00 on February 6 the radar measured zero rain
at the car while GOES showed 100% cloud and a 5,900 m cloud top.
The river can still run high after rain has passed upstream.

In a separate release check, sample each lane center every 0.25 m over
140 m through both crossings at 1.5×, 3.5×, 7× and 14×. Use the existing
[opposing lane match](OPPOSING.md) to the displayed TRS1 pavement, shifted
5.22–5.79 m from the northbound survey. In the 1280 × 832 working frame,
all six lane centers and every opaque road cell over the water stayed
unchanged. At smaller scales, partly covered edges can mix the bank
and road colors within a single ASCII character.
