# A heat closure in Burbank

Look for the pale dirt road climbing left from Walnut Circle. The low
metal gate stays across the road. On March 16, three walkers slip past
its end in single file. On March 20, red notices mark the entrance
and the trail is empty. The paved approach to the Nature Center stays
clear, with two cars still beside the turnout.

| March 16 · BUR 91 °F | March 20 · BUR 97 °F |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1773698400000,-5710000,17775000,14000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-stough.webp"><img src="../gallery/weather-la-stough.gif" alt="Walkers use the path beside the vehicle gate below Stough Canyon"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1774044000000,-5710000,17775000,14000,wx"><img src="../gallery/weather-la-stough-closed.webp" alt="A red sign closes the pedestrian gap next to the gate during the March heat advisory"></a> |

Select a frame to open that date. The temperatures are station readings at BUR,
4.9 km from the trail. The closure follows the city notice.

## Three afternoons at 3 PM Pacific

Use the [regional weather archive](../world/WEATHERARCHIVE.md). These
views center on the trailhead at 14×. Change the last number to
`7000` to see the first switchback and Nature Center together.

```sh
./projector --la-weather 1773352800000 -5710000 17775000 14000
./projector --la-weather 1773698400000 -5710000 17775000 14000
./projector --la-weather 1774044000000 -5710000 17775000 14000
```

| March 2026 | Burbank Airport at 2:53 PM PDT | What to watch |
| --- | --- | --- |
| Thu 12 | 91°F, wind from 140° at 7 kt, gusts to 15 | Walkers at the gap |
| Mon 16 | 91°F, wind from 190° at 8 kt | Two bikes climbing past returning hikers |
| Fri 20 | 97°F, wind from 200° at 5 kt | Red notices and no trail traffic |

The [airport weather station](https://mesonet.agron.iastate.edu/request/download.phtml)
(`BUR`) is 4,945 m from the camera center.
All three reported clear skies and 10 miles of visibility. The archive's
22:00 UTC scans show zero precipitation rate and zero cloud cover at
the camera. Trailhead temperatures may differ.

## What closed

The [City of Burbank's March 17 notice](https://www.burbankca.gov/newsroom/-/newsdetail/20124/stough-canyon-and-wildwood-canyon-trail-closures-march-18-20-2026)
closed the trails in Stough and Wildwood canyons for March 18–20.
It left reopening conditional. The [replay](../../src/lastough.blood)
shows notices for those three local calendar dates, even with weather
off. The precise posting and removal times are unknown. The order
covers trails only. No closure of the parking area or center is assumed.

[Parks and Recreation](https://www.burbankca.gov/web/parks-recreation/nature-center)
lists sunrise to sunset access, posted closure signs and mountain biking
on the fire roads. March 12 and 16 illustrate ordinary daylight use.
The five-minute cycle of six hikers and two bikes is simulated, as
is the parked turquoise car. Attendance, sign designs and parking occupancy
are unknown. Other dates show the site without an access status.

## Where to look

The [mapped gate](https://www.openstreetmap.org/node/351415367) at
34.2133668, −118.3071481 lies near the [two stone piers](https://onthegrid.city/los-angeles/burbank/stough-canyon-nature-center).
The [USGS 3DEP B23 survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
of January 7–8, 2024 resolves two groups of returns about 4.7 m apart
and 1.4 m above grade. A third post leaves a roughly 2.4 m center-to-center
gap. The [trail and turnout](../../src/lastoughsite.blood) use the shared
ground plane. The first hairpin rises about 12 m in the survey.

The [fire road](https://www.openstreetmap.org/way/31464378),
[turnaround](https://www.openstreetmap.org/way/1456610620),
[footpath](https://www.openstreetmap.org/way/31721121) and
[center approach](https://www.openstreetmap.org/way/31721133) follow
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/),
December 29, 2026 at 19:49 UTC. [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
tile `m_3411854_ne_11_060_20240506` supports the estimated 4–5 m
dirt surface and the planted island. The modeled tree crowns use
lidar peaks with a near-infrared vegetation check. The [county building
layer](BASINBUILDINGS.md) supplies the center's 11.6 m roof.

Run `blood test --release --guard -k "Stough Canyon"` for the
[clock, clearance, clipping, depth and printable replay checks](../../src/lastoughtests.blood).
In a 132 by 66 cell crop starting at column 192, row 85, switching
only the trail scene under March 16 light changed 60 cells at 7×
and 125 at 14×. Rewinding returned the same image at both scales.
For a different trail affected by weather, visit [Griffith Park](GRIFFITHRUN.md).
