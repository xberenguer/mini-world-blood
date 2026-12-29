# Sahara Express at Blue Willow Lane

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798491005000,-8862,3752"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/willow-sx.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/willow-sx.gif?v=vegas1" alt="Two silver Sahara Express buses approach from opposite directions. One waits behind the crossing while the other opens its doors." width="720"></picture></a>

[Watch both coaches](https://xberenguer.github.io/mini-world-blood/#view=1798491005000,-8862,3752) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/willow-sx-view.webp?v=vegas1) · December 28, 2026 · 12:50:05 PM in Las Vegas

Look just below and right of center in [Summerlin](SUMMERLIN.md), near Howling Coyote. The eastbound coach opens at stop 6510 while the westbound coach waits on the other side of the median. It then crosses Blue Willow and calls at 6506. [Watch the same corner after midnight](https://xberenguer.github.io/mini-world-blood/#view=1798451455000,-8862,3752) to see the brake lights.

## Which trips run

The [August 2026 RTC route map](https://rtcws.rtcsnv.com/routepdf/SX.pdf#page=1) shows SX on West Sahara between Town Center and Hualapai. The [RTC static feed](https://hub-rtcsnv.opendata.arcgis.com/pages/gtfs) marks both Blue Willow times as **estimates**. For the pair above they are 12:50:29 and 12:50:50. The feed uses a common route axis. The scene separates the two directions and covers 450 metres of each, leaving the neighborhood side streets quiet.

| Service in August 2026_20261103 | Days | Eastbound | Westbound |
| --- | ---: | ---: | ---: |
| Weekday | 249 | 73 | 74 |
| Saturday | 58 | 61 | 60 |
| Sunday | 57 | 60 | 60 |

The 398 trip records serving Blue Willow yield 50,461 estimated calls from August 23, 2026 through August 21, 2027 after calendar exceptions. Each service day starts twelve hours before local noon, including on Pacific clock changes. The last westbound call at 26:43:53 falls on the following morning. Only the published schedule runs here. There is no live tracking or extra event dispatch.

## How the lane works

The [eastbound](https://www.openstreetmap.org/way/1043455570) and [westbound](https://www.openstreetmap.org/way/1043416344) approaches have right-turn pockets. Buses stay in the outside through lane and ease to the curb beyond the zebra crossing. The front door stops within a metre of each RTC coordinate, beside [6510](https://www.openstreetmap.org/node/13124285193) and [6506](https://www.openstreetmap.org/node/13124285268). Road and platform geometry comes from the December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The articulated 18 m body, silver finish, orange SX stripe and eight-second curb dwell are simulated. RTC's [December 2026 service notice](https://www.rtcsnv.com/ways-to-travel/new-years-eve-transit-detours/) mentions a 60-foot vehicle on an SX-B trip east of the Strip. It gives no vehicle assignment for this corner. When the feed allows at least 90 seconds from 6509 eastbound or 81 seconds from 6315 westbound, the coach waits eight seconds with doors closed before the first crossing. That models a slower approach on 24,312 calls. The actual signal phases, stop-line position and queue lengths are unknown.

## Replay checks

Run `python3 tools/check_willow_sx.py /path/to/google_transit.zip /path/to/nevada.osm.pbf` with the pinned RTC and Nevada files and the project's terrain Python dependencies. It checks all 364 service dates, 13 route shapes, both approaches and both doors. Run `blood test --release --guard -k 'Blue Willow'` for the calendar, speed, dwell and occlusion tests. On a registered survey, `./projector --summerlin-check` adds 16 comparisons against full redraws.

In the local macOS release check, every 0.1 m along both paths including the two coach ends passed the road and solar masks (9,362 samples). The public capture and native replay matched outside the credit rows for 337 frames across dawn, noon and night. The median CPU time for the visibility check plus drawing was 21.3 µs with both coaches, 12.7 µs with one and 6.6 µs with neither in view at this corner, across ten batches of 1,000 calls each. This excludes the final ASCII projection and display.
