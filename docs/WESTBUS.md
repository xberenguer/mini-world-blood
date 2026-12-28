# Route 207 on Meadows Lane

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798514620000,-3760,-1592"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/meadows-207.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/meadows-207.gif?v=vegas1" alt="A westbound coach brakes at the curb, opens its doors and pulls away along Meadows Lane." width="720"></picture></a>

[Catch Route 207 on Meadows Lane](https://xberenguer.github.io/mini-world-blood/#view=1798514620000,-3760,-1592) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/meadows-207-view.webp?v=vegas1) · Dec 28, 2026 · 7:23:40 PM

Look below and left of center in the full view. About 15 seconds into the replay, the westbound coach calls at stop 1800. [Watch an eastbound arrival in daylight](https://xberenguer.github.io/mini-world-blood/#view=1798490620000,-3760,-1592) on the same stretch.

The [west survey](WEST.md) covers the section of [RTC 207 Alta/Stewart](https://rtcws.rtcsnv.com/routePDF/207.pdf) between Decatur and Valley View, south of Springs Preserve. For a quick check, use camera (−3760, −1592) on December 28, 2026, Las Vegas time. An eastbound bus calls at stop 1801 at 12:41:57 and 6798 at 12:43:54. A westbound bus calls at 5866 at 19:23:00 and 1800 at 19:23:55. No 207 runs through the segment at 02:58.

## Schedule and credit

The Regional Transportation Commission of Southern Nevada (RTC) provides [developer access](https://www.rtcsnv.com/ways-to-travel/transit-services/for-developers/) to its [static schedule](https://hub-rtcsnv.opendata.arcgis.com/pages/gtfs). This independent simulation uses the same [pinned release](TERMINAL.md) as the airport, `August 2026_20261103`. The [public ZIP](https://developer.rtcsnv.com/transitData/google_transit.zip) changes over time. Verify its SHA-256 against `1448e595969c5a9ed834e0df434f9fd4f1e2b542edc15deec3f81d7b286afc5f` before comparing runs. The [Hub site metadata](https://www.arcgis.com/sharing/rest/content/items/6ae41cfc642441ad87d77153b77f7934?f=pjson) lists CC BY-SA for the site. The [GTFS page metadata](https://www.arcgis.com/sharing/rest/content/items/945b1cfffcc14e74b70614c3f3e91e3d?f=pjson) and archive specified no separate feed license. Only grouped timings and the simulation are stored here. No archive, individual trip records or vehicle locations are needed at runtime.

Filter `trips.txt` to route 4772 and join `stop_times.txt` in stop sequence order. Group each direction's first timing reference by headway and elapsed seconds. The five displayed stops use the following offsets. Only 5866 is a [GTFS timepoint](https://gtfs.org/documentation/schedule/reference/#stop_timestxt) on this stretch. The other four times are estimates in the feed.

| Direction and shapes | Timing reference | Stops in travel order | Seconds from reference |
| --- | --- | --- | --- |
| East, 15204 and 15205 | 691 on Decatur, before segment | 1801, 6798 | 57, 174 or 72, 218 |
| West, 15206 and 15207 | 5866 after Valley View | 5866, 1800, 1799 | 0, 55, 134 or 0, 66, 161 |

Apply `calendar_dates.txt` over `calendar.txt` from August 23, 2026 through August 21, 2027. Eleven exceptions give 249 weekday schedules with 29 trips each and 115 weekend schedules with 26 each. The 10,211 passages are all on their own local service date, separated by at least 11 minutes. The segment goes quiet outside this release.

## Motion and checks

Curb lanes follow [Meadows Lane](https://www.openstreetmap.org/way/645496978) past [the mall](https://www.openstreetmap.org/way/645496979) to [Valley View](https://www.openstreetmap.org/way/421588047). Road geometry comes from the December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The outer lanes, 40-foot coach, eight-second dwell and braking are simulated. Two timing profiles include a closed-door wait at the mapped mall signals [eastbound](https://www.openstreetmap.org/node/13478295171) or [westbound](https://www.openstreetmap.org/node/13478295169). The signal phases are illustrative. Coaches fade before the turns. There is no live dispatch or tracking.

Run `blood test --engine native --release --guard -k 'Meadows buses'` to check the calendar, both Pacific time changes, the four motion profiles, doors, 30 mph limit, lamps and foreground occlusion. A separate local check sampled 17,052 positions every 0.1 m on both the original and seam-corrected west maps. All were open. Replaying day and night with even and odd camera offsets restored the same pixels after moving, blending, seeking and rewinding. Six small daylight patches register the segment. Recheck the patches and lane clearance if the map or road geometry changes.

The full `--west-check` now includes 30 comparisons at these stops on a registered map. It advances the bus, seeks to an empty street, repeats that quiet frame and rewinds, at both camera alignments. The combined western check passed 120 crop comparisons and 181 full redraws on Mac and Linux ARM64. All 13 existing reference images matched on both. The next step is to connect selected visits to the mapped sidewalks and return service.
