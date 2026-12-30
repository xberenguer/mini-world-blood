# Traffic beyond central Barcelona

<a href="BARCELONA-METRO.md#bcn-motorway"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/bcn-motorway.webp"><img src="gallery/bcn-motorway.gif" alt="Traffic passes the ramps at the C-58 crossing"></picture></a>

The metropolitan [street survey](BARCELONA-METRO.md) now carries through
traffic. Follow the eastbound AP-7 for 56.81 km from the western edge of
the sheet, or follow the other carriageway for 56.49 km. Each uses one
continuous clock through changes of road record, tile, width and speed.
The central city's [1,301 itineraries](BARCELONA-TRAFFIC.md) run as before.

## Look under the bridge

Use the 231,654,881-byte BCN3 survey with `--barcelona-view`. The table
gives easting and northing in millimetres and zoom in thousandths.
Time is UTC milliseconds. At the AP-7/B-30 view, watch each stream
disappear under the two upper decks and reappear on the far side.

| View | East | North | Zoom |
|---|---:|---:|---:|
| AP-7 and B-30 | −4515000 | 12428000 | 9600 |
| C-32 in the Maresme | 21859000 | 18351000 | 9600 |
| C-58 crossing | −5929000 | 14306000 | 9600 |
| B-23 toward the city | −5722000 | −585000 | 9600 |

```sh
./projector --barcelona-view 1798716316639 -4515000 12428000 9600
./projector --barcelona-view 1798741916639 -4515000 12428000 9600
```

For the first three locations, repeat both times with 25 increments of
120 ms and return to the opening time. In a native headless check of
the complete survey, all 156 frames were printable and the 26 frames
of each take were distinct. All six full-frame checksums returned to
their initial values. At 9.6× the central 720 × 476 pixel crops differed
from traffic-off controls by 7,560 and 8,278 pixels on AP-7, 3,085
and 1,473 on C-32, and 4,830 and 2,456 on C-58, day and night respectively.
The dynamic pass leaves the underlying lamp records and street paint
unchanged. It respects the existing building depth mask. At the
AP-7 opening, an emerging vehicle 2.62 m beyond the surveyed deck edge
still needs clearance for the rear of its body in projection.

## What the evidence supports

The [29 December 2026 Geofabrik Catalonia extract](https://download.geofabrik.de/europe/spain/cataluna/cataluna-261229.osm.pbf)
supplies public one-way geometry, road numbers and tagged limits.
Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. The derived traffic index follows the same licence.
BCN3 stores the sole copy of the geometry. The 58,646-byte BCA1 index
contains offsets, drive times, speeds, stream counts and distances
covered by higher decks. It contains no vehicle IDs or observations.

* Of 169,782 road and path records on the complete sheet, 3,699 matched
  through roads by every vertex, width, rank and layer. That includes
  2,846 of 113,917 paths in the outer extension. The rest are between
  the central city outline and the earlier sheet boundary.
* There are 1,984 motorway, 704 trunk and 1,011 primary records, totaling
  756.26 km of directional geometry. Of these, 3,698 have an explicit
  one-way tag. [C-31C way 554425136](https://www.openstreetmap.org/way/554425136)
  uses the [motorway convention](https://wiki.openstreetmap.org/wiki/Key:oneway).
  AP-7 contributes 293 paths, C-32 261, C-58 178 and B-23 115.
* The compiler admitted 3,239 joins into 460 directed chains. It requires
  one predecessor and one continuation of the same numbered road at the
  endpoint, within 30 degrees. A change of way also requires a shared
  source node. A clipped part of the same way can meet at a pack seam.
  Roundabouts, unmapped gaps and tunnel interiors receive no new paths.
  BV-2005 and BV-2002 each have an isolated piece shorter than one second.
  Neither spawns a car. This leaves 458 active chains, including both
  long AP-7 directions.
* The 557 deck intervals come from higher crossing roads. A projected
  shoulder allowance also hides the car body and headlight pool as the
  vehicle passes into and out of cover. The allowance carries across
  a street-record boundary.
* The traffic itself is simulated. No live traffic or directional count
  feed is used. Free-flow targets are 84% of a tagged motorway limit
  and 77% on the other classes, with further reductions for bends.
  There are 166 paths without a numeric speed. Those use 30 km/h as
  a modeling input. Adjacent paths share a speed at the seam. Across the
  complete packed sample, modeled acceleration stays within +1.10 and
  −1.60 m/s² and the maximum distance residual after time rounding is
  1.4 cm.
* One stream uses the centerline. Only a chain with at least two tagged
  lanes and 6.3 m of width throughout gets two modeled streams. These
  run 1.66 m either side of center, with the right stream 8% slower.
  Departure spacing, demand by local hour, vehicle mix and braking are
  estimates. The model omits junction signals, turn permissions, traffic
  queues, lane changes, exact lane markings and temporary closures.
  A chain never selects an unverified turn onto a different numbered road.

## Reproduce and check

Use the same external DIR and dependencies as the metropolitan builder.
To verify the route section independently, run the following with the
prepared public pack and a fresh output path outside the repository.

```sh
python3 tools/bcn_arterials.py DIR DIR/b3/barcelona.bin DIR/arterials.bin
blood test --release --engine native -k 'Barcelona arterials'
```

The compiler checks the Catalonia PBF, city outline and complete packed
static street body. The output SHA-256 is
`9b9a69dc9b875ccf78116b0b7841e6973accec5e94ac4fff93de920fdb562d8c`.
The host checks the full edition before passing the index to the renderer.
BCA1 starts at byte 231,596,235 and has CRC32C `007d803b`.
The release tests cover owner boundaries, both sides of a bridge,
braking, departure spacing, rejection of pedestrian paths and short
tables, off-camera and depth controls, day and night, zoom from 0.25×
to 32×, and a reverse seek. This is a separate renderer guard. The
shared desktop road and ASCII acceptance checks still apply.
