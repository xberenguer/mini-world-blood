# Spring Valley parks

## Echo Trail Park

A small crowd gathers on the oval lawn beside the sandy expanse of Echo Trail Park.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1775327413200,-2512,4419"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/echo-trail.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/echo-trail.gif?v=vegas1" alt="Visitors gather near the green oval and play area at Echo Trail Park." width="675"></picture></a>

[Visit the Day of Play](https://xberenguer.github.io/mini-world-blood/#view=1775327413200,-2512,4419) · April 4, 2026 at 11:30 a.m.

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
The shared Valley loader applies [the surface pass](../src/echotrail.blood)
to the decoded daytime buffer after file validation and fixed shadow
removal. It changes neither the files nor the solar masks. All local dimensions use metres east
and north of 36.086892622, −115.263383667.

The May 16, 2024 [USDA NAIP survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
tiles `m_3611562_ne_11_060_20240516` and `m_3611563_nw_11_060_20240516`
show an open sandy parcel and compact facilities near the southeast corner.
The lawn, paved areas, play shades, spray surface and court use measured
aggregate colors and approximate extents. The west and central sections
stay dry. No aerial imagery ships.

A two-metre inset yielded 147,452 one-metre reference samples with
median RGB (210, 182, 145). Across 15,674 projected park samples the
median changed from (150, 141, 85) to (210, 180, 143). Samples where
green exceeds red by more than eight fell from 21.8% to 1.8%, compared with 2.2%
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
2 × 2 day patches after file validation. The district surface
`71f7e15f5eb98130` receives the local correction, while a trial map
with `7490d5e8adeba8fc` already has the adjusted terrain. No sample
in either signature has a fixed shade correction. Other versions keep
their original terrain and receive no activity here.

On macOS, all 42,882 modified bytes were confined to the park's day crop.
The trial map stayed byte-identical. A walker trace at 100 ms put 9,565
positions on the path and 45 on the curb, with none elsewhere. A replay
on the [district survey](NEVADAROOFS.md) compared 130 public frames plus
13 without the West sheet. Every frame passed the printable ASCII check
and matched a forced cold redraw, including camera movement, return trips,
held views, weather and clock handoffs. The prepared survey also passed
the 80-frame ASCII check.

## Paul Meyer Park

Below the ballfield, a tiny ball crosses the blue court and comes back.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797115504500,-3168,3222"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/meyer.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/meyer.gif?v=vegas1" alt="Two players trade shots on the blue courts at Paul Meyer Park." width="680"></picture></a>

[Follow the rally](https://xberenguer.github.io/mini-world-blood/#view=1797115504500,-3168,3222) · December 12, 2026 at 2:45 p.m.

Clark County lists [Paul Meyer Park](https://parkslocator.clarkcountynv.gov/Search/ParkDetail?parkId=71)
and the [Helen Meyer Community Center](https://www.clarkcountynv.gov/government/departments/parks___recreation/facilities/helen-meyer).
Its [field sheet](https://www.clarkcountynv.gov/assets/documents/government/departments/parks___recreation/services/paul-meyer-park.pdf#page=1)
identifies one lit, fenced baseball field with 90 ft base paths, a dirt
infield and synthetic outfield.

### Survey

The same OpenStreetMap extract and licence as Echo Trail supply the
[park boundary](https://www.openstreetmap.org/way/144461364),
[diamond](https://www.openstreetmap.org/way/493959451),
[community center](https://www.openstreetmap.org/way/493959450),
[play area](https://www.openstreetmap.org/way/493959449) and the
[west](https://www.openstreetmap.org/way/1560298584) and
[east](https://www.openstreetmap.org/way/1560298585) courts.
Coordinates are metres east and north of 36.106712441, −115.253272556.

The May 2024 NAIP survey above places home plate near (−54.1, 78.5).
The model spaces bases 27.432 metres apart. A fit to 101 points along
the infield edge puts the arc center near (−59.05, 60.79) with a
28.84 m radius. The [surface model](../src/meyerfield.blood) leaves a
red perimeter track. Half-metre samples at least 0.8 m inside the
field gave median RGB (184, 112, 75) where red exceeded green by 40
and (59, 78, 55) where green exceeded red by eight. These groups held
16,520 and 15,215 samples respectively. The simplified turf outline
and the green threshold disagreed over about 1.9% of the sampled area.

In the [USGS 3DEP survey](https://registry.opendata.aws/usgs-lidar/)
for [Clark County in 2022](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json),
8,810 returns at least 1.5 m inside the community center had a median
height of 4.09 m above nearby ground. The 2,799 returns above 5.8 m
had a median of 6.82 m. The raised section uses an approximate
outline and NAIP teal (76, 152, 170). Its 2.73 m rise casts a
sun-dependent shadow clipped to the lower roof. Field light poles
could not be reliably located. The model lights only the registered
playing surface during active sessions. Intensity is simulated.

### Use of the park

Walkers turn eight metres before the ends of the
[southwest path](https://www.openstreetmap.org/way/493959453),
[north path](https://www.openstreetmap.org/way/493959454) and
[short connector](https://www.openstreetmap.org/way/493959457) to avoid curb
ramps and the parking aisle. Daylight, summer heat, weather and the
weekend affect demand. The splash pad follows the Echo Trail season
above, including the [county opening in March 2026](https://www.clarkcountynv.gov/news/031926-splash-pads-open).

The [baseball tryout listing](https://toptiervegas.squarespace.com/tryouts)
advertised June 27, 2025 from 19:00 to 21:00 Pacific. Tennis listings on
[December 12](https://www.meetup.com/las-vegas-tennis-for-fun/events/qcsqbvyjcqbqb/)
and [December 19, 2026](https://www.meetup.com/las-vegas-tennis-for-fun/events/qcsqbvyjcqbzb/)
gave 14:30 to 16:30 Pacific. Only those dates use the listed windows.
All play and attendance are simulated. Other baseball sessions use
90-minute slots between 08:00 and 21:00, with seasonal and weather
gates. [The schedule](../src/meyerplay.blood) keeps this field separate
from tournaments at other parks.

### Registration and checks for both parks

[West attachment](../src/west.blood) checks eight 2 × 2 day patches
after file validation. The district fingerprint `910709d02bd0bf62`
enables local terrain and activity. Unknown maps and absent West keep
their existing appearance. The park changes 2,665 daytime samples
within the parcel, including 432 infield or track and 412 turf samples.
It leaves night bytes, solar masks and the original files intact.

Use pan (−3168, 3222) at `1797115500000` ms for tennis, `1751080500000`
for the lit field or `1751083200000` for lights out. A 100 ms trace of
the three paths kept 4,003 samples inside the park and off the lot,
building and diamond. None of the 4,316 supplemental roof footprints
intersected the parcels. All seven roof or façade samples projecting
over the Meyer boundary retained their colors. St John the Baptist and both
Spanish Trail registrations still matched.

The macOS release passed 125 guarded tests with
`blood test --release --guard -k 'Spring Valley Parks' -k 'Spanish Trail' -k 'West' -k 'Valley' -k 'ASCII' -k 'Nevada'`.
A local public survey replay compared 288 frames with West plus 24
without it. Held views, odd pans, edge crossings, returns, weather
changes, time jumps and outgoing poses all matched cold redraws at
2560 × 1664. A separate 80-frame check found only printable glyphs in
9,748,480 cells. All six original district files retained their SHA-256
digests. The checks require no new map bake.
