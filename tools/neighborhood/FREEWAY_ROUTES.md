# Optional US 95 through traffic

VFR1 is an opt-in index for the two existing regional packets. It adds no
pavement, vehicle route geometry, measured counts, stops or turns. Activate
only for a through-traffic comparison. The former central profile is an
independent estimate of 229,250 bookings per direction per week. Through
traffic accounts for about 45,150 of those. The difference is unallocated
local demand. This mode will look much quieter downtown.

## Offline preparation

Use the original [VFO1](../outer_pack.py) and full [VFC1](FREEWAY_INTERIOR.md).
Geometry (c) OpenStreetMap contributors under ODbL 1.0, Nevada 2026-12-26.
The compiler accepts only the two SHA256-pinned files. It refuses to
overwrite an existing output. No census query or online access is needed.

    python3 -m tools.neighborhood.freeway_routes mountain-traffic.bin freeway-interior.bin freeway-routes.bin
    VFR_INPUTS=. python3 -m unittest tools.neighborhood.test_freeway_routes

Expected 1,216 bytes, payload CRC32C 935250561, SHA256
`90000d6871fb3ded73aa44e45a373f0d1608c98c6544362643b6c95b385df5a7`.
Keep local binaries out of Git. The loader reads the optional file once
beside the two original packets. Missing or incompatible data keeps the
previous traffic. Remove the optional file and reload to revert. The
release check treats an explicitly present invalid index as an error.

## Ownership

| Direction | VFO / VFC / VFO / VFC / VFO | Eastern key | Registered source week | West minus east screen |
|---|---|---:|---:|---:|
| NB | 28120 / 8 / 14567 / 9 / 31724 | 1590450393 | 172 | +2318462 ms |
| SB | 28688 / 10 / 14568 / 11 / 32172 | 1906084957 | 245 | -2321530 ms |

Only these six exterior IDs and four interior records opt in. Raw readers,
other VFC pieces, all exact schedules and the separate street continuations
stay unchanged. PAIRED (4) describes the eastern source. ESTIMATE (8)
describes centre and west. These profiles are not measured through trips.

- The eastern station retains every original booking, slot, phase, control
  and paint. The source week has 177646 NB and 179354 SB bookings. Use
  the existing three-lane divisor on 28120 and two-lane divisor on 32172.
  The two common slots supply only complete original tickets. The third
  NB slot never teleports into another lane.
- The independent [Horizon to College owner](../../src/valleycollege.blood)
  and Exit 20 keep their own NDOT-based timing. VFO1 holds local NB
  [464914,599914) and SB [354304,489159). Full east traffic owns NB before
  and SB after those holds. Through traffic owns the opposite side.
  There is no claim of visible identity through the independent owner.
- The eight VFC contacts share signed ages, ticket, advance, leader
  ordering and grouped brightness. Half-open stencil windows extend
  1800 ms each way for body and lamps. Both sides sample the same outer
  pose and deck there. Native splits ownership by tap. Wide chooses the
  same rounded centre on both sides and preserves the owner's whole
  projected light footprint. Keep covered chords and higher decks.
- Ann and Russell are not new admissions or sinks. A through ticket
  remains in its own slot. Additional local trips require real connector
  allocation, turn authority, downstream capacity and independent counts.

## Time and volume

Eastern age equals local age plus row origin. The local booking anchor
equals the eastern anchor minus that origin. Keep the original eastern
lane count for stamp generation and jitter. The western screen is read
by crossing hour, including driver advance and the adjacent UTC hour.
The quota uses a balanced integer prefix over the two booking ranges.
Its inverse jumps directly to the chosen eastern ordinal. Only selected
leaders enter through following. Zoom grouping runs after following.

The two common NB slots cannot always carry western week 177 at the
requested hour. The compiler bounds capacity over each possible group
phase and civil clock transition. It shifts 182 NB estimated crossings
(0.40 percent) within their original day, by at most two hours. No SB
hour changes. Both directions preserve 45,150 crossings per normal week
and each day's total. During clock changes, use the actual absolute hours.
Tickets booked within a week can cross the western screen in another week.

## Format

All values are little-endian. Sixteen 32-bit header words hold VFR1,
stamp 1798320081, ten rows, length, payload CRC32C, expected VFO1 and VFC1
checksums, profile offset 544, the two eastern College limits and six
zeros. Each 48-byte row identifies the physical record and eastern source,
signed origin and delay, local half-open bounds, eastern key, quota byte
offset, signed local anchor and three possible interior sweep times.
Rows follow the table order above. The trailing two arrays each contain
168 unsigned 16-bit crossing quotas indexed Sunday first in Pacific time.
No vertex data is duplicated. The original fitted path supplies pace,
slot interpolation, cover and deck references.

## Integration checks

Run the VFR1 Blood tests and the prepared projector's `--road-check`
both with and without the optional file. The packet probe checks original
booking vectors, all eight contacts in both time orders, 336 ordinary and
24 DST direction-hours, and an altered payload. Retain the existing raw
VFC checks. Compare native half pans and zoom 320, 384, 512, 624, 944 and
the broad overview in both directions. Check actual light and deck
ownership, the independent College owner, the held chord on piece 9,
and the unchanged non-US 95 routes. Benchmark the broad and native paths
on the host before release. Disabling the index restores the older model.
