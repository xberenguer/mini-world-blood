# Roads across the Mojave

The regional map can follow connected centerlines between W Flamingo Road
in Las Vegas and N Broadway at W 1st Street in Los Angeles. **These are
undirected map distances.** An arc can run against traffic. The graph
does not encode turn restrictions, access, closures, travel time or lane
choice. Keep the [separate I-15 driving survey](I15ROUTE.md) for its
detailed turns and the passenger inspection lanes at Mountain Pass.

## Follow the gold line

[Download Regional.html](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-regional-20261229/Regional.html) and open it in a browser. The file works offline. Use **All roads** to switch the background road layer on or off. Choose **Pick two points** or **Pick three points** and click near road vertices in travel order. Drag between selections. Each point keeps the search radius shown when you picked it. **Clear** starts a new trace. On a disconnected selection the viewer clears the old path and disables the distance slider.

The **Trace** menu offers seven comparisons with the same endpoints.
Near Los Angeles, follow the line from the upper right. Path 1 crosses
the mountains at Cajon Pass and turns west along the foothills. Path 4
turns west earlier, on the desert side of the San Gabriels.

| 1 · Foothill and I-605 | 4 · Pearblossom Highway |
| --- | --- |
| <a href="../gallery/mojave-west-path1.webp"><img src="../gallery/mojave-west-path1.webp" alt="A gold trace crosses the dark ridge at Cajon Pass and turns west across the Los Angeles basin" width="100%"></a> | <a href="../gallery/mojave-west-path4.webp"><img src="../gallery/mojave-west-path4.webp" alt="The same western map with the trace running north of the San Gabriels before turning south into Los Angeles" width="100%"></a> |

At the Nevada end, path 2 heads southwest through Primm. Path 7 swings
east to Searchlight, turns west toward Nipton, then loops south through
Cima and Kelso on the way to Baker. The Las Vegas start lies 1.4 km
beyond the northern edge of the full frame.

| 2 · Through Primm | 7 · Through Searchlight and Kelso |
| --- | --- |
| <a href="../gallery/mojave-east-path2.webp"><img src="../gallery/mojave-east-path2.webp" alt="The direct gold line runs southwest from southern Nevada through Primm toward Baker" width="100%"></a> | <a href="../gallery/mojave-east-path7.webp"><img src="../gallery/mojave-east-path7.webp" alt="The eastern line passes Searchlight and loops south through Kelso before returning northwest to Baker" width="100%"></a> |

Each pair shows the same part of the 384 km wide map at 10 a.m.
Pacific on December 28, 2026. To replay any row in the table below,
place [`mojave.bin`](MOJAVEPACK.md) and `mojave-network.bin` together.
Use any path number from 1 through 7. At 300 m per sample the overview
uses the base terrain, so the [close relief](MOJAVERELIEF.md) is optional.

```sh
./projector --mojave-view 1798480800000 512000 3872000 300 --path 1
```

Proposed additions to the detailed I-15 drive include the Kelso–Baker
loop, the Foothill Freeway, I-215 and historic Route 66. Each needs
checks of carriageways, ramp directions, turning movements and access
before a vehicle could follow it.

## Connected chains

The [independent checker](../../tools/terrain/mojave_network_check.py)
uses straight-line metres in EPSG 32611 and the same first and last nodes
for each comparison. It rejects ambiguous waypoints, repeated nodes and
direction changes over 120 degrees. These checks catch reversals onto a
parallel carriageway. Distances are rounded to 0.1 km.

| Path | Geographic comparison | Intermediate node IDs | Nodes | km |
| ---: | --- | --- | ---: | ---: |
| 1 | Shortest in this graph, via the Foothill Freeway and I-605 | None | 631 | 425.8 |
| 2 | Primm and Ontario, I-10 west | 32749, 31147, 20990, 20944, 9697 | 648 | 426.8 |
| 3 | Primm and San Bernardino, I-215 to I-10 west | 32749, 31147, 23000 | 711 | 449.8 |
| 4 | Primm and Pearblossom Highway, west of Victorville | 32749, 31147, 20396 | 723 | 467.1 |
| 5 | Searchlight and Nipton, US 95 to SR 164 | 34893, 35128, 32458, 31007 | 769 | 489.9 |
| 6 | Primm, Cima, Kelso and Baker | 32749, 31147, 30169, 30836, 30335, 29666 | 795 | 499.9 |
| 7 | Searchlight, Kelso and Pearblossom Highway | 34893, 35128, 32458, 31007, 30169, 30836, 30335, 29666, 20396 | 986 | 603.7 |

