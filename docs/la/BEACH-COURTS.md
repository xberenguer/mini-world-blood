# Doubles at Playa del Rey

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784406298572,-19440000,-10269000,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-volleyball.webp"><img src="../gallery/la-volleyball.gif" alt="Two pairs play out a point on the public sand courts at Playa del Rey."></picture></a>

[See the serve](https://xberenguer.github.io/mini-world-blood/la/#view=1784406298572,-19440000,-10269000,32000) ·
[See the set](https://xberenguer.github.io/mini-world-blood/la/#view=1784406302662,-19440000,-10269000,32000) ·
[See the full bank of courts](https://xberenguer.github.io/mini-world-blood/la/#view=1784406301012,-19427000,-10307000,11200)

Watch the blue and red teams. The near side gets a dig away, sets its
partner and sends the ball down the open side. After two short bounces
one player walks over, picks up the ball and rolls it back under the net.
Try noon on a summer weekend for simultaneous games. At dusk the removable
lines disappear with the players and the posts and nets remain.

## Finding the nets

The [county beach description](https://beaches.lacounty.gov/dockweiler-beach/)
lists volleyball nets. Two mapped sand pitches near Playa del Rey,
[482875200](https://www.openstreetmap.org/way/482875200) and
[482875225](https://www.openstreetmap.org/way/482875225), give a search
area. The geometry check uses the 2026-12-30 01:50:36 UTC snapshot,
© [OpenStreetMap contributors, ODbL](https://www.openstreetmap.org/copyright).

* The [USGS Los Angeles B23 point cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  supplies the 26 post positions and height estimates. The search window
  covers east −19494 to −19335 m, north −10465 to −10204 m relative
  to (385288, 3768814) in EPSG:32611, elevation 0–10 m. The December
  4–8, 2023 subset contains 604,826 returns.
* Subtract the mean of the eight nearest ground returns from each
  unclassified point. Trace lines of returns over 1.12 m above the
  sand, then pair the tall clusters above 2.52 m along those lines.
  Median post positions give spans of 10.47–12.09 m. For each span,
  take the median height of returns over 1.25 m within 0.5 m of its
  axis across the central 8.5 m. Estimates range from 2.14 to 2.45 m.
  Sparse returns may hit mesh or cords below the top band.
* Twelve of the fitted 16 × 8 m rectangles fall inside the first
  polygon and one inside the second. The smallest gap between playing
  rectangles is 5.56 m. The nearest mapped restroom is over 16 m away.
  These measurements describe one survey. Equipment can change over time.

## What is modeled

The [county court policy](https://beaches.lacounty.gov/la-county-beaches-volleyball-courts/)
covers doubles, challenges and regulation heights. The [USA Volleyball
2025–27 rules, sections 1–3](https://usavolleyball.org/wp-content/uploads/2023/09/2025-2027-USAV-Beach-Rules-Book_FINAL.pdf#page=18)
inform the playing area, 8.5 × 1 m net, 5 cm tape and 21 cm ball.
The observed post separations and estimated tape elevations remain in the
model even where they differ from regulation dimensions. Mesh finer than
a character contributes a translucent shade.

The same [season, local daylight and weather model](BEACH-VISITORS.md)
as nearby visitors determines demand. Rain, a storm or a beach-use
restriction suspends the games. The teams, colors, four-player exchanges,
scuffs in the sand and timing are illustrative. There are no match records
or live court occupancy measurements.

Replay a sample point from 1784406298572 ms UTC. The serve is at +1.73 s,
the two attacks at +5.25 and +8.41 s, the landing at +9.21 s and the
roll at +14.20 s. At 32× the ball travels about one character per 0.02 s
during the serve. The `LA Beach` guards sample two directions in 1 ms
steps, including clearance of all three flights and the return beneath
the mesh, and check depth, local weather, replay and ASCII motion.

A local release comparison at that camera, 1×, 11.2× and 32×, covered
midday, dusk and night. At 32× midday 2.31% of display pixels changed.
Mean luma on those pixels fell from 182.9 to 169.3 out of 255 and its
standard deviation rose from 33.9 to 45.4. Channel spread over 85 applied
to 0.36% of the affected pixels. At night only the unlit equipment was
visible, with mean luma 20.5 against surrounding sand at 16.8.
