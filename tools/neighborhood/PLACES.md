# Optional Las Vegas neighborhood groups

Use a fleet returned by home_read. The roster is authoritative. For every enrolled
ID, home_place(f,id) returns the same synthetic home key and VNH1 route as home_stock.
A zero home is unresolved. A positive token groups homes. Without an approved survey
match it equals route + 1. home_place_surveyed(p) identifies a reviewed area.
home_place_cell(p) returns nominal west and south bounds and a side length in
metres for area accounting. A zero extent has no survey location. Never paint at
the center of a cell. Keep caches scoped to the packet edition.

home_parked_place(f,car,ms) asks home_stock_at at the supplied UTC millisecond.
It returns an empty result during a trip, including the off-network portion, for
invalid queries and for unresolved tickets. At the exact return instant the car can
be home again. Use home_place for the usual residence while away. Idle status
cannot authorize a stall, an entrance or a visible parked vehicle.

The optional neighborhood-places.bin accompanies the validated VNH1 packet with
CRC32C b0ae8d96 and its append-only successor 9e27dc99. Only the
unchanged prefix of 496,147 samples on the original 49,942 pairs is
eligible for these 7,219 links. New homes use their stable route keys.
Missing or incompatible data leaves all valid homes on route
tokens. Calls do no I/O after load. The attachment adds no journeys, clock work
per frame, changes to renderer coverage or time-dependent changes in home identity.

## Aggregate source requirements

Use [the reviewed frontage edition](HOUSING.md), the current original block and
a residential building classification from the registered December 26, 2026
[OpenStreetMap survey](../../docs/VALLEYROADS.md). A positive same-side sample
must reference the same Census polygon. Exclude ambiguous competitors and
untyped buildings. Preserve existing representative weights and access scope.
Associate each anchor by its finite street foot. Require both VNH1 home endpoints
within 12 nominal metres of that foot, directly and along the same centerline.
An ambiguous hairpin or discontinuity is held. These are model screens. No
traversable entrance, parking capacity or observed occupancy is implied.

Group by the finest area with at least three distinct supported building centers
on paired blocks. Use 128, 256, 512 or 1024 m cells in the nominal ground frame,
with grid origin (-131072,-131072) m. Coarse and fine support areas may overlap.
One representative receives at most one token. Multiple slots at a single
apartment building never qualify it as three distinct places. The codec expects
already vetted input. Its job is to preserve the groups and check enrollment.
Never include contact information, names, parcel identifiers or building points.
For LA or a subsequent region require a local edition, ledger and roster.

## VHP1 version 1

Eight little-endian 32-bit header words carry the magic VHP1, parent CRC32C,
pair count, roster slot count, row count, selected slot count, selected occupied
milli-weight and policy version. Each 12-byte row contains a key, mask and token,
ordered by key then token. The key is route times 64 plus the zero-based
32-slot word within that route. Low bits address earlier slots. Slots follow
home_stock_sample order, including skipped zero-weight positions. A bit may
appear only once per key. Tokens combine bit 25, the size exponent in bits
22-23, and unsigned north and east indices of 11 bits each. Zero is reserved.
The public patch contains no private attachment.

The decoder checks the parent, size, version, roster alignment, weight, masks
and fixed CRC32C before admitting a file. For this edition 7,219 samples on
4,146 pairs contribute 6,641,253 milli-households. The remaining 488,928
samples retain their route tokens. Check both files together, then check
the unchanged traffic totals with the optional attachment absent.
