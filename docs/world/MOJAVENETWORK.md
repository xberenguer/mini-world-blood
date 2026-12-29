# Roads across the Mojave

The regional map can follow connected centerlines between W Flamingo Road
in Las Vegas and N Broadway at W 1st Street in Los Angeles. **These are
undirected map distances.** An arc can run against traffic. The graph
does not encode turn restrictions, access, closures, travel time or lane
choice. Keep the [separate I-15 driving survey](I15ROUTE.md) for its
detailed turns and the passenger inspection lanes at Mountain Pass.

## Connected chains

The [independent checker](../../tools/terrain/mojave_network_check.py)
uses straight-line metres in EPSG 32611 and the same first and last nodes
for each comparison. It requires each waypoint to be unambiguous and each
chain to have zero repeated nodes. Distances are rounded to 0.1 km.

| Geographic comparison | Intermediate node IDs | Nodes | km |
| --- | --- | ---: | ---: |
| Shortest in this graph, via the Foothill Freeway and I-605 | None | 631 | 425.8 |
| Primm and Ontario, I-10 west | 32749, 31147, 20990, 20944, 9697 | 648 | 426.8 |
| Primm and Pearblossom Highway, west of Victorville | 32749, 31147, 20396 | 723 | 467.1 |
| Searchlight and Nipton | 35128, 32458, 31007 | 730 | 488.8 |
| Primm, Cima, Kelso and Baker | 32749, 31147, 30169, 30836, 30335, 29666 | 795 | 499.9 |
| Searchlight, Kelso and Pearblossom Highway | 35128, 32458, 31007, 30169, 30836, 30335, 29666, 20396 | 947 | 602.6 |

Node 33071 is at 664401 E, 3998222 N. Node 9524 is at 385048 E,
3768803 N. The eastern comparisons have a sharp reversal near the
US 95 interchange at 689340 E, 3980890 N. Keep these as connectivity
tests. The [National Park Service](https://www.nps.gov/moja/planyourvisit/conditions.htm)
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

The 35,638 nodes have 37,663 undirected edges in 319 components. The
largest connects 30,859 nodes and 9,649.7 of 10,436.1 km. Divided roads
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
The builder separated 1,849 candidate crossings in the county inputs.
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

## Rebuild and verify

Use Python 3.10 or later with pyshp 3.2.0 and pyproj 3.8.0. Keep the input
directory and both working and final map data outside the checkout.

```sh
python3 -B tools/terrain/mojave_network_test.py
python3 -B tools/terrain/mojave_network.py "$survey" "$output/mojave-network.bin"
python3 -B tools/terrain/mojave_network_check.py "$output/mojave-network.bin"
```

The last command needs only the Python standard library. This edition
is 1,172,884 bytes with SHA-256
`4c52fb5dbeb2a9374b9657b22cc2550bc8cdfb8f7a41072591a182ee3785c7c9`.

MJN1 starts with 16 little-endian 32-bit words. The header is
`MJN1, 1, 64, 32611, 320000, 4032000, 384000, 320000, 2026, 16, 8,
35638, 75326, 37663, 1172884, 0`. Each node stores signed easting and
northing, then unsigned first arc index and degree. Each arc stores an
unsigned destination index and road class (1 primary, 2 secondary or
selected local, 3 connector). All indices start at zero. Each list has
strictly increasing destinations, symmetric reverse arcs, no loops and
no zero-length spans. The last unsigned word is CRC32C `0x3b98968c`
over all preceding bytes. Draw one copy of each edge.

Junctions and class boundaries survive 8 m path simplification. An edge
longer than 4,096 m is subdivided so the viewer can cull distant nodes.
The longest stored span is 4,082.85 m. Graph nodes at the same metre
remain separate where the underlying survey does not warrant a turn.
