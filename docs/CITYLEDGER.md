# Rebuilding the Las Vegas arterial survey

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798942500000,1740,1408"><img src="https://xberenguer.github.io/mini-world-blood/gallery/traffic.webp?v=vegas1" alt="Traffic on the approach to the stadium before a game." width="690"></a>

The [city traffic build](CITYTRAFFIC.md) needs the roads inside the old
city, where the regional survey normally leaves a hole. The
[compact extractor](../tools/terrain/city_ledger.py) recovers the streets,
bridge geometry, traffic controls and turn restrictions that VUC1 reads.
The existing city render and admission rules stay in place.

## Reproduce the three inputs

Use the [December 26 Nevada extract](https://download.geofabrik.de/north-america/us/nevada-261226.osm.pbf)
from [Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html).
Retain a verified copy outside Git as dated downloads can expire.
Road data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The extractor checks the replication instant `2026-12-26T21:21:21Z` and
the PBF SHA-256 `9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25`.
Use Python 3.11 or later. The survey pass uses the `osmium` package,
tested with 4.4.0 on Python 3.12.16. Tests and digest checks run without
that dependency. Set `PBF` to the verified file and `LEDGER` to a new
directory in an existing local scratch folder.

```sh
python3 -BS tools/terrain/test_city_ledger.py
python3 -B tools/terrain/city_ledger.py "$PBF" "$LEDGER"
```

The command writes 6,478,929 bytes of compact UTF-8 JSON Lines. Each
row uses the existing projection at 64 units per sample. Keep these
files, the source, counter exports and signed-way audit outside Git.

| File | Records | SHA-256 |
|---|---:|---|
| ways.jsonl | 17,380 | `55aedf970689f9d4aa05173cb94881ec3090829ca25c32db09a44e1c59af22fa` |
| nodes.jsonl | 9,794 | `a9fc6232f44958ae8da49970ccefc3230d0aaf27e6b857c95d77008bbf8bc9da` |
| turns.jsonl | 5,189 | `4a80b480858a354a90e9eacbd9e559e1fbcb5ecfe4476c10232e097429d7a282` |

The compact ways and nodes have their own digests. The statewide turn
list is identical to the older survey. Never mix files from the two
editions. A complete city build also requires the corresponding NDOT
station and FHWA volume inputs.

## What enters the renderer

The extractor reuses the [regional selector](../tools/outer_survey.py)
and checks both full regional streams against their approved digests
before accepting the compact output. A segment envelope touching the
city retains the entire way, including its original node sequence. A
gap in the survey discards that way. The later traffic pass still
applies its 42-sample inset and exclusions.

* A way row holds the ID, area bits, road rank, selected tags and
  ordered triples of node ID, x and y. Area bit 1 marks city contact.
  Bit 2 also marks a crossing into the outer area. The 16,944 named
  arterial and 724 elevated ways overlap by 288 ways.
* A node row holds the ID, x, y and tags. Only tagged valley nodes on
  retained ways are needed. The turn file retains each restriction ID,
  tags and ordered from, via and to members across Nevada.
* An independent full-valley pass produced the same 21,968 candidate
  directional legs in 1,547 chains. These are candidates before counter
  matching. The reviewed NDOT and FHWA replay reproduced the approved
  395,348-byte packet exactly, including 110 directions on 40 roads,
  85 paired counters, 899 signal approaches, 20 stops and 32 yields.

Keep the [packet and audit checks](../tools/terrain/test_city_traffic.py)
after rebuilding. A matching route count alone cannot verify the demand
or directional timing. If an edition expires or any digest fails, leave
this optional layer off until a fresh survey has been checked.
