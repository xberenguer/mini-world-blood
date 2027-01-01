# Las Vegas road deck cover

RDK1 is an optional set of references from moving vehicles to the finite
road strokes above them. At North 5th Street over I‑15 the extra valley
fleet had no cover. Two regional masks stopped at OSM way splits. The
upper traffic is valid and the lanes below still run on their normal clocks.

## Registration

Place **road-decks.bin** beside **mountain-traffic.bin**. Call
`road_decks_install(mut city)` once after `ridge_load()` and `home_read()`.
The loader uses a bounded regular file read, the exact header, CRC32C
and an ordered directory with validated group references and stroke limits.
A missing or rejected file leaves the existing traffic masks in use.

| Edition | Value |
| --- | --- |
| Survey | Nevada OSM 2026-12-26 21:21:21 UTC, stamp 1798320081 |
| Size | 262108 bytes |
| CRC32C after the 64-byte header | 0xb48f27c3 |
| SHA-256 | ba3fbb5449111a653a87c7cb57d3e00e3f305c28b08eec9068334d374a0a010a |

The seven input SHA-256 pins are in `tools/terrain/roaddecks/roads.py`.
The host verifies the original VRD1, expanded VST1 and VFO1 editions.
VLF1 uses its existing full-file check. VUC1, VUD1 and VFC1 retain
their individual loaders and edition checks. Re-register and recheck the
offsets whenever a source edition changes. Keep the generated data outside Git.

Use Python with NumPy, Shapely 2 and google-crc32c. The first command
requires a new output file. The second reads the finished file and the
traffic parents without running the game.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B tools/terrain/roaddecks/generate.py "$MAPS" "$QA/road-decks.bin"
python -B tools/terrain/roaddecks/verify.py "$MAPS" "$QA/road-decks.bin"
```

## Which surface wins

The offline survey intersects the two painted road grids in signed Q64
coordinates. It requires a higher bridge, a transverse interior crossing,
a lower chord aligned to the lower road and an intersection of a physical
lane with the upper span. Metric distances use the valley projection.
Connected pieces must share an exact endpoint, rank, level and compatible
heading. At a merge, each arm can lead into the shared span. Looking back
from the shared span includes the touching ends of both arms for coverage
only. The search never chooses an outgoing fork for a vehicle.

At North 5th, ways 98840589 and 600703084 have 11.5 m painted widths.
Ways 1037054871 and 1037054870 widen to 15 and 22 m. Each retains its
own finite caps. The eight freeway lanes have 4.99 to 9.49 m of travel
between footprints. The readback tests these openings and excludes
cover on the seven upper VLF1 runs and two upper VFO1 routes.

Every active key is the byte offset of the lower segment's first knot.
Include adjacent chords within lamp and shadow reach, including a VLF1
run boundary only for the same lane at the identical endpoint. The search
margin does not widen the rendered stroke. Union the original group with
the added strokes. A missing key preserves the original group.

| Directory | Changed chords | Largest group |
| --- | ---: | ---: |
| VLF1 | 4154 | 35 |
| VFO1 | 97 | 35 |
| VUD1, VUC1, VFC1 | 111, 25, 30 | 54 |

The 16 little-endian header words contain magic, survey, size, payload
CRC32C, seven parent checksums, three section offsets, end and page size.
Each section starts with a 96-byte header. Its first four words give the
aligned base, page count, key count and pair offset. Word 23 gives the
VFO1-compatible trailer length. An 8192-byte address page selects a
range of sorted u16 offset and u16 group pairs via u16 prefix counts.
The city section adds 0, 2097152 or 3145728 to VUD1, VUC1 or VFC1
offsets respectively. VFR uses the source of its actual pose on either
side of a handoff. No map scan or new booking pass runs per frame.

Native vehicles, running lights, beacons and solar contact shadows use
the existing per-sample finite distance and 1.5 m exterior fade. Half
pans retain the signed receiver stencil. Wide views clip only the current
car's taps, scaling opacity and premultiplied light together before
composition. A hidden centre cannot contribute a distant lamp. As the
axles merge at scales 336 through 576, the receiver weight approaches
the continuous source weight. A displaced shadow also checks its own
solar position. There is no new light source, cast direction or timing.

## Checks and limits

The offline screen found 1372 unambiguous higher/lower road pairs.
Across 4948 lane contacts in the five supplemented fleets, a geometric
replay reduced 22247 exposed core and 52771 possible halo observations
to zero. Cells may repeat across lanes. These are geometric observations,
independent of how many tickets are present at an instant. VFI1 had no
observed gaps and retains its groups. No matched VNH1 leg needed cover.

For the final ASCII check use the ordinary 128 camera (−3296, −5272),
UTC milliseconds 1798753031000 and 1798796211000. At night inspect the
lower VLF1 headlamp at (−884, −2103). Also check VFO1 at (−885, −2106)
and (−869, −2090). Repeat with the file absent, half pans both ways,
dusk, a moving camera and scales 160, 224, 384, 576 and 768. Watch both
ends, upper traffic, the median and the moving shadow. Check a cold zoom,
a reversal and a stationary hold. The geometry check cannot verify frame
timing or final glyphs.

| Other regression site | Native camera | What to watch |
| --- | --- | --- |
| Pabco Road over I‑15 | 11, −17517 | VST1 upper pavement, previously zero VFO1 group |
| Azure Drive | −13535, −3655 | City continuation, both approaches |
| West Craig Road | −10828, −2795 | VFR interior on VFC1 piece 10 |
| Beltway ramp merge | 2846, 2516 | Lower lane reaches both finite arm ends |
| North Gibson Road | 12408, −1040 | Adjacent unflagged chord |
| Saint Rose Parkway | 8990, 7092 | Multiple levels of road cover |

Five shallow pairs, shared endpoints without a proven interior crossing,
rail and foot decks, and separately illustrated traffic remain outside
the match. A city road reference cannot establish every detail of the
underlying city artwork. Los Angeles has separate road and movement
registrations. RDK1 is Vegas-only. Reuse the finite receiving rule there
only after verifying local grade, lane and source ownership.

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. Widths describe the registered game pavement.
