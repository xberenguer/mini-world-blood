# Barcelona to Sabadell, Terrassa and Mataró

<a href="BARCELONA-METRO.md#bcn-mataro"><img src="gallery/bcn-mataro.webp" alt="Closely spaced roofs and streets in central Mataró"></a>

The metropolitan layer carries whole building parts across the edges of the
[original and western surveys](BARCELONA-WEST.md). It uses 256 m ownership
tiles on the same geographic grid. The outer rectangle is 53.248 × 46.080 km
and reaches E −20,480 to +32,768 m, N −15,360 to +30,720 m. The coverage
checks below use 450 × 350 m rectangles. They count overlapping bounding
boxes of added parts. They do not measure the number visible from a camera.

| Municipality | Parts in the extension | Test centre E/N in metres | Parts in test box |
|---|---:|---:|---:|
| Mataró | 40,196 | +22,671 / +17,202 | 2,120 |
| Sabadell | 120,748 | −5,437 / +17,957 | 2,437 |
| Terrassa | 97,020 | −12,956 / +19,660 | 1,747 |
| Granollers | 25,735 | +9,859 / +24,416 | 1,895 |

The 1,083,362 additions cover parts of 99 municipalities. With the two
inner layers the survey holds 1,434,127 parts, 1,497,258 rings and 11,512,860
vertices. Several parts at different heights can form a single building.
Height comes from the same above-ground floor count and construction-year
model used by the western survey. Of the additions, 1,081,158 have a known
year and the highest modeled part is 82.3 m. No surveyed roof elevations,
street traffic or building occupancy are implied.

## Edge checks

A roof belongs to the tile containing its bounding-box midpoint. A vertex
can fall outside that tile. The local index must use the actual envelopes
when culling. West, south, east and north overhangs reach 319.6, 205.3,
452.9 and 171.8 m respectively. There are 608 complete parts across the old
boundary and 149 across the outside edge. The largest excursion outside the
rectangle is 18.9 m to the north.

| Inner border | Crossing parts | Inspect near E/N in metres |
|---|---:|---:|
| West | 206 | −10,240 / −750 |
| South | 21 | −8,450 / −8,192 |
| East | 202 | +5,376 / +7,250 |
| North | 179 | −7,150 / +9,472 |

Every accepted polygon has a valid footprint of at least 2 m². The old
volumes keep priority at the joins. The converter leaves out wholly inner
parts, registered ruins, invalid geometry, missing parent joins and unusable
floor counts. Edge-by-edge reconstruction checks every part for positive
area overlap with its neighbors and checks crossing outlines against both
earlier layers. A single complex outline exceeded the runtime ring or vertex
budget. The geographic inputs describe administrative records from different
dates. They cannot establish current construction status or exact facades.

## Source and reproducibility

Source © [Dirección General del Catastro, Spain](https://www.catastro.hacienda.gob.es/webinspire/index_eng.html),
accessed 30 December 2026, via the [15 August 2026 GeoParquet conversion by
hsilvosa](https://huggingface.co/datasets/hsilvosa/spanish-cadastre/tree/a2e6b5aaab57d3cc2a48b571d151b2a1ab77c0aa).
This is an unofficial transformation. Keep the credit, access date and
[terms of use](https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf)
with the distributed data. Keep the original [city survey credits](BARCELONA-COAST.md).
The tile layer contains only geographic and numeric attributes. The original
source files, join keys, caches and maps stay outside the repository.

Start with a complete [western build](BARCELONA-WEST.md) in an external
directory. Use the same Python, NumPy, Shapely, GEOS and PyArrow versions.
The original 10 part files are reused. The source step gets one additional
part file and reduces four verified parent partitions one at a time. It
keeps about 40 MiB of extra source data. After that step everything runs
offline.

```sh
python3 -B tools/bcn_metro_source.py "$ROOT/west"
python3 -B tools/bcn_metro.py "$ROOT/public/data"
python3 -B tools/test_bcn_metro.py "$ROOT/public/data" -v
```

Conversion stages geographic data in 512 m strips. Neighbor overlap is
checked across strips and beyond each tile before the temporary files are
discarded. On 30 December 2026 the temporary strips occupied 181,539,483
bytes. The converter writes a new `$ROOT/west/metro/blocks.gz`. Its checksum
covers 66,831,123 uncompressed bytes including temporary owner coordinates.
SHA-256 is `630283e9b8fd54178a0867c990e4b9c1d311a9dc8ec2dcac1a0d6d469a952a69`.

Use `bcn_metro.metro_buildings(data_dir, span)` once after the western
callback. Accumulate the three returned counts in slots 1–3. It streams
the checked bodies into 11,747 owner tiles using only the Python standard
library. The final bodies occupy 58,164,227 bytes with consecutive identifiers
400,000–1,483,361. Use the registered city pack builder to assemble the
other layers. The local gzip file is an intermediate input.

The independent 30 December 2026 audit passed all six fixture and survey
checks. Two conversions yielded the same uncompressed digest. A full offline
conversion on the test Mac took 85.6 seconds and the standalone tile callback
took 3.2 seconds. These timings cover one-time preparation only.
