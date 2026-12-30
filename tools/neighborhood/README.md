# Offline valley road census

## Reproduce the optional desktop trips

Use the owner ledger from [the ownership review](OWNERSHIP.md) and the
expanded November edition from [the housing review](HOUSING.md). Keep the
database, ledgers, station data and generated geometry outside the checkout.
From the root, run the following with the prepared paths and a fresh output
directory.

```sh
python -m unittest discover -t . -s tools/neighborhood
python -m tools.neighborhood.compile_routes "$OUTPUT" "$OWNERS" "$HOUSING" "$REVIEW"
```

Only the reviewed `neighborhood-trips.bin` goes beside a prepared desktop
projector. The compiler checks the input hashes and the complete result.
The Blood loader checks the 47,032,504-byte VNH1 layout and CRC32C 9e27dc99.
It also accepts the reviewed parent (46,854,660 bytes, CRC32C b0ae8d96).
The first 49,942 pairs retain their geometry, IDs, housing weights and clocks.
The 274 additional pairs start behind a reviewed residential checkpoint.
Resident access cannot be used to route unrelated through traffic.
A missing pack leaves the pre-existing layers available. Check the load
message and run `--neighborhood-check` to require the new layer.

Each signed block in `routes.tsv` identifies a row of `blocks.tsv`. The
sign selects source direction. Count a block once across both legs.
`excluded.tsv` and `report.json` explain the holds. Read the two totals
separately. A block without a home departure can still carry another
household's car. For example, 3,697 proposed origins lacked paired access.
3,413 of those blocks remain completely unused.

This edition estimates 448,508 occupied homes on the released paths.
Fractional units weight representative families. A minimum sampling pool on
very short blocks does not guarantee a booking. Driver IDs link the local
exit and return. Outside that boundary the destination and duration remain
estimates. Do not sum these driver samples with registrations, other route
owners or the number of parked vehicles.

