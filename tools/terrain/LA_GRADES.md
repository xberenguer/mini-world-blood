# Los Angeles road clearance

The [optional overlay](../../src/lagrades.blood) associates a lower
driveable link with one or more higher road segments. It uses the same
coordinates as the [regional roads](LA_REGIONAL_ROADS.md) and the
[traffic network](LA_REGIONAL_TRAFFIC.md). Its 4,130 pieces refer to
segments of deck. A long bridge can have several pieces.

The overlay has 864 freeway and 7,076 street keys with 20,574
associations. These include nearby approaches so a vehicle crossing
the end of a link can be partly underneath the same deck. Keep one
vehicle clock and check lamps and body samples independently as they
pass under the road. Use the corresponding road width at the camera's
zoom. Keep the explicitly surveyed spans and existing crossing
priorities intact.

## Evidence and scope

Use © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under ODbL and the Census and Caltrans sources of the regional packs.
The matcher uses structure tags, layer order, local direction, path
continuity and distance. It rejects uncertain joins and same-road
continuations. The Caltrans 53 1210 check joins the I-405 carriageways
above both directions of I-710. Width estimates and unmatched ramps
still need local review. Do not convert an ordinary crossing into a
bridge merely because two paths intersect on screen.

The original bridge inventory still works when this file is missing.
The browser can load the file locally from **Road bridges**. It can
cover passing cars from the freeway data already loaded. An overlay
contains no travel schedule of its own.

## Rebuild from the matching surveys

Use Python 3.11 or later with NumPy, Shapely 2, pyproj and osmium. Run
from the source root. Set `PACKS` to a directory containing the matched
`la-regional-roads.bin`, `la-regional-traffic.bin` and `la-graph.bin`.
Set `PBF` to the Southern California extract pinned by SHA-256 in
[the matcher](la_grades.py). The graph and the PBF are additional inputs
to the public browser bundle. Choose new output paths.

```sh
python3 -B -m unittest tools.terrain.test_la_grades
python3 -B -m tools.terrain.la_grades --directory "$PACKS" --osm "$PBF" \
  --output la-grades.bin --audit clearance.tsv
```

The registered LGC1 file has 171,976 bytes and SHA-256
`7f0305e2ebb6e1884f7afe2050da0a8dd00117bb25a8034b711b4b5cf129db62`.
The loader checks the header, editions, length and checksum. Recompute
the ownership and verify the witnesses on a new road or street edition.

Run `--road-check` beside the installed overlay and require the 40
covered approaches and four I-710 checks. A skip means the extra layer
was absent. Inspect `--la-view 1798478546000 2970900 -25236350 689`
and repeat at 1000, 500 and 250. Move time in 100 ms steps. Lower lamps
should reach the deck edge and emerge beyond it on the same path.
Append the file and remove it at a paused browser view as a separate
check. The original frame should return.
