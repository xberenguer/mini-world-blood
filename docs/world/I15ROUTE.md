# From the Strip to downtown Los Angeles

One continuous **427,315.38 m** route starts on westbound W Flamingo Road,
46 m west of Las Vegas Boulevard South. It ends on southbound N Broadway
26 m before W 1st Street. This is a dated map for the simulation. It has
no live restrictions, travel times, lane guidance or separate return path.
Seeking backwards retraces the same carriageway.

## Read the distance

Validate [i15-route.bin](../../tools/terrain/i15_route.py) using
`i15_route_valid(data)` on load. The [shared reader](../../src/i15drive.blood)
has no cursor or clock. Use `i15_count(data)` for the vertex count,
`i15_point(data,index)` for a vertex, `i15_length(data)` for the route
length and `i15_sample(data,metres)` for any fractional seek. All distances
and positions are planar metres in WGS 84 / UTM 11N (EPSG:32611).
The returned `I15Pin` carries `metre`, `east`, `north`, the unit tangent
`de,dn` and the outgoing `stage`. The end holds the final tangent. NaN
and negative distances hold the first point. Overshoots hold the last.
Each seek takes at most 12 distance comparisons.

| Stage | First point | Metre | Outgoing movement |
| ---: | ---: | ---: | --- |
| 0 | 0 | 0.00 | W Flamingo Road west |
| 1 | 32 | 865.26 | Turn left onto I-15 south entrance |
| 2 | 60 | 1,343.05 | I-15 south through Primm, Baker, Barstow, Victorville and Cajon Pass |
| 3 | 2548 | 359,482.81 | Ontario connector toward Los Angeles |
| 4 | 2593 | 360,170.10 | I-10 west |
| 5 | 3496 | 423,764.90 | Downtown spur at I-5, then US 101 north at 424,908.59 m |
| 6 | 3579 | 426,457.78 | Exit 2C for Spring Street |
| 7 | 3607 | 426,644.18 | N Spring south, W Arcadia west, N Broadway south |

The car visits **385421.76 E, 3769140.03 N twice**. The exit ramp passes
under Arcadia at 426,519.16 m. The car comes back over the bridge at
426,771.49 m. Keep progress by distance. Snapping a car to the nearest
coordinate can skip this entire loop. These are the only non-adjacent
segments meeting on the packed path, checked with a Shapely STRtree.

### Camera checks

* The first point (664401.35, 3998221.73) inverts to longitude −115.173350,
  latitude 36.114757. [The Vegas projection](../../tools/valley_roads.py)
  gives working coordinates (800.554, 510.952) and display pan (321, 190).
* [The Vegas pan limit](../../src/valleypan.blood) reaches y 19840 at
  42,242.21 m. Jean / SR 161 is 63.42 m farther on. The last terrain row
  ends at 43,824.73 m near (650320.47, 3959609.36). Use the same route in
  absolute UTM through that boundary. Primm Boulevard is at 62,006.22 m
  and the state line at 62,606.89 m. The simplified [overview](MOJAVEROAD.md)
  starts at the Spaghetti Bowl and has different distance marks.
* The final point (385064.29, 3768823.18) is (−223.71, +9.18) relative
  to [the LA City Hall grid](../../src/laprojection.blood).

## Rebuild from public geometry

The U.S. Census Bureau's [2026 TIGER/Line All Roads](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html)
files supply the coordinates. Download the original ZIPs for
[Clark](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/tl_2026_32003_roads.zip),
[San Bernardino](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/tl_2026_06071_roads.zip)
and [Los Angeles](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/tl_2026_06037_roads.zip).
Keep inputs and numerical outputs outside Git. The [generator](../../tools/terrain/i15_route.py)
pins their SHA-256 values and lists all 17 traversals by county, LINEARID,
inclusive vertex range and direction. It checks every raw join in NAD83,
projects to UTM, models the turns below, accumulates distance and rounds
each field once. No simplification from the 397-point overview enters the pack.

Use Python 3.11 or newer with pyshp 3.2.0 and pyproj 3.8.0 (PROJ 9.8.1).
Use new output names. The CSV is optional.

