# Practice resumes at Las Vegas Country Club

| Monday · 1:56 p.m. | Tuesday · 11:55 a.m. |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707170160000,512,-1514"><img src="gallery/weather-vegas-practice-quiet.webp" alt="Empty grass and footbridge by the Las Vegas Country Club practice area" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707249318000,512,-1514"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-practice.webp"><img src="gallery/weather-vegas-practice.gif" alt="A cart stops and a red umbrella crosses the footbridge toward the green" width="100%"></picture></a> |

[See the umbrella on the bridge](gallery/weather-vegas-practice.webp) · One second of city time per frame. Both views isolate the activity with the sky layer off.

On Tuesday, February 6, 2024, follow a pale cart to the water, then
watch a red umbrella cross the bridge. At the south edge of the green
the caddie folds it. Two players putt and walk out to collect their balls.

Use the public survey at **512, −1514**. These links use Pacific time.

| Replay | What to look for |
| --- | --- |
| [Monday, 1:56 p.m.](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707170160000,512,-1514) | Quiet practice area |
| [Tuesday, 11:55:18 a.m.](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707249318000,512,-1514) | Cart approaches from the east |
| [11:55:53 a.m.](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707249353000,512,-1514) | Caddie on the bridge |
| [11:56 a.m.](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707249360000,512,-1514) | Follow the umbrella toward the players |
| [12:45 p.m.](https://xberenguer.github.io/mini-world-blood/?map=survey#view=1707252300000,512,-1514) | End of the illustration |

## Evidence and timing

The [Las Vegas Review-Journal](https://www.reviewjournal.com/sports/golf/rainy-weather-changes-little-for-liv-golf-players-2994845/)
reported at 1:14 p.m. that rain kept tournament players off the course
Monday and most of Tuesday morning. Its account places a player on the
practice green in drizzle. At 11:56 a.m. the [airport observation at LAS](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=LAS&station=VGT&data=wxcodes&data=vsby&data=p01i&year1=2024&month1=02&day1=06&hour1=15&minute1=00&year2=2024&month2=02&day2=06&hour2=22&minute2=00&tz=UTC&format=onlycomma&report_type=3&report_type=4)
also recorded light rain. The airport and the course are separate sites.

The report gives no official closure or reopening time. The **11:55 a.m.
to 12:45 p.m. PST** vignette is a simulation on this date only. The
anonymous figures, cart, umbrella, strokes and five-minute sequence are
illustrative. Weather rendering remains independent. These links work
without a local weather archive.

## Registration

The [club](https://lasvegascc.com/Membership) lists a range and putting
green. Two patches near the clubhouse have a turf signature like those
of mapped greens. We infer their use for practice. Neither the reporting
nor the survey identifies which patch a player used that morning.

The [USDA NAIP tile](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126250?f=json)
is `m_3611555_se_11_060_20240516`, acquired May 16, 2024. To check the
shapes, use [the survey query](../tools/terrain/la_cover_sources.py) with
`(126250,666510,4000000,240,250)` for RGB and near infrared. Keep the
EPSG:32611 bounds and request 480 × 500 samples at 1 m. In a centred
5 × 5 window require 14 samples satisfying all four tests below.

```text
0.398 < NDVI < 0.52    69 < R < 90    90 < G < 112    57 <= B < 79
```

Use four-connected groups of 631 and 242 samples near UTM
(666735.5, 4000364.5) and (666766.2, 4000320.3). Exclude the range.
Take the convex hull of sample centres in local site metres, inset
0.5 m, simplify at 0.4 m and round vertices to 0.1 m. The two
[footprints](../src/clubpads.blood) cover about 555 and 209 m².
They intersect 93 base samples, of which 86 pass the original bare-soil
and open-ground checks. This all-date correction changes daylight turf
only. The north survey, solar pairing and local signatures must agree.

Paths on [the course](https://www.openstreetmap.org/relation/1809892)
come from the [December 26, 2026 Nevada survey](../tools/northgolf.py).
Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [cart](https://www.openstreetmap.org/way/134124147) stops about 4 m
short of the water. The caddie follows the [bridge](https://www.openstreetmap.org/way/134124163)
and [footway](https://www.openstreetmap.org/way/134124156). Small colour
accents are widened for the common 5 × 7 ASCII fit.

Run `blood test --release --guard -k "Country Club practice"` to check
the date bounds, mask, paths, motion handoff and printable output.
