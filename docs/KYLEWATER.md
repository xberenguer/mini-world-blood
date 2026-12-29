# Water pickup in Old Town

At 4650 Kyle Canyon Road, look for a warm brown roof on the uphill side
of the road. On September 7 a red pickup approaches from the right,
turns in beside a blue water truck and stops to fill a drum. September 9
starts partway through a visit. The pickup leaves 30 seconds later.

The [National Hurricane Center report](https://www.nhc.noaa.gov/data/tcr/EP092023_Hilary.pdf#page=10)
describes the August 2023 flash flood at Mount Charleston. On
[September 3](https://thenevadaindependent.com/article/after-the-flood-dont-stop-thinking-of-old-town-and-its-resilient-people),
The Nevada Independent described pumping water from a truck at the
firehouse into a 55-gallon drum in a pickup bed. A
[September 6 report](https://www.reviewjournal.com/local/local-las-vegas/racing-against-winter-mount-charleston-faces-major-repairs-after-flood-photos-2900338/)
placed a potable water tank beside the station. In
[early October](https://www.reviewjournal.com/local/mount-charleston-stays-closed-as-repair-work-continues-some-residents-still-without-water-2915227/)
a neighborhood supply tank was still available.

| September 7 · Pulling in | September 9 · Heading down the mountain |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1694111672000,-31829,9715,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-kyle.webp"><img src="gallery/weather-vegas-kyle.gif" alt="A red pickup turns toward a blue water truck beside the firehouse" width="250"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1694301749000,-31829,9715,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-kyle-leave.webp"><img src="gallery/weather-vegas-kyle-leave.gif" alt="The pickup turns downhill and leaves the bay" width="250"></picture></a> |

## Replay

<a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1693697275000,-31829,9715,wx"><img src="gallery/weather-vegas-kyle-before.webp" alt="The firehouse without the modeled distribution stop" width="250"></a>

September 2 shows the same camera before the modeled distribution week.
The actual date the water service started is unknown.

Use the [regional survey](VALLEYWORK.md) and the weather archive. The
recovery scene follows the calendar and also works offline with
`--mountain-proof`. The September skies describe conditions during
recovery. The flood itself happened in August.

| Pacific time in 2023 | UTC milliseconds | What to look for |
| --- | ---: | --- |
| Sep 2 at 4:27:55 PM | 1693697275000 | Ordinary firehouse before the modeled week |
| Sep 7 at 11:34:32 AM | 1694111672000 | Pickup entering the turnout |
| Sep 8 at 5:50 PM | 1694220600000 | Supply truck between visits |
| Sep 9 at 4:22 PM | 1694301720000 | Pickup alongside the tank |

```sh
./projector --weather-proof 1694111672000 -31829 9715
./projector --mountain-sequence 1694111672000 -31829 9715 21 900 1195 776 175 119
./projector --mountain-sequence 1694301749000 -31829 9715 20 1250 1195 776 175 119
```

## Evidence and reconstruction

The [simulation](../src/valleykyle.blood) samples September 3–9 from
8 AM to 6 PM PDT. These are illustrative daylight hours within a supported
period of water distribution. The reports give no timetable or individual
arrival times. Each quarter hour has a modeled 40% chance of a visit with a
145-second stop. The vehicles, colors, bay positions, route and hose are
illustrative. The markers are enlarged to survive the 5 × 7 ASCII fit.

[Clark County's fire station layer](https://maps.clarkcountynv.gov/arcgis/rest/services/GISMO/facilities/MapServer/1)
locates the public building at 36.25994047, −115.64504239. The
[mapped station](https://www.openstreetmap.org/node/366087849) is about
two metres away. The eight adjacent [road strokes](https://www.openstreetmap.org/way/571835248)
must match the December 26, 2026 VRD1 survey, ©
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. A numerical sample from
[USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
tile `m_3611543_se_11_060_20240928` (126298) indicates a warm roof
roughly 12 × 11 m and a pale forecourt about 30 m across. The model
uses that later footprint throughout, with an estimated five-metre
height, simplified roof, doors and sun-dependent shading.

The [tests](../src/valleykyletests.blood) cover the local day boundaries,
path, stop, lighting, missing maps, rewind and all four crop edges.
At the September 7 camera with time and sky held fixed, adding the
truck changed ten cells and the arriving pickup changed eight more.
All 35 pixel alignments retained at least five changed cells per vehicle.