```sh
python3 tools/terrain/i15_route.py INPUT /tmp/i15-route.bin --csv /tmp/i15-route.csv
blood test --engine native --release --guard -k 'I-15 drive' -k 'Mojave road'
tools/check_i15_route.sh /tmp/i15-route.bin
```

I15A is 43,816 bytes with SHA-256
`2b05ec9ea48fee3497019a25fd138f7042a070d3f3749094a7b48a0d7dcafe4f`
and CRC-32C `62560449`. The first 64 bytes are the magic, then 15
little-endian u32 fields for EPSG, year, units per metre, record bytes,
count, total centimetres, header bytes and eight first-point indices.
The 3,646 twelve-byte records hold three little-endian u32 words. The
first contains cumulative centimetres in its low 29 bits and the stage
in its high three. The other two hold easting and northing in centimetres.
That storage precision exceeds the accuracy of the road survey.

The [release probe](../../tools/i15_probe.blood.in) verifies 19 landmarks,
all vertices, every midpoint, stage order, turns and 427,315 consecutive
one-metre seeks. Measured displacements range from 0.9925 to 1.0095 m.
The longest source chord is 5.494 km. Draw the segments between points.
The largest heading change is under 15 degrees.

## Connections and assumptions

* The [RTC interchange diagram](https://assets.rtcsnv.com/wp-content/uploads/sites/4/2020/03/09142433/RTC-DTA-Report.pdf#page=16)
  shows the Flamingo crossing. The Census cross-median link starts early.
  Continue to westbound vertex 17, opposite the eastbound ramp entry, for
  the left turn. The four modeled turns use quadratic arcs with tangent
  setbacks of 16 m at Flamingo, 18 m at Spring, 10 m at Arcadia and 15 m
  at Broadway. Each uses 12 chords and changes stage halfway if needed.
* On San Bernardino LINEARID 11020508601175, vertices 1051 and 1292
  introduce isolated side steps near Barstow and north of Victorville.
  Each lies over 7 m from the Caltrans SB line while both neighbours are
  within 2.1 m. Connecting those neighbours avoids turns up to 37.5 degrees.
  At Ontario a 21 m link shifts nearly 11 m across the freeway. A cubic
  taper from vertex 10 to 14 on 1102341945889 follows the approach and
  departure tangents, with 46 m and 40 m handles and 16 chords.
* [Caltrans I-15 exits](https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/exit/f0017849-15-a11y.pdf#page=3)
  identify the I-10 west connection. [I-10 west near I-5](https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/exit/calnexus-i-10-03-2020-a11y.pdf#page=2)
  leads to US 101 north. [US 101 exit 2C](https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/exit/202412-calnexus-us-101-a11y.pdf)
  serves Spring northbound and Broadway southbound. The drive uses the
  Spring exit and surface streets to reach Broadway.
* Direction and grade checks used © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  under [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).
  The December 26, 2026 [Geofabrik Nevada](https://download.geofabrik.de/north-america/us/nevada.html)
  extract shows two turn lanes on way 27831413 and the one-way entrance
  396508081 → 14291239 → 1001690189. The [LA road survey](../../tools/terrain/LA_ROADS.md)
  from December 28 shows ramp 148385499 → 405183748 feeding right onto
  405178826. Westbound Arcadia 148385367 and 1030399736 are bridge
  sections. Way 148385368 allows the left turn at Broadway. Local
  restriction relations checked December 29 did not prohibit these turns.
  OSM coordinates are separate from the Census pack.
* For an independent alignment check, use the [NDOT and Caltrans reference
  layers](MOJAVEROAD.md#independent-alignment-check) in UTM 11N. At five-metre
  intervals from each start up to but excluding the end, measure the
  shortest distance to the matching directional line. Exclude entrance,
  exit and Ontario ramps. The Nevada SB portion (points 60 to 550) gave
  median 4.37 m and max 10.50 m. California SB (550 to 2548) gave 1.17
  and 14.80 m. I-10 WB and US 101 NB (2593 to 3579) gave 0.61 and
  17.14 m. These distances describe differences between map layers.
  The line represents the whole carriageway.