Node 33071 is at 664401 E, 3998222 N. Node 9524 is at 385048 E,
3768803 N. Node 23000 is on I-215 at 472140 E, 3773242 N. The two
Searchlight chains follow I-11 through node 34893 at 685016 E, 3985889 N.
The [National Park Service](https://www.nps.gov/moja/planyourvisit/conditions.htm)
publishes changing road conditions and construction closures in the preserve.

## Sources and coverage

Use the original U.S. Census Bureau [2026 TIGER/Line All Roads](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html)
ZIP files for [Clark](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/tl_2026_32003_roads.zip),
[San Bernardino](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/tl_2026_06071_roads.zip)
and [Los Angeles](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/tl_2026_06037_roads.zip).
The [builder](../../tools/terrain/mojave_network.py) checks the original
[three SHA-256 pins](../../tools/terrain/i15_route.py). It uses the same
NAD83 geographic coordinates as WGS 84 at regional scale. It clips
projected geometry to the integer-metre interior of MJV1. No names,
addresses, source imagery or private map inputs enter the file.

The 35,637 nodes have 37,663 undirected edges in 319 components. The
largest connects 30,858 nodes and 9,649.7 of 10,436.1 km. Divided roads
can contribute both carriageways. Coverage includes named S1100 primary
roads, S1200 secondary roads, S1630 ramps, S1640 service drives, and a
small selection of S1400 route-numbered or explicitly named links. Local
streets and counties outside the three inputs are incomplete or absent.
Clipping, a missing named link, or a conservative crossing decision can
break a route. No gap is filled by snapping nearby endpoints.

### What counts as a junction

Join on exact source vertices before projection. Collapse aliases on the
same edge. Keep independent through-lines apart, even at a shared shape
point. A terminating mapped ramp can meet the mainline. Coincident
surface endpoints across a freeway can continue on their own level.
The builder separated 1,848 candidate crossings in the county inputs.
This rule can miss surface intersections and cannot prove grade everywhere.

Three reviewed exceptions allow turns across a continuing ramp at each
side of an interchange. [Caltrans lists these I-15 exits](https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/exit/f0017849-15-a11y.pdf#page=1).
The turns require the exact TIGER ramp and surface vertex, with no
primary road present. The mainline continues separately.

| Crossroad | TIGER ramp LINEARIDs | Surface LINEARIDs |
| --- | --- | --- |
| Nipton Road | 1102387291753, 1102387291752 | 1101433146820 |
| Cima Road | 1102341744178, 1102341744179 | 1101432730880 |
| Kelbaker Road and SR 127 | 1102342231222, 1102342231223 | 1101433851823, 1104265551347 |

The [park map guidance](https://www.nps.gov/moja/planyourvisit/basicinfo.htm)
locates the Cima and Baker entrances and the Kelso-Cima junction at Kelso
Depot. The graph also preserves Baker Boulevard at SR 127 and two Civic
Center turns on the I-15 survey. At 385422 E, 3769140 N, the US 101
exit and Arcadia Street retain different nodes, 9681 and 9682. A
coordinate-only join there would skip the loop under the bridge.

At [the I-11 and US 95 interchange](https://www.dot.nv.gov/Home/Components/News/News/3662/16?arch=1&cftype=RZ20HKTB&npage=12&selcat=20),
US 95 changes from primary to secondary. The builder verifies that Clark
County LINEARIDs 11042025562873 and 11012814469225 share an exact endpoint
at 688642 E, 3981104 N. Their headings differ by 1.55 degrees before
rounding. Keeping that continuation avoids a 164-degree reversal.

**Kramer Junction remains disconnected.** [Caltrans completed the SR 58
realignment in December 2020](https://dot.ca.gov/ctnews/archive/2021-02b).
The [interchange project](https://dot.ca.gov/caltrans-near-me/district-8/district-8-news/d8-news-release-2018-008-sr-58)
includes ramps at US 395. The selected records instead show two through
lines at 450574 E, 3872330 N with no ramp link. The checker keeps that
SR 58 segment outside the component containing US 395. Adding a turn at
the crossing would misrepresent the interchange.

## Rebuild and verify

Use Python 3.12 with pyshp 3.2.0 and pyproj 3.8.0. Keep the input
directory and both working and final map data outside the checkout.

```sh
python3 -B tools/terrain/mojave_network_test.py
python3 -B tools/terrain/mojave_network.py "$survey" "$output/mojave-network.bin"
python3 -B tools/terrain/mojave_network_check.py "$output/mojave-network.bin"
```

The last command needs only the Python 3.9+ standard library. This edition
is 1,172,868 bytes with SHA-256
`fbc0069a6f34fd7c20b840eff059f6359daa1db7b9551d2340ca613f9763a577`.

To regenerate the four [registered crops](../../tools/mojave-shots.txt),
use the directory with `mojave.bin` as `$base` and a new directory
outside the checkout as `$pictures`. The [gallery tools](../../DEVELOPMENT.md#ascii-gallery)
verify each decoded image against the printable ASCII font.

```sh
tools/gallery.sh render --mojave-paths "$base" "$output" "$pictures"
tools/gallery.sh check --mojave
```

MJN1 starts with 16 little-endian 32-bit words. The header is
`MJN1, 1, 64, 32611, 320000, 4032000, 384000, 320000, 2026, 16, 8,
35637, 75326, 37663, 1172868, 0`. Each node stores signed easting and
northing, then unsigned first arc index and degree. Each arc stores an
unsigned destination index and road class (1 primary, 2 secondary or
selected local, 3 connector). All indices start at zero. Each list has
strictly increasing destinations, symmetric reverse arcs, no loops and
no zero-length spans. The last unsigned word is CRC32C `0xb48e949c`
over all preceding bytes. Draw one copy of each edge.

Junctions and class boundaries survive 8 m path simplification. An edge
longer than 4,096 m is subdivided so the viewer can cull distant nodes.
The longest stored span is 4,082.85 m. Graph nodes at the same metre
remain separate where the underlying survey does not warrant a turn.
