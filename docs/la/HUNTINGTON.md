# A walk through the foam at Huntington Dog Beach

[Follow the near pair](https://xberenguer.github.io/mini-world-blood/la/#view=1784406247240,19479812,-42295020,32000)
· [Stop to sniff](https://xberenguer.github.io/mini-world-blood/la/#view=1784406325950,19547758,-42355286,32000)
· [Catch a paw splash](https://xberenguer.github.io/mini-world-blood/la/#view=1784406100025,19591762,-42401168,32000)
· [See the wider reach](https://xberenguer.github.io/mini-world-blood/la/#view=1784406300000,19527325,-42340238,1650)

Start the clock at 1:24 PM Pacific on July 18, 2026. A dark dog walks
into the edge of a breaking wave. Its handler stays on the wet sand.
A second pair passes higher up. Watch for a faint reflection as the
water recedes, then two sets of tracks. At this beach the dogs stay on
leads, even where the foam reaches their paws. For a game of fetch,
visit [Rosie’s](ROSIE.md) in Long Beach.

## Where the walk fits

[Huntington Beach Municipal Code §13.08.070(A)](https://ecode360.com/44892822)
allows dogs on leads up to six feet in the exception between the
22nd Street extension and Seapoint, including the water activity zone.
The model keeps each adult with one dog. The [beach steward](https://www.dogbeach.org/faq)
lists 5 AM to 10 PM access. Simulated visits occupy the daylight portion.
The game suppresses the walk during the [May 1–4, 2020 closure](https://voiceofoc.org/2020/05/coronavirus-city-beaches-get-states-ok-to-reopen-coastal-access-while-other-beaches-remain-closed/),
with [state approval for reopening on May 5](https://www.parks.ca.gov/pages/712/files/Joint-letter-to-City-of-Huntington-Beach.pdf).
The [October 3, 2021 oil spill closure](https://cms3.revize.com/revize/huntingtonbeachca/Documents/Departments/Police/Crime%20Information/Press%20Releases/2021/Huntington-Beach-Provides-Updates-on-Yesterday%27s-Oil-Spill.pdf)
suppresses shore activity through [6 AM on October 11](https://www.surfcityusa.com/orange-county-oil-spill-updates/).
The dates cover two known disruptions. The scene has no live beach advisory feed.

Use EPSG:32611 offsets from (385288, 3768814) m. From (19592, −42388),
measure distance toward 22nd Street along (0.741318343, −0.671153570)
and inland along (0.671153570, 0.741318343). The 400 m beach treatment
spans −280 to +120 m along this axis. The 264 m walk stays between
−212 and +52 m. Approximate street extensions meet the shore near
−910 m at [Seapoint](https://www.openstreetmap.org/way/400244570) and
+1091 m at [22nd Street](https://www.openstreetmap.org/way/13329155).
This leaves hundreds of metres of margin at either end.

[Mapped beach](https://www.openstreetmap.org/way/370756170),
[coastline](https://www.openstreetmap.org/way/157341965),
[tower 26](https://www.openstreetmap.org/way/1274731595),
[tower 24](https://www.openstreetmap.org/way/279683233) and
[bluff fence](https://www.openstreetmap.org/way/1389948461) checked
December 30, 2026 at 01:50:36 UTC. © [OpenStreetMap contributors, ODbL](https://www.openstreetmap.org/copyright).
The public park polygon does not track the moving waterline. The
shoreline section ends below the path and fence.

## Sand and water

* [USGS California Gaps B23, work unit 2](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/CA_CaliforniaGaps_B23/USGS_CA_CaliforniaGaps_B23_Project_Report.pdf#page=3)
  covers [tile 11SMT404726](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/CA_CaliforniaGaps_B23/CA_CaliforniaGaps_2_B23/LAZ/USGS_LPC_CA_CaliforniaGaps_B23_11SMT404726.laz).
  The selected returns date to November 10, 2023, 19:06–19:25 UTC.
  EPSG:6340 to EPSG:32611 gives a nominal 2 m horizontal uncertainty.
  Heights use NAVD88 metres. The strand moves over time.
* For the relief table use class 2 medians in 21 sections 20 m apart.
  At each section sample 14 adjacent 6 m bins with centers from −30 m
  to +48 m inland. The 294 bins contain 233,609 ground returns. The
  shoulder above the flatter terrace shades differently as the sun moves.
  Median return intensity rises from 1,046 at −30 to −13 m inland to
  2,572 at +15 to +32 m. This supports contrasting materials. The
  palette, individual ripple marks and strand line are illustrative.
* Interpolate levels from 1 m cross-shore medians between −30 and +11 m,
  skipping empty bins and smoothing with a Gaussian of 1.1 bins.
  [Newport Bay entrance, NOAA 9410580](https://tidesandcurrents.noaa.gov/benchmarks/9410580.html)
  supplies nearby mean sea level and mean high water of 0.790 and
  1.369 m NAVD88. Those two contours at the origin sit at −25.97
  and −11.72 m. The local slope changes toward the berm. Beyond the
  mean sea contour the extrapolated low-water excursion is limited to
  12 m. The simulation does not infer offshore soundings from dry lidar.
* The animated surface uses the regional tide model. Fresh accepted
  wave, wind and water samples take precedence where the marine sampler
  covers the view. Otherwise, wave conditions follow the
  [2025 Long Beach Channel buoy archive](https://www.ndbc.noaa.gov/data/historical/stdmet/46256h2025.txt.gz).
  Of 17,401 reports, 17,376 had significant height in 0–35 m, dominant
  period in 1–40 seconds and direction in 0–360 degrees. For each UTC
  month take median height and period and the circular mean of incoming
  directions rounded to a degree. Interpolate between mid-months. Offshore
  observations cannot give the timing or height of a specific breaker.

## Replay checks

Regional [seasonal attendance](BEACH-VISITORS.md) changes the likelihood
of a walk. Actual individuals and routes are simulated. Wind, rain, high
water and heavy surf suppress visits. Offline replays use the same UTC
time on each platform. The five `LA Huntington` guards cover the profile,
seasonal and reported waves, weather closures, the lengths of both
segments of each sagging lead, dry handlers, pauses, depth, rewind,
printable output and ambient light across zoom levels.

On December 30, 2026 the release checks rendered 48 printable zoom,
reversal and hold frames per build in the same day, dusk and night
sequence. At the first camera 53,241 samples changed in a 120 by 60
character crop over 1.237 seconds. Rewind restored the frame exactly.
The 32× crop now shows wet sand where the coarse mesh showed water.
Mean brightness rose from 104 to 140 on a 0–255 scale. At 1× it moved
from 122.6 to 122.8. At a dark 32× shoreline camera that measure was
6.4 before and 7.2 after. The static layer fades out by 0.25×.
The moving layer took a median 64 microseconds at 1× and 514 at 32×
in the isolated daytime Mac run, excluding the cached surface, character
fit and presentation.

For the next survey, compare the bluff toe and shoreline against a later
winter or post-storm profile before extending this reach toward the towers.
