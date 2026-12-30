# Barcelona beyond the city boundary

<a href="BARCELONA-METRO.md#bcn-esplugues"><img src="gallery/bcn-esplugues.webp" alt="Diagonal continues into the street grid and housing at Esplugues"></a>

The first test area runs west from Camp Nou to Esplugues de Llobregat, across
the municipal boundary into L'Hospitalet. The same survey fills eligible
footprints around the rest of the existing city sheet. A building can have
many parts at different heights. Counts below are parts.

| 450 × 350 m box, east and north in metres | Original | Additional |
|---|---:|---:|
| Camp Nou, −4,240 / −735 | 47 | 0 |
| Boundary, −4,700 / −1,350 | 109 | 1,120 |
| L'Hospitalet, −5,180 / −1,550 | 0 | 1,896 |
| West Diagonal, −6,030 / −270 | 1 | 711 |
| Esplugues, −7,000 / −430 | 0 | 724 |
| Northeast, +4,700 / +5,400 | 0 | 320 |

These checks count intersecting footprints in plan. A rendered frame has
an angled camera, occlusion and a different visible area.

## Geographic sources

Source © [Dirección General del Catastro, Spain](https://www.catastro.hacienda.gob.es/webinspire/index_eng.html),
accessed 30 December 2026. The conversion uses its INSPIRE Buildings and
BuildingParts via the [15 August 2026 GeoParquet snapshot by hsilvosa](https://huggingface.co/datasets/hsilvosa/spanish-cadastre/tree/a2e6b5aaab57d3cc2a48b571d151b2a1ab77c0aa).
This is a transformed, unofficial geographic simulation. Retain the attribution,
access date and [source terms](https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf)
with the distributed data. Survey dates vary within the snapshot. See the
[INSPIRE definitions](https://www.catastro.hacienda.gob.es/webinspire/documentos/Conjuntos%20de%20datos_en.pdf).

The [Volta geographic export](https://github.com/jcllobet/volta/tree/d78d07af602aa2295417fef90162f32a3bea2702/public/data)
supplies the protected original 593 cells. Keep the existing
[terrain and coast credits](BARCELONA-COAST.md). Only numeric geography
enters the conversion. No cadastral references, personal details or artwork
are included in the output.

## What the data supports

The sheet is bounded by E −10,240 to +5,376 m and N −8,192 to +9,472 m.
Use E = 83,641 × (longitude − 2.170) and N = 111,061 × (latitude − 41.387).
All vertices share the original decimetre grid. Candidates must lie entirely
inside the sheet. The importer rejects invalid polygons, positive-area contact
with any original footprint, ruins, unmatched parents, parts below 2 m² and
floor counts outside 1–46. Courtyard interiors remain available. Long rings
can simplify with a 0.5 m tolerance. A sub-decimetre snap restores shared wall
vertices lost to rounding. For remaining overlaps, the higher roof wins, then
the larger area. A 0.1 m setback separates the lower roof where needed.

Heights are estimates based on the registered above-ground floor count and
the [Volta outer-neighborhood convention](https://github.com/jcllobet/volta/blob/d78d07af602aa2295417fef90162f32a3bea2702/tools/build_map.py#L139-L143).
A single storey is 4.5 m. A multi-storey part starts at 5.6 m, plus
3.35 m per upper floor through 1940, decreasing by 4 cm each year to 2.95 m
from 1950. The 416 records with unknown construction year use 3.35 m upper
floors and retain year zero. The maximum modeled height is 88.2 m. Individual
roof elevations, roof materials and occupancy are unverified. Three parts
at E/N −10,137/−4,003, −3,198/−7,915 and −7,674/−5,030 contain a centre
sample classified as inland water on the earlier 8 m grid. Their survey
geometry is retained. Their precise function and surface need local review.

## Rebuilding and checking

Use an external working directory with the verified Volta cells already at
`$ROOT/public/data/cells`. The tested environment used Python 3.12,
NumPy 2.3.5, Shapely 2.2.0 with GEOS 3.14.1 and PyArrow 27.0.0.
Run from the repository root.

```sh
python3 -B tools/bcn_west_source.py "$ROOT/west"
python3 -B tools/bcn_west.py "$ROOT/public/data"
python3 -B tools/test_bcn_west.py "$ROOT/public/data" -v
```

The first step verifies 14 public partitions (587,634,041 bytes transferred)
and keeps 300,602,716 bytes of geographic inputs. The second writes a new
`$ROOT/west/blocks.gz` and refuses to overwrite it. Subsequent map builds use
`bcn_west.west_buildings(data_dir, span)` with the normal tile-owner
callback. Its three additional counts start at index 1 in the existing pack
totals. The consumer needs only the Python standard library. Keep the local
cache, source files and generated maps outside Git.

Two builds on 30 December 2026 reproduced the same 14,536,632 uncompressed
bytes, SHA-256 `8bb9632b07b50d7139e4cd0235c0f0f8bc7f3065bf4493c51259c87dc82c489b`.
The tile bodies use 12,783,888 bytes after removal of temporary owner words.
The full spatial test decodes all 219,093 parts in 1,380 owner tiles,
11,113 inner rings and 1,933,409 vertices. It checks all four sheet edges,
owner bounds and consecutive IDs 131,672–350,764. No new part intersects the
interior of an original or another new part. Run the test with no path to
exercise the seven offline fixtures alone.

| Municipality | Parts | Municipality | Parts |
|---|---:|---|---:|
| L'Hospitalet de Llobregat | 47,747 | Santa Coloma de Gramenet | 32,232 |
| Sant Cugat del Vallès | 30,915 | Badalona | 24,558 |
| Cornellà de Llobregat | 20,026 | Esplugues de Llobregat | 15,669 |
| El Prat de Llobregat | 13,776 | Sant Just Desvern | 9,115 |
| Sant Joan Despí | 8,725 | Sant Adrià de Besòs | 7,591 |
| Sant Feliu de Llobregat | 4,628 | Montcada i Reixac | 2,179 |
| Molins de Rei | 836 | Sant Boi de Llobregat | 689 |
| Cerdanyola del Vallès | 266 | Barcelona | 141 |
