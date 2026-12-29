# Before the December 30 meeting at Silverado Ranch

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798682130000,6900,4400"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/silverado-forecourt.webp?v=28q"><img src="https://xberenguer.github.io/mini-world-blood/gallery/silverado-forecourt.gif?v=28q" alt="Two modelled arrivals walk up the eastern path to the community center in the evening" width="620"></picture></a>

On Wednesday, December 30, 2026 the Enterprise Town Advisory Board is
scheduled for 6 PM PST at Silverado Ranch Community Center, 9855 Gilespie
Street. The [county index](https://www.clarkcountynv.gov/government/departments/administrative_services/town___liaison_services/enterprise-tab)
and [agenda heading on page 1](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A9afa6a0a-ca6f-4f16-aeda-33f8b7d2e72b/original/as/Enterprise-Agenda-123026.pdf#page=1)
agree in the December 28 review. Recheck for amendments before release.
The [holiday schedule](https://www.clarkcountynv.gov/government/departments/parks___recreation/facilities/silverado-ranch-community-center)
ends ordinary public hours at 6 PM that day.

## East forecourt

Use camera `6900 4400`. Compare the
[clear walk at 5:54:59 PM](https://xberenguer.github.io/mini-world-blood/#view=1798682099000,6900,4400) with
[two arrivals at 5:55:30](https://xberenguer.github.io/mini-world-blood/#view=1798682130000,6900,4400). Look near (1184,742)
for the turquoise coat on the parking sidewalk. The orange coat comes
around the planting. The walk [clears between arrivals](https://xberenguer.github.io/mini-world-blood/#view=1798682160000,6900,4400).
A [gold coat approaches at 5:59](https://xberenguer.github.io/mini-world-blood/#view=1798682340000,6900,4400).
The path is [clear at 6 PM](https://xberenguer.github.io/mini-world-blood/#view=1798682400000,6900,4400).

The [walkers](../src/silveradomeeting.blood) follow two paths traced on
the [USDA aerial](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
from May 2024, raster 126221. Both stop short of the apparent roof edge.
The scene requires a match at ten patches of the valley survey around
the center. It shares the [Play Art](HARMONIES.md) map origin and has
its own date and registration.

The three arrivals, clothing and walking times are illustrative.
Heavy rain or a storm suppresses the walkers. The agenda establishes
no specific entrance, turnout or end time. There is no departure cue,
extra lighting or repeat meeting.

## Dry replay after center integration

All times are Pacific standard time on December 30, 2026, in the evening.

| Time | Milliseconds and pan | Expected meeting detail |
|---|---|---|
| 5:54:59 | `1798682099000 6900 4400` | Clear |
| 5:55:30 | `1798682130000 6900 4400` | Turquoise near (1184,742), orange near (1196,760) |
| 5:55:45 | `1798682145000 6900 4400` | Orange alone near (1187,753) |
| 5:56:00 | `1798682160000 6900 4400` | Clear between arrivals |
| 5:59:00 | `1798682340000 6900 4400` | Gold near (1192,738) |
| 6:00:00 | `1798682400000 6900 4400` | Clear at the listed start |

The modeled walks start at 5:55:00, 5:55:22 and 5:58:40 and take 44,
31 and 44 seconds. They fade over 1.8 seconds at either end. Both paths
finish in the open at (−17, 141.5) metres east and north of `harmony_origin()`.
Allow for roof lean and metre-scale tracing error. The endpoint does
not designate a door.

## Integration checks

In the registered center block, draw the [walkers](../src/silveradomeeting.blood)
just after the center with `silverado_meeting_draw(mut pix,mut keys,mut tiles,pan,clock)`.
Include the forecourt in that block's visibility check. Its conservative
world bounds are [8079,8108) by [5125,5167). If the center can take the
held-camera early return, add `&& !silverado_meeting_active(pan,clock.now)`
to that return condition. Keep this separate from the field schedule.

Use the test filter `Silverado meeting` for timing, paths, clipping, damage,
printable ASCII and rewind. Check the integrated valley with `--ascii-check`.
Compare a cold frame with the held sequence at 5:55:30, pan by one sample
in each direction and seek back from 6 PM. The first two walks fit inside
`--mountain-sequence 1798682099000 6900 4400 111 500 1170 720 45 56`.
At most two walkers use 22 calls to `park_dot` per frame in total. Check
frame time and roof clearance in the integrated scene.
