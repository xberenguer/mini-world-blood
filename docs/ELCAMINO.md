# St John the Baptist, El Camino Road

Watch the parking rows fill as the morning shadow moves across the courtyard.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798394400000,-1052,3036"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/el-camino.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/el-camino.gif?v=vegas1" alt="Cars gather around St John the Baptist as sunlight reaches the church dome." width="660"></picture></a>

[Visit the church on Sunday](https://xberenguer.github.io/mini-world-blood/#view=1798394400000,-1052,3036) · The clip covers two hours. The replay starts at 10 a.m.

[St John the Baptist Greek Orthodox Church](https://www.vegasgreekorthodox.com/contact/) is at 5300 South El Camino Road. The [parish history](https://www.vegasgreekorthodox.com/our-history) describes the church and shows the front elevation. See the [parish calendar](GREEKCALENDAR.md) for services and festivals and [Hacienda and Russell](HACIENDATRAFFIC.md) for the surrounding traffic.

Watch [a reader cross the courtyard](BOOKSTORE.md) after Sunday liturgy or during weekday bookstore hours.

## Registering the site

The [site plan](../src/johnplan.blood) traces [the parish](https://www.openstreetmap.org/way/27525093), [nave](https://www.openstreetmap.org/way/1263981711), [hall and west wing](https://www.openstreetmap.org/way/1236461294) and [small service building](https://www.openstreetmap.org/way/1263981712). Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The three gates open toward Hacienda and El Camino. Projected vertices are in decimetres around 36.091667 N, 115.228384 W. The valley loader verifies four local patches on the day layer before enabling the model. A different footprint leaves the base survey intact.

The [USGS Clark County lidar survey](https://portal.opentopography.org/usgsDataset?dsid=NV_ClarkCo_2_B22) supplies the height profile. We fitted a local plane to ground returns, subtracted that plane, checked cross sections and reduced the roofs and tree crowns to the display scale. The [USDA NAIP survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) from May 16, 2024, image 126220, helped locate parking aisles, the circular forecourt, garden, tree belts and open festival lawn.

| Feature | Approximate metres above grade |
| --- | ---: |
| Dome spring and summit | 16 to 20.8 |
| Cross tip | 22.5 |
| Bell tower | 15 |
| Nave and adjoining tile roofs | 8 to 14.7 |
| Hall | 9.5 |
| West wing | 5 to 7 |

The [column pass](../src/johnbuild.blood) hides surfaces behind nearer walls and trees. The [shared solar pass](../src/sitesun.blood) casts daylight shadows that follow the selected hour and cloud cover. The roof colours, windows, night lighting and positions of individual trees are approximations. The dome spans about eight display pixels. The cross, windows and other details contribute to the printable characters covering those pixels. No image, point cloud, visitor record or live camera is loaded at runtime.

## Arrivals at the church

The [parking rows](../src/johnparking.blood) use the local survey and a small set of fixed positions. At this scale one vehicle represents a pair of spaces. A car takes the same position, colour and facing when the clock returns to the same moment. Trees, buildings and the three gates mask occupied bays. Parked cars share local daylight shade. Low lamps light the entrances after dark, leaving the southeast grass unlit.

Arrival, parking and departure weights come from the parish calendar. A small daytime baseline represents staff and visitors. The September festival directs much of its traffic off site. These counts, colours and light levels are simulated. No vehicle, person or registration plate is tracked.

## Check the registered view

Choose **St John the Baptist** in the browser or **St John the Baptist · El Camino** in the Mac menu to center the parish. The valley survey is enough for that stop. **Spanish Trail** requires the west survey. On Mac it appears under **West valley**. Both views stay put until you move them.

With a prepared valley, run the following offline. Each proof replaces the previous output. Times are Pacific, expressed as Unix milliseconds on the command line.

```sh
blood test --release --guard -k "El Camino" -k "Greek parish" -k "Hacienda traffic"
./projector --view-proof 1798394400000 -1052 3036
./projector --view-proof 1798164000000 -1052 3036
./projector --view-proof 1798437600000 -1052 3036
./projector --ascii-check
```

The three views cover Sunday liturgy, a weekday evening service and a quiet night. A map refresh should first confirm the pavilion, three gates and chapel outlines, then recheck the sample signatures and street clearance at both camera parities.
