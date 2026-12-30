# Interior motorway continuations

Offline geometry only. The compiler uses the [verified Nevada Q64 census](README.md) and the original mountain-traffic.bin from [the regional roster](../outer_pack.py). Geometry (c) OpenStreetMap contributors under [ODbL 1.0](https://www.openstreetmap.org/copyright), Nevada 2026-12-26. The checked database and packet digests live in verify.py and owner_packs.py. No website, traffic counts or private directories are required to regenerate from these inputs.

Run from the source root with an unused output path.

    python -m unittest tools.neighborhood.test_freeway_interior
    python -m tools.neighborhood.freeway_interior valley.sqlite mountain-traffic.bin interior.bin
    python -m tools.neighborhood.freeway_interior valley.sqlite mountain-traffic.bin east.bin --east-only

| Edition | Bytes | Records | Knots | SHA-256 |
|---|---:|---:|---:|---|
| East only | 4324 | 2 | 179 | 211c97cecc95822417b8cd7e21a3302c63a5f0735d4ecd496ce64c3e0042e8ba |
| Full | 77444 | 12 | 1675 | 5fcb67d9983e29d24202d950702aa824480684de45917369d0528303a815af3a |

Use one edition. The first two records follow I-215 from the east clip to the [airport owner](../../src/beltmap.blood) and back. Other CC 215 pieces stop at the existing Valley View and [Cliff Shadows](../../src/cliff215map.blood) ends. The four signed US 95 pieces cover the concurrent I-11 corridor once. Select motorway ways by shared directed node and shield. Exclude the separate Henderson feeder, airport branches, held cuts, ramps and exterior excursions. Match each unheld VFO contact to its actual directed Q64 edge. Keep original fitted knots and intervals inside the clip through the common source node. New intervals use original vertices and outer_pack.pace at the surveyed 65 mph limit rounded to 29.1 m/s, with bend limits. These are modeled free-running ages.

## VFC1 reader

All offsets are bytes, little endian. Header has 24 u32 words. In order they hold VFC1, stamp 1798320081, record count, total bytes, CRC32C of data after byte 95, point count, absolute layout table start, layout count, required VFO1 payload checksum 56831826, fourteen zeros and the [finite deck](../../src/rimdecks.blood) trailer byte count.

Each 48-byte directory entry starts at 96+48*i. At +0 are four signed i32 padded culling bounds. At +16 read u32 first point address, +20 u32 peer end age, +24 u32 source route index, +28 u32 source key, +32 **signed i32** age at start, +36 u32 duration, +40 u16 point count, +42 u16 peer route or 65535, +44 u8 source stream count, +45 u8 rank, +46 u16 port bits (1 at start, 2 at end).

Points are the [VFO1](../../src/rimroutes.blood) 16-byte Q64 format with local milliseconds at +8, layout index at +12 and the existing deck code at +14. Covered chords use low bit 1. Reuse the same lane easing with this file's layout table base. Each layout contains eight i16 values. Fields 0-3 are model offsets in decimetres to travel-right. Fields 4-5 are reserved. Field 6 carries review bits for placement transition (1), minor work or widening (2), inconsistent turn counts (4), overlong HOV annotation (8) and a future junction at this knot (16). Field 7 is the supported position count when narrower than the larger of the two port stream counts, otherwise zero. Never interpret padded positions as extra lanes. No lane changes are authorized by these offsets.

## Clock and ownership checks

Read the existing VFO1 key, anchor, week and [ticket motion](../../src/rimclock.blood). Local time equals signed source age minus the start age, valid in [0,duration). The peer age equals local time plus its end age minus duration. Preserve the original pose across the cut, including lateral interpolation from neighboring exterior knots. Use complementary ownership at each sample. Keep the original trip through the exterior when a route re-enters. Do not clamp at the old terminal, fade a continuing trip there, or generate a second roster.

- 31681 west starts at age 68607 and passes its former terminal at 92046. 31683 east starts at -168933 and passes its original start at 0 before the east cut at 23570. Preserve the [airport cover](../../src/beltcover.blood) and its existing traffic independently.
- 31680 and 31688 retain their full original crossing intervals. 34868 and 31682 each retain one exterior excursion between separated city pieces.
- On US 95 use 14567 and 14568 to preserve the northern excursion. Opposite ports can have unrelated VFO keys and different counts. The two ages are alternative coordinate systems for the same geometry. Joining unrelated bookings, deciding merges and allocating demand require a separate runtime policy.
- Do not infer closures or lane access from geometry. At west CC 215 two construction junctions trigger the census passage check, northbound local 471438 and southbound 136491 ms. Those specific nodes are marked for review. Other unreviewed passage or restriction changes stop compilation.
