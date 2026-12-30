# Summer at Playa del Rey

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784404494000,-19620000,-10163000,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-playa-arrival.webp"><img src="../gallery/la-playa-arrival.gif" alt="Two visitors arrive on the sand at Playa del Rey"></picture></a>

[Watch two visitors arrive](https://xberenguer.github.io/mini-world-blood/la/#view=1784404494000,-19620000,-10163000,32000).
At 12:54:54 PM Pacific on July 18, 2026, a pair comes down from
the back of the beach. Advance 8 seconds to see the towel go down
and 18 seconds to see the umbrella open. Walkers pass on the ocean
side. Their last few footfalls stay in place when you pan or rewind.

Compare [Saturday afternoon](https://xberenguer.github.io/mini-world-blood/la/#view=1784406300000,-19613000,-10175000,11000),
[Tuesday afternoon](https://xberenguer.github.io/mini-world-blood/la/#view=1784060700000,-19613000,-10175000,11000)
and [a January Saturday](https://xberenguer.github.io/mini-world-blood/la/#view=1768685100000,-19613000,-10175000,11000).
At 32×, move toward the sea to follow swimmers through the breakers.
Weather observations can thin the crowds. The people, paths, times,
group sizes and shade choices are simulated.

## How many people come here?

The [California Natural Resources Agency beach survey](https://gis.cnra.ca.gov/arcgis/rest/services/Ocean/CSMW_Los_Angeles_County_Beach_Attendance/MapServer/0)
lists Dockweiler North annual attendance estimates of 1,313,350 in
2008, 1,408,310 in 2009 and 1,199,850 in 2010. That covers a longer
stretch than this scene. There is no hourly visitor count for this patch.

For the shape of the year, the model uses the Northern Area attendance
column from the [2024 County lifeguard reports archived by Malibu](https://www.malibucity.org/Archive.aspx?AMID=71).
These are beaches farther north. Reporting days differ among the towers.
The numbers set relative seasonal demand at Dockweiler. They don't say
how many people were present at once.

| 2024 | Reported attendance | 2024 | Reported attendance |
|---|---:|---|---:|
| [Jan](https://www.malibucity.org/Archive/ViewFile/Item/745) | 200,095 | [Jul](https://www.malibucity.org/Archive/ViewFile/Item/785) | 1,549,750 |
| [Feb](https://www.malibucity.org/Archive/ViewFile/Item/746) | 135,585 | [Aug](https://www.malibucity.org/Archive/ViewFile/Item/786) | 1,262,250 |
| [Mar](https://www.malibucity.org/Archive/ViewFile/Item/747) | 279,800 | [Sep](https://www.malibucity.org/Archive/ViewFile/Item/827) | 793,710 |
| [Apr](https://www.malibucity.org/Archive/ViewFile/Item/782) | 302,770 | [Oct](https://www.malibucity.org/Archive/ViewFile/Item/828) | 394,165 |
| [May](https://www.malibucity.org/Archive/ViewFile/Item/783) | 308,575 | [Nov](https://www.malibucity.org/Archive/ViewFile/Item/829) | 98,100 |
| [Jun](https://www.malibucity.org/Archive/ViewFile/Item/784) | 1,178,385 | [Dec](https://www.malibucity.org/Archive/ViewFile/Item/835) | 162,580 |

Divide each month by its calendar days and normalize to July. Interpolate
smoothly between mid-months. Weekdays use 58% of weekend group demand.
Walkers stay active in the cooler months and nearer sunrise and sunset.
The local solar clock, regional rain, residual wetness, marine wind,
gusts and swell affect the four activities separately. Without matching
measurements the simulation uses the seasonal daylight pattern in calm
conditions. All thresholds and weekday factors are design choices.

## Offshore temperature and swimming

Scripps [buoy 46221](https://www.ndbc.noaa.gov/station_page.php/?station=46221)
samples water about 0.46 m below the surface in Santa Monica Bay, roughly
20 km offshore from this scene. Temperature can differ at the waterline.
A fresh report adjusts the likelihood of modeled swimmers entering the
water. It leaves the people on land, air temperature, waves and tide alone.
Closures, rain and surf still take precedence.

The attendance curve already reflects seasonal change. Compare the
reported temperature with the median for that time of year, using
17,298 readings from the [2024 NDBC station archive](https://www.ndbc.noaa.gov/data/historical/stdmet/46221h2024.txt.gz).
Group readings by UTC month and ease between those medians on the same
local calendar as the attendance curve. A difference of 3 °C or more in
either direction changes swimming demand by up to 20%. The response
curve is a modeling choice. One year of offshore readings cannot describe
long-term climate or tell us how many swimmers entered the water.

The [native marine worker](../PORTMET.md#host-integration) uses only a
matching report at or before the selected time. Missing, stale or disabled
observations leave the prior seasonal behavior intact. The public browser
and offline captures use that fallback.

To verify the monthly reference, save the linked archive outside the
repository and run the following offline check from the project root.
It checks the uncompressed edition, timestamps, units and Blood table.

```sh
python3 -BS tools/weather/check_playa_sst.py ../46221h2024.txt.gz
```

On December 30, 2026 a native check with the 18 public LA survey files
held wave measurements and the clock fixed and switched just the
temperature report. At 32×, 17.9 °C on August 3, 2024 at 20:26 UTC
reduced active tracks from seven to five. On September 8 at 20:56 UTC,
22 °C raised two to four. These are model counts with wind, level and air
inputs left at their defaults. Each centered view changed 20 printable
cells. Reversing the zoom, shifting the camera and then clearing the
temperature restored each comparison frame. Dusk, night and 0.4× views
were unchanged. Across 36 comparisons the mean brightness and standard
deviation each moved less than 0.002 on a 0–255 scale. The count of
pixels with a channel at 255 stayed unchanged.

## Footing and access

The dry paths occupy 7,740 square metres, 240–455 m south of Ballona
Creek and 9–45 m inland from the 1.5 m contour in the local
[Ballona frame](BALLONA.md). The entire strip falls inside [Dockweiler
State Beach, OpenStreetMap relation 14412358](https://www.openstreetmap.org/relation/14412358)
on the December 30, 2026 survey, at least 23 m inside its mapped
boundary. © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright).

The [USGS Los Angeles B23 point survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
from December 4–8, 2023 supplies 103,597 classified ground returns
there, from 2.79 to 4.29 m NAVD88. Each of the 18 by 107 roughly
two-metre bins had at least 19 ground samples. No routes extend through
the creek structures or the Culver Boulevard outfall. Swimmers track the
same tide and beach profile as the waves, about 10–24 m seaward.

Historical restrictions are separate from weather. The [County timeline,
pages 12–13](https://file.lacounty.gov/SDSInter/dbh/docs/1067735_BCAgendaJUN2020.pdf#page=12)
sets the March 27, 2020 closure, a May 13 active-only reopening and a
June 12 return of canopies. The [Fourth of July closure](https://publichealth.lacounty.gov/phcommon/public/media/mediapubhpdetail.cfm?prid=2473)
removes everyone again from July 3 at 12:01 AM until July 6 at 5 AM.
The [May 9, 2024 water closure](https://publichealth.lacounty.gov/phcommon/public/media/mediapubhpdetail.cfm?prid=4700)
removes swimmers while dry visitors remain. The model restores swimming
on the [May 12 clearance date](https://publichealth.lacounty.gov/phcommon/public/media/mediapubhpdetail.cfm?prid=4703).
Date-only notices use local calendar days. This short replay history has
no live beach-closure feed and cannot establish current water safety.

## Check the scene

Run `blood test --release --guard -k 'LA Beach'` to exercise dates, weather,
routes at both tide limits, depth occlusion, rewind and printable output.
For the arrival replay use the native 600 × 420 crop at x 980 and y 616
in the 2,560 × 1,664 display. The three instants above use the same
camera at −19,620 m east, −10,163 m north and 32×.

## Sand and tide

The winter survey captures a low berm, a gentle dip behind it and
a change of grade near the southern end. Across this part of the strand,
12 transects at 20 m intervals start 240 m south of Ballona Creek.
At each station, take the median classified ground elevation in 14
adjoining 4 m cross-shore bins centered 0–52 m inland from the existing
1.5 m contour. Each bin spans 20 m alongshore. The 168 medians draw on
168,856 returns from the same B23 survey, including the dry visitor area.
The sparsest bin had 314 returns.

The renderer uses those slopes to vary the sunlight across the sand.
The surface softens at both ends and toward the upper beach. It follows
the [same nearshore tide as the breakers](BALLONA.md) and dims when
rain leaves a wet surface. Small streaks, the shell line and compressed
edges by the towels are illustrative. The berm reflects a winter survey.
Seasonal grading or later storms may move it.

The guard suite checks both directions of sunlight, dry and wet sand,
clipped pans, high-water clearance and the unmodified night scene.
