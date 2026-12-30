# Walk a beach cruiser to The Strand

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784405809900,-14953959,-20992809,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-hermosa-cruisers.webp"><img src="../gallery/la-hermosa-cruisers.gif" alt="Customers push beach cruisers between the palms on 13th Street."></picture></a>

[Watch three customers pass the palms](https://xberenguer.github.io/mini-world-blood/la/#view=1784405809900,-14953959,-20992809,32000)
on July 18, 2026. Select **Play**. They leave in single file, wait at
Beach Drive and walk around the planters on 13th Street, about 80 m
north of Hermosa Pier.

* [See the turn](https://xberenguer.github.io/mini-world-blood/la/#view=1784405796500,-14945609,-20993020,27600)
  between the shop and beach.
* [Catch the return](https://xberenguer.github.io/mini-world-blood/la/#view=1784410300800,-14938523,-21000002,32000).
  The last bike out comes back first. The customers stop to swing each
  bike around before backing it into the line.
* [See the same access at dusk](https://xberenguer.github.io/mini-world-blood/la/#view=1794100109000,-14946153,-20994827,32000).
  Bikes clear the street at closing. The palms and paving remain.

## What follows the site

[Hermosa Cyclery](https://www.hermosacyclery.com/contact-us/) lists a
daily 9 am–7 pm opening at 20 13th Street. The [rental page](https://www.hermosacyclery.com/rentals/)
describes hourly cruising with a one-hour minimum charge. The
[conventional fleet](https://www.hermosacyclery.com/rentals/schu-eet-rental-bikes/)
includes 26-inch cruisers. The scene uses the same two-wheel geometry
as Santa Monica with swept-back bars, optional baskets and a person
holding one grip. The city describes a [walk zone](https://www.hermosabeach.gov/enjoying-hermosa/beach-strand-and-pier-regulations)
between 11th and 14th when its lights flash. Everyone in this short
scene walks the bicycle. No assumption about the light schedule is needed.

The [shop](https://www.openstreetmap.org/way/441992151) sits inland of
Beach Drive. Follow the [crossing](https://www.openstreetmap.org/way/1468883353)
and [café sidewalk](https://www.openstreetmap.org/way/1468883351) for
some solo trips. Larger groups turn onto the [wider motor-free lane](https://www.openstreetmap.org/way/1468883354).
The camera can lose sight of a solo customer behind the actual roofline.
The actors fade at the beach end, keeping all footprints over four metres
inland of the center of [The Strand](https://www.openstreetmap.org/way/854384284).
© [OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright),
survey date December 30, 2026 at 01:50:36 UTC.

The city's [2018 existing conditions, page 11](https://www.hermosabeach.gov/home/showpublisheddocument/11181/637001018228830000#page=11)
identify two Mexican fan palms and planters beside Good Stuff. The
[USGS Los Angeles B23 cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
on December 8, 2023 shows both trunks and their lean. Point heights,
relative to nearby ground, put the two crown tops at 13.8 and 15.0 m.
The low raised strips and pavement were compared with USDA NAIP imagery
from May 6, 2024. Crown shape, fronds, planting and joints are illustrative.

## What is simulated

The scene tracks a row of three illustrative rental bikes, a small
sample of the store's fleet. In each two-hour window one party can check
out up to three of them. Each trip lasts roughly 63–94 minutes. The same
customer, helmet, bicycle and basket return to the original place. The
street outside this short approach has no invented tracks while they are
away. There are no personal records, customer observations or shop sales.

This uses contemporary hours for scenes from 2024 onward. The calendar
weights weekends and the shared seasonal beach attendance curve. In a
2026 replay, this particular row served 162 simulated rentals in January
and 325 in July. Wet weather changes clothing and pavement. A change in
weather cannot erase an earlier checkout. Special closures and actual
staffing, rentals, parking positions and traffic gaps are unknown.
The public regional traffic pack has no vehicle stream at this crossing.
If that changes, check the waiting and yield behavior against those
vehicles before extending the route.

## Checks on December 30, 2026

Run `blood test --release --guard -k "LA Beach Hermosa"`. Four guards
exercise all 365 dates, both daylight saving changes, inventory and
identity, reciprocal motion, depth, wet and dry lighting, zoom and
final printable cells. They passed with all 250 selected LA, coast,
harbor, traffic, airport, weather and ground checks on 41ede7f4.

A separate 2.5 cm sweep checked bicycle and pedestrian envelopes against
the public building pack and OSM footprints. A 30 cm bend correction
cleared an object beside the café. Both paths also cleared the local
3DEP samples between 4.91 and 8.05 m NAVD88. This is a scene check.
LiDAR represents one survey and cannot guarantee present-day access.
At 10 ms intervals the minimum simultaneous bicycle center separation
was 2.24 m. The fastest sample was 1.123 m/s.

The table compares final ASCII frames at zoom 32 with the same public
2 m materials. Bright shows luma 220 or higher. Saturated shows a
channel span of at least 100.

| Scene | Mean luma before → after | Standard deviation | Bright | Saturated |
| --- | --- | --- | --- | --- |
| Three cruisers | 161.00 → 161.14 | 53.68 → 53.56 | 23.63% → 23.65% | 0.002% → 0.002% |
| Dusk | 62.00 → 61.95 | 34.14 → 34.16 | 0.697% → 0.697% | 0.887% → 0.887% |
| After closing | 39.03 → 38.92 | 39.79 → 39.81 | 1.037% → 1.037% | 1.465% → 1.465% |

The pale roofs and pavement in the existing daytime view account for
most of the bright area. The central crop averaged 139.2 versus 161.5
to the west. Mean changes dropped below 0.01 at zoom 8.3 and below
0.002 at 1.4 in these views. All six reversals through 1.4, 8.3 and
32 recovered the initial frame. Three holds reproduced exactly, changed
after advancing and matched again on rewind.

On the test Mac, 120 moving-camera samples per view at zoom 32 averaged
0.055–0.063 ms to redraw the ground and at most 0.016 ms for the motion
layer. A held camera reuses the ground. These measurements cover the
new layers only. End-to-end display timing remains a host check.
