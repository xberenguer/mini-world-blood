# Spring Valley parks

## Echo Trail Park

Clark County [lists the park at 5655 Buffalo Drive](https://parkslocator.clarkcountynv.gov/Search/ParkDetail?parkId=119).
The [county expansion announcement](https://www.clarkcountynv.gov/news/090226-echo-trail-community-center)
describes a tennis and pickleball court, play area, splash pad and walking
trail. The planned community center is expected in 2028. Its future site
remains open in the model.

### Terrain

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0, [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html)
timestamp 1798320081. [The parcel](https://www.openstreetmap.org/way/210546119),
[perimeter trail](https://www.openstreetmap.org/way/1049424250) and
[court](https://www.openstreetmap.org/way/1072948783) identify the site.
The Valley bake applies [the surface pass](../src/echotrail.blood) between
the street and landscape passes. All local dimensions use metres east
and north of 36.086892622, −115.263383667.

The May 16, 2024 [USDA NAIP survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
tiles `m_3611562_ne_11_060_20240516` and `m_3611563_nw_11_060_20240516`
show an open sandy parcel and compact facilities near the southeast corner.
The lawn, paved areas, play shades, spray surface and court use measured
aggregate colors and approximate extents. The west and central sections
stay dry. No aerial imagery ships.

A two-metre inset yielded 147,452 one-metre reference samples with
median RGB (210, 182, 145). On the projected grid the median changed
from (150, 141, 85) to (211, 182, 149). Samples where green exceeds
red by more than eight fell from 21.8% to 1.0%, compared with 2.2%
in the reference. This threshold describes color only. It cannot
identify individual plants.

### Activity

The [walking loop](../src/springwalk.blood) follows the perimeter,
the north side of [the small circle](https://www.openstreetmap.org/way/1409454808)
and [the path back](https://www.openstreetmap.org/way/1409454807).
It covers about 1,307 metres. Speeds, numbers, tennis rallies, shade
and individual positions are simulated. Daylight and weather affect
visits. The [county opening notice](https://www.clarkcountynv.gov/news/031926-splash-pads-open)
included Echo Trail on March 20, 2026. The model uses a conservative
10:00–17:00 spray window from April through September with that early
opening only in 2026. Hours and closing date are assumptions.

The [Day of Play invitation](https://www.clarkcountynv.gov/news/032626-echo-trail-park-day)
listed April 4, 2026 from 11:00 to 13:00 Pacific. The
[county's recap](https://www.clarkcountynv.gov/news/040426-echo-trail-park-cleanup)
reports about 500 attendees. A small representative group appears
on the oval lawn for this event. There is no automatic annual repeat.

### Registration and verification

With the matching Valley map, use pan (−2512, 4419) to include the whole
park, or (−1734, 4419) without West. The event example is
`1775327400000` ms. [Registration](../src/springplay.blood) checks six
2 × 2 day patches after file validation. The matching signature is
`7490d5e8adeba8fc`. The earlier `71f7e15f5eb98130` disables this activity.
None of the 24 new samples has a fixed shade correction.

A native macOS map check compared each changed half-sample against the
boundary and the original road, water and roof masks. It found 59,203
changes confined to park or court fill. The ordinary tree and night
passes can affect neighboring samples. A walker trace at 100 ms put
9,565 positions on the path and 45 on the curb, with none elsewhere.
All 104 public-survey frames passed the printable ASCII check and matched
a forced cold redraw, including camera movement, held views, weather and
clock handoffs.
