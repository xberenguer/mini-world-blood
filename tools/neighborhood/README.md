# Offline valley road census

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
