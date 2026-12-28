# Returning shoppers on Route 207

Follow the tiny shopper from the bus door to the refuge in the middle of Meadows Lane.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798487034000,-3760,-1592"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/meadows.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/meadows.gif?v=vegas1" alt="A passenger leaves Route 207 and crosses toward the mall, pausing partway across the road." width="680"></picture></a>

[Meet the bus](https://xberenguer.github.io/mini-world-blood/#view=1798487034000,-3760,-1592) · Look right of center at 11:43:54 a.m. on December 28.

At the [Springs Preserve camera](WEST.md) (−3760, −1592), look south of the mall for the [207](WESTBUS.md). The first simulated shopper on December 28, 2026 steps off at 11:43:54 Las Vegas time and boards the other way at 12:28:06. The same person, coat and home persist through the entire visit, including a rewind. The person is about two screen pixels tall.

| Local time | Epoch milliseconds | What to look for |
| --- | ---: | --- |
| 11:43:54 | 1798487034000 | Eastbound front door at 6798 |
| 11:44:21 | 1798487061413 | Pause on the pedestrian refuge |
| 11:45:39 | 1798487139000 | Sidewalk beside the mall drive |
| 12:25:25 | 1798489525682 | Walking back along the same frontage |
| 12:28:06 | 1798489686000 | Westbound front door at 1800 |

## What is scheduled

The Regional Transportation Commission of Southern Nevada (RTC) [207 Alta/Stewart](https://rtcws.rtcsnv.com/routePDF/207.pdf) connects Alta at Rainbow to Meadows Lane. Use the [pinned static feed, release and attribution](WESTBUS.md#schedule-and-credit). Within August 23, 2026 through August 21, 2027, the model pairs eastbound 81 → 6798 with westbound 1800 → 82. The two mall stops have estimated times. For each selected service and trip, check the ordered stops in `stop_times.txt`. On these midday trips 81 is nine minutes before 691. Stop 82 is fifteen minutes after 5866 on weekday schedules and thirteen minutes after on weekend schedules. The final westbound departure of the day omits 82. The model only uses the verified runs.

## What is simulated

One or two adults per modeled shopping day come from [synthetic households](HOUSEHOLDS.md) 190000–190063. The sample gives 639 round trips over 361 dates. These numbers describe the animation only. Each visit occupies one adult and reserves no car. A short walk at the Rainbow end, selection of trips, pace, curb waits and a 35–100 minute stay are inferred. Only the Meadows Lane end is drawn. No live passenger, device, vehicle identifier or individual home location is used.

[Meadows Mall](https://www.meadowsmall.com/en/visit/) identifies bus stops on Meadows Lane and publishes opening hours. Visits stay between 11:00 and 18:00, a conservative window within the listed December 28–January 3 hours. Exact opening dates can vary. The model skips Thanksgiving, Christmas and Easter as a precaution based on a [secondary holiday listing](https://holidayshoppinghours.com/holiday-mall-hours/nv-meadows-mall-open-closed-hours/). The RTC calendar still controls the bus.

## Where the path is known

[South sidewalk](https://www.openstreetmap.org/way/1384210295), [zebra crossing](https://www.openstreetmap.org/way/1384210304), [refuge](https://www.openstreetmap.org/way/1384210307), [second crossing](https://www.openstreetmap.org/way/1384210306) and [north sidewalk](https://www.openstreetmap.org/way/1384196325) form a connected path. Both crossings are unsignalized. The return stays on the north side. Geometry comes from the December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The frontage path to the [Red Entrance](https://www.openstreetmap.org/node/12818039501) is an estimate. The [USDA NAIP tile from May 16, 2024](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126251?f=pjson) shows paving beside the [service road](https://www.openstreetmap.org/way/543023043). Bright pavement typically sits 5.5–6 m from its center near the bend. The simulation hides the uncertain first 24 m between sidewalk and approach while walking time continues. It also hides the last few meters at the entrance. There is no indoor route.

Run `blood test --engine native --release --guard -k 'Meadows'` for the paired calendar, household occupancy, doors, crossing waits, clock changes, occlusion and camera alignment. A separate replay against both original and seam-corrected west surveys checked 2,147 visible instants on the first walk, a partially covered head near the building, sparse pixel restoration and clock blends. Recheck the schedule, four approach patches and path clearance when replacing either survey.
