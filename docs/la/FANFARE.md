# Fanfare Fountains at Gateway Plaza

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1790737811200,-3810000,-33870000,12200"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-fanfare.webp"><img src="../gallery/la-fanfare.gif" alt="Evening fountain jets light up at the Fanfare promenade."></picture></a>

[Daytime show](https://xberenguer.github.io/mini-world-blood/la/#view=1790709011200,-3810000,-33870000,11200) · [Evening spray](https://xberenguer.github.io/mini-world-blood/la/#view=1790737811200,-3810000,-33870000,12200) · [Between shows](https://xberenguer.github.io/mini-world-blood/la/#view=1790738100000,-3810000,-33870000,11200) · [December evening](https://xberenguer.github.io/mini-world-blood/la/#view=1798254611200,-3810000,-33870000,11200)

At 8:10 p.m. Pacific on September 29, 2026, watch the water rise at the
foot of the Vincent Thomas Bridge in San Pedro. The taller columns pulse
in sequence. A second row of streams swings across the lower pool.
At 1×, look for a small changing line of warm light. The LA camera
at 11.2× separates the two rows and the walkway. The smaller reflecting
pool across Swinford Street stays quiet.

## When to visit

The [Port's reopening program](https://kentico.lawaterfront.org/getmedia/6ddfc14b-e410-43df-821d-bd7e7a786b9d/Fanfare-Fountain-Re-opening-Eng-Span-%28002%29)
began at 6 p.m. on August 7, 2025. The simulation starts using the
[LA Waterfront schedule](https://lawaterfront.org/Attractions) at that
time. Earlier visits show the plaza without active spray. Seasonal hours
follow the Pacific clock, including daylight saving.

| Months | Open | Shows every ten minutes |
| --- | --- | --- |
| May through November | 10 a.m. to 10 p.m. | Noon to 1 p.m. and 8 to 9 p.m. |
| December through April | 10 a.m. to 9 p.m. | Noon to 1 p.m. and 7 to 8 p.m. |

At other open times, shows start on the hour and half hour. The scene
models three minutes of water motion per start. The Port publishes the
start intervals. Actual durations, maintenance, wind shutdowns, live
equipment status and individual cues are unknown. The choreography is
original and silent. It includes no recordings.

## What the map measures

* The [Port's equipment upgrade](https://kentico.portoflosangeles.org/getmedia/41afc85d-13c8-4f8a-a74c-2cf27da7ce48/audit-committee-may-23%2C-2024-web#page=37)
  lists 40 shooters and 18 steerable units. The [waterfront visitor guide](https://lawaterfront.org/visit/free-to-public)
  sets the 100-foot peak. A [2012 description](https://www.sunnyanna.com/blog/Gatewayplaza)
  gives a 70-foot limit for the shorter jets. Gravity acts on each burst
  after release. The steering angle affects only newly emitted water.
* The [plaza design](https://lawaterfront.org/invest/completed-port-projects)
  divides the sail-shaped feature with a 12-foot path and a granite
  overflow. The [harbor survey](../../tools/terrain/harbor.osmql) includes
  ways 159324582 and 159324586, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/),
  December 30, 2026 at 02:14:05 UTC.
* [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  imagery from May 6, 2024 supports the pool edges, crossing and rows of trees.
  The check used the NE portion of 3311822 and SE portion of 3311814
  in UTM zone 11N, eastings 381378–381558 m and northings 3734814–3735096 m.
  A brightness profile across the west equipment row resolves 18 peaks
  over about 52 m. The adjacent line is visible but individual heads
  cannot be resolved. The model spaces the 40 shooters evenly along
  that line. The imagery predates the repairs, so current mounts and
  tree heights remain approximate. No aerial pixels ship with the scene.

## Check a replay

With the LA survey installed, compare the same fixed camera during and
between starts. The guarded tests also check the seasonal boundaries,
trajectory limits, dry walkway, occlusion, printable output and rewind.

```sh
blood test --release --guard -k "LA Fanfare"
./projector --la-view 1790737811200 -3810000 -33870000 12200
./projector --la-view 1790738100000 -3810000 -33870000 12200
```