The [2025 ACS B08132](https://data.census.gov/table/ACSDT1Y2025.B08132)
Clark County solo-driver departure bins shape a modeled work schedule.
Days off, part-time shifts, visits, errands and home stays are estimates.
The [Southern Nevada household survey](https://www.rtcsnv.com/projects-initiatives/wp-content/uploads/sites/4/2026/02/2023-Southern-Nevada-Household-Travel-Survey-Final-Document.pdf)
and [RTC model](https://www.rtcsnv.com/projects-initiatives/wp-content/uploads/sites/4/2021/06/Appendix-E-Travel-Demand-Model-Methodology-and-Air-Quality-Conformity-Analysis.pdf)
inform a rough weekday check. Multiplying 7.63 trips per household by a
0.624 driver share and a 0.6446 home-end share, then dividing by two legs,
gives 1.53 round trips per occupied household. Combining different survey
years introduces uncertainty. Neither this check nor a daily counter gives
the number of moving cars at a particular minute.

## District directions

The [district compiler](district.py) uses the dated valley census, a
prepared city-traffic.bin and the sibling mountain-traffic.bin. Keep the
review files private. Run from the source root.

```sh
python -m tools.neighborhood.district "$OUTPUT" "$DATA/city-traffic.bin" "$REVIEW"
```

The loader expects the approved district.bin under the name
district-traffic.bin. Verify SHA-256
`3909626a204ccb634daabd8177196a49866df28e97902e09915ceea244d430f2`.
The Dec 26, 2026 OpenStreetMap edition supplies the street geometry.
The [boundary review](district_links.py) excludes other owners, holds
unresolved ends and permits only reviewed continuations. The released
1,059 directional schedules cover 1,592 km counting directions separately.
The 168-hour estimates borrow nearby same-class profiles from the 110
city directions. No live or individual household data enter the profiles.
Inspect both sides of the joins. Shared endpoints do not yet guarantee
one car can traverse two independently scheduled roads.

## Prepare the database

Requires Python 3.11 or newer, pyosmium with FileProcessor and ThreadPool support, and SQLite with JSON functions. Run from the repository root. Select the pinned Nevada extract and a new SQLite path in an existing directory on a filesystem supporting hard links.

```sh
python -m unittest tools.neighborhood.test_census
python -m tools.neighborhood.census --osm "$OSM" --output "$OUTPUT"
python -m tools.neighborhood.verify "$OUTPUT"
```

The input pin comes from `tools.valley_roads.SHA`. The expected replication timestamp is 2026-12-26T21:21:21Z. The importer uses one pyosmium parsing worker. It checks the edition, retains ordered references, builds indexes after ingest, validates the temporary database and links it at the selected destination. An existing destination is never replaced. Keep the database outside the repository. The tables contain original OSM IDs, tags and geometry. © OpenStreetMap contributors, ODbL 1.0.

## Deterministic verification

Run the last command alone on an existing database. It opens the file read-only, checks structure and topology and compares a logical SHA-256 with the measured reference below. The check does not read the PBF.

```text
b38278fb107b63fc88477a76cc2daa42198641352b54664448ec635ac7644b60
```

The digest starts with the schema version. It covers meta, ways, nodes, way_nodes, turns and passage in that order. Each table name precedes compact UTF-8 JSON arrays in primary-key order, separated by line feeds. The three metre fields are rounded to integer millimetres for hashing. Only the SQLite and pyosmium version metadata are omitted. Original Q64 integers, tag JSON and relation order are exact. SQLite page layout may vary.

Reference totals are 273,468 retained ways, 1,594,510 nodes, 2,023,017 ordered references and 4,371 restrictions. Of these, 51,682 residential ways contribute 9,111.56 km inside the valley, including 3,645.82 km in the original city. These count source ways and centreline lengths. A road split across multiple IDs contributes multiple ways.

## Reading the source

- `ways` holds complete touching ways. Mask bits 1 and 2 mark original city contact and valley coverage outside it. Geometry uses the closed bounds in valley_streets and valley_roads. There is no inset or central omission. The length fields are full, valley-clipped and city-clipped nominal ground metres respectively. Inner lengths are included in valley lengths.
- `vertices` joins `way_nodes` to `nodes`. Read each way ordered by zero-based `seq`. Use `node_id` for shared topology. Coordinates are integer Q64 projected samples. Whole tails across the boundary remain in source order. `tagged_nodes` includes the selected road control and access tags plus independent in-frame points. Do not connect a nearby sign by distance.
- Rank 1 covers residential, service, unclassified and living streets. Rank 2–7 follows valley_roads. Rank 0 retains separate context, including tracks, paths and inactive highway classes. Direction bits 1 and 2 mean increasing and decreasing source order for the reported access scope. Zero means held. Check access and the original tags even if directions are nonzero. An ordinary class default does not prove public access.
- The original access column preserves the mode-specific classification of this survey. **Check `rules.resident_evidence(tags)` separately on both nodes and ways.** The subtag `private=residents` can appear even without `access=private`. It describes intended use. It cannot override a motor ban, locked gate, time restriction or other constraint. Neither private status nor a keypad establishes actual passage. Always inspect `passage` and raw tags at intermediate nodes.
- `turns.members` is ordered JSON of `[role,type,id]` triples. Retain via-way chains, exceptions and conditional restrictions. Validate that each via belongs to the actual path before applying it. Hold ambiguous or detached references. The census preserves source inconsistencies and supplies no travel demand, timing, route or authorization.

## Downtown I-15

With the pinned offline Q64 road census, run from the repository root

```sh
python3 -m tools.neighborhood.north_freeway valley.sqlite i15-north.bin
python3 -m unittest tools.neighborhood.test_north_freeway
```

The optional desktop VFI1 companion has six lanes, 10,174 knots and
171,132 bytes. Check SHA-256
`1465bd9aac0ab655d2488fdd69c6e16c95875becee72e4233747bde853e05284`
before staging it beside the matched survey. The compiler records
deck groups along the paths. Each new split is interpolated on the
existing chord to avoid a sudden heading change at a bridge.
Coordinates derive from © OpenStreetMap contributors under ODbL 1.0.
The private build inputs and binary are excluded from source control.
See [the replay and coverage limits](../../docs/ROADCHECKS.md#downtown-i-15).
