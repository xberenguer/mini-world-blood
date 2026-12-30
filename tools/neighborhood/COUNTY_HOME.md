# Remaining Clark County households

This offline tool attaches the complement of the expanded VNH1 sample to
aggregate areas. Keep inputs, packets and reports outside version control.
Use Python 3.11+ and pyshp 2.3.1, with the pinned files listed in
`county_home.PINS`. The compiler reads the road database in immutable mode.
Run from the root with two fresh output filenames.

```sh
python -m unittest tools.neighborhood.test_county_home
python -m tools.neighborhood.county_home \
  --tiger "$TABBLOCK20" --boundaries "$BG" --controls "$CONTROLS" \
  --database "$DATABASE" --weights "$EXPANDED" --ledger "$EXPANDED_BLOCKS" \
  --routes "$REVIEW/routes.tsv" --blocks "$REVIEW/blocks.tsv" \
  --trips "$REVIEW/neighborhood-trips.bin" --output "$OUTPUT" --report "$REPORT"
```

Use the [expanded housing ledger and weights](HOUSING.md) and matching
[VNH1 review](README.md), including the road data credited to
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
Use the complete Nevada TIGER/Line 2026 TABBLOCK20 ZIP. A reviewed November
replacement, addition or retirement supersedes its original block once.
Every other block keeps HOUSING20, including blocks outside the road ledger.
These counts describe inventory only.

The boundary input is the Clark County subset of the [2024 Nevada block
groups](https://www2.census.gov/geo/tiger/TIGER2024/BG/tl_2024_32_bg.zip)
in the reviewed fleet24-bg.geojson.gz. The first 12 digits of the block
code identify the group. Check the block interior point against this older
polygon. Hold a disagreement at group level. The control input is the
aggregate fleet-controls.tsv, with [2024 ACS five-year estimates](https://www.census.gov/programs-surveys/acs/data/summary-file.2024.html)
at block group level and the [2025 one-year county denominator](../../docs/HOUSEHOLDS.md).
B25002 supplies occupied households, B25044 vehicle availability, B08301
workers and B25008 population in housing. The tool uses point estimates.
Small-area sampling error and survey vintages limit local accuracy.

## Allocation

1. Replay enrollment including car-free families, both reserved ranges and
   the minimum sample per route. Deduct one index per sample irrespective of
   the trip weight. Reconstruct both sides of every positive housing chord,
   checking the accepted frontage denominator, all micro-unit weights and
   the route directory. Split each route debit in proportion to its original
   block contributions to millionths of a sample. Only aggregate deductions
   are used. No existing route, survey link, home or vehicle ID changes.
2. For each block group, compute its share of the county target from
   estimated occupied households, then subtract its sample debit. Distribute
   only the remaining ranks across positive deficits by largest remainder,
   breaking ties in ascending key order. Overfilled groups get no additions.
   Repeat within each group using housing units by cell, then by block
   within that cell. Aggregate to one row per group, cell and support class.
   Occupied shares guide the distribution. Existing overages stay in place.
   The report records the excess and the remaining uncertainty.
3. Use a 512 m HomePlace-format cell around the TIGER interior point only
   for accepted valley blocks with all four cell corners inside the map.
   Streetless means no accepted residential frontage in this edition.
   Partial blocks, outside areas, ambiguous or sparse geography and unsafe
   cells retain a group with zero token. The report separates these holds.
   Never project a parked car at the center, snap to a road or convert
   this area hint into a VHP1 surveyed link. No access or stall is implied.

## VCH1 contract

Little endian. Header `<4s7I>` is magic VCH1, version 1, parent VNH1
CRC32C 0x9e27dc99, 498942 enrolled, 394436 additional, group count, mapped
rank count and CRC32C of all bytes after the 32-byte header. Require this
parent, exact length and reviewed checksum. Reject the older VNH1 prefix.

Rows `<II4H>` are exclusive cumulative end, area token, anonymous one-based
block group in sorted control order, flags, households with a vehicle per
1000 occupied households and resident workers per 1000 occupied households.
Bit 1 means mapped, bit 2 means no accepted frontage and bit 4 means county
rates because local worker and housing universes were incompatible. Check
the mapped bit even when frontage exists. A zero token is always off-map.
These rates are contextual estimates. Workers can exceed 1000 and may
include group quarters. Availability does not establish vehicle ownership.

For existing household index k in [190000,190064), use i = k - 190000.
For k in [499006,893378), use i = k - 498942. This includes Meadows and
Sphere. All other valid indices use VNH1. Reject i outside [0,394436).
Compute p = (4051*i + 7321) % 394436 and binary search for the first end
strictly greater than p. The multiplier is coprime to the rank count.
Row number from one is the edition-local synthetic group. Subtract the
previous end (initially zero) for its zero-based slot. Keep k as identity.

## Optional offline frontage review

Use the same nine pinned inputs above, each as a Path in the dictionary
accepted by county_home.compile_groups. Pass the exact existing VCH1
file separately. A mismatch fails the review. No file is written.

```python
from tools.neighborhood.county_anchor import review

groups = review(paths, county_home_path)
```

Each result proposes a tuple of household indices (households) on
an unused VNH1 road block. Census block, group ordinal, area token and
millionths of a housing unit describe the support. Run the existing
county tests and tools.neighborhood.test_county_anchor together.

Within a mapped row with frontage, order Census blocks by code. Use
the existing residual for each and the same deficit apportionment over
zero-use road blocks and all other frontage combined. Existing VNH1
samples debit the latter. Put that share first, then road blocks by ID.
Use the registered permutation to map each index to its row slot.
Skip Meadows, Sphere and frontage below one unit without moving their
shares. Even held roads consume their share before travel is considered.

The subdivision is a model. The packet identifies an aggregate area.
No output locates an occupied property, assigns a driver, permits a
turn or licenses entry. Require separate road, address, ownership,
booking and stop evidence. Keep all resulting rows private.
