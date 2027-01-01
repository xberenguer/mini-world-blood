# Las Vegas National ground

The optional desktop survey restores strips of playable turf between the tree
belts at [Las Vegas National](https://lasvegasnational.com/course-tour/).
At pan `2252 -1912` look for maintained corridors, patchier grass on the
range and a warmer winter rough. The residential cut-ins, shoreline, wash,
bunkers and cart tracks retain their survey materials.

## Seasonal evidence

The [valley vegetation study](GROWING.md) uses Copernicus Sentinel-2
observations from 2023–26. Its median vegetation index is a measure of
plant activity. The colors in [the growing palette](../src/growing.blood)
are estimates. Monthly anchors interpolate from the 15th in Las Vegas time.

| Survey class | 20 m centers | January | July | September |
| --- | ---: | ---: | ---: | ---: |
| Fairway | 1,290 | 0.763 | 0.758 | 0.674 |
| Rough | 4,524 | 0.499 | 0.661 | 0.628 |

This supports a maintained fairway with a September dip, and a separate
rough that greens in spring and turns tawny in winter. The USGA documents
[dormant warm-season turf in southern Nevada](https://www.usga.org/content/usga/home-page/course-care/green-section-record/60/22/can-dormant-bermudagrass-be-damaged-.html)
and [winter overseeding](https://www.usga.org/content/usga/home-page/articles/2025/12/winter-golf-warm-places.html).
The [club schedule](https://lasvegasnational.com/rates/) listed September
7–23, 2027 for overseeding. That prospective schedule establishes neither
the planted area nor past dates. The [UNLV program manual, p. 30](https://www.unlv.edu/sites/default/files/media/document/2023-08/3-0-UNLV-PGA-Golf-Management-University-Program-Policy-and-Procedure-Manual-Master-Accessible-11-30-22-pdf.pdf#page=30)
identifies a grass practice area. Surface coverage across the range remains
uncertain. No particular grass species, irrigation schedule, annual closure
or conversion is assumed.

Each covered quarter carries a fraction of the maintained cycle. Fairway
fractions are ¾, 1, 1, 1 in increasing order of vegetation strength. Worn
range fractions are 0, ¼, ¼, ½. The balance follows rough. These weights
are estimates. Sparse row entries combine them before shading, with no
seasonal contribution on the remaining soil.

## Offline inputs

Use Python with NumPy, Pillow, pyproj, PyOsmium and Shapely 2. Keep the
source surveys and the generated companion outside the checkout. With
local paths supplied by the caller, run from the project root.

```sh
python -B -m tools.terrain.national.ground "$PBF" "$INPUT" \
  "$SURVEY/north.bin" "$SURVEY/sun.bin" "$SURVEY/canopy.bin" \
  "$OUTPUT/national.bin"
```

* The [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html)
  is dated 2026-12-26 21:21:21 UTC, stamp 1798320081. The pinned SHA-256
  is in [east_mask.py](../tools/terrain/east_mask.py). Geometry ©
  [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0. The [geometry reader](../tools/terrain/national/osm.py)
  follows relation 1823532 and its inner residential parcel. It processes
  11 standalone fairways, six fairway relations, two grass ways on hole 3
  and the driving range.
* The input grid is UTM 11N, EPSG 32611. Its southwest corner is
  (668400, 3998640), northeast (669414, 4000074), with 1,690 columns
  and 2,390 rows at 0.60 m. Use the [NAIP export](../tools/terrain/east_naip.py)
  at that resolution with locked raster IDs 126219, 126216, 126250,
  126247 in that order. The 2024-05-16 USDA mosaic supplies north-up
  `n-rgb.png` and `n-nir.png` for visible and near-infrared measurements.
* For the same grid, use USGS `NV_ClarkCo_2_B22` returns through level 10
  and [sources.relief](../tools/terrain/south_district/sources.py) to
  produce south-up `n-z.npy`. Values are signed little-endian 16-bit
  decimeters above local grade with −1000 for missing returns. The
  [generator](../tools/terrain/national/ground.py) pins all three files by
  length and SHA-256. A changed mosaic or encoding needs a new review.
* Use the neutral MWLN v2 north exposure, its corresponding full SUN1 and
  the CNP1 exclusions. The generator checks exact source materials after
  solar repairs. It protects full native footprints against water, buildings,
  sand, private tracks, parking, bridges, street edges and crown marks.
  Within a 3 × 3 photo window a selected quarter needs a return within
  0.8 m of grade and none above 1.3 m. Outside mapped lawn, rough needs
  vegetation evidence and neighborhood agreement. Where that evidence
  fails, retain the original ground. The image contributes a coarse
  vegetation class only. Brightness and cast shadows never enter the paint.

## NGF1 binary contract

The file is 242,956 bytes. Its SHA-256 is
`21167ea4201ba5ef7ec0243d00948826cade8dfc617f323329bee746cf562f11`.
All integers are little-endian. The 32-byte header uses `<4s5I4h`.

| Offset | Content |
| --- | --- |
| 0 | ASCII `NGF1` |
| 4 | Survey stamp 1798320081 |
| 8, 12, 16 | North, solar and canopy CRC32C values `d8ab8858`, `a3a10ea4`, `380fb3c6` |
| 20 | 30,365 records |
| 24, 26, 28, 30 | Signed world left, top, width and height of 1536, −752, 464, 416 |

Each record consists of two unsigned 32-bit words. A trailing CRC32C
`2bd3551f` covers the header and all records. There is no padding.

| Bits | Meaning |
| --- | --- |
| A 0–23 | Increasing north index k. World x is k modulo 4224 minus 867. World y is k divided by 4224 rounded down minus 1664 |
| A 24–27, 28–31 | Disjoint fairway or range mask and rough mask. Low to high bits follow upper left, upper right, lower left, lower right |
| B 0–23 | Exact prior daylight RGB after SUN1 repairs |
| B 24–28 | Prior lawn way ID modulo 31, or 31 for earth |
| B 29 | Driving range flag applying to the first mask. Requires prior 2 |
| B 30–31 | Vegetation strength from worn through subdued, ordinary or uncertain, to vigorous |

The mask covers 41,874 fairway, 6,265 range and 63,663 rough quarters.
5,002 of the cells are partial. [Registration](../src/nationalload.blood)
checks the complete file, original colors, open receivers and north
coverage before changing any cell. A missing or unmatched companion leaves
the host survey intact. CNP1 exclusions are already in the mask. Disabling
live tree shadows does not remove the grass.

## Rendering and checks

Place `national.bin` beside the desktop survey. Register after growing
rows are built. [Native paint](../src/national.blood) replaces only the
owned daylight samples. It recovers the original earth quarters, averages
vertically then horizontally, grades once and retires the previous seasonal
ink there. The normal daylight and moving shadow passes follow. Night,
lamps, trees, obstacles, travel and the solar grid remain unchanged.

The [wide path](../src/nationalwide.blood) requires the verified
20261228 RGD2 and RGN2 pair with CRCs `6add5dce` and `26c0bb97`.
It applies the difference from that bake to the actual 4× source, retaining
other corrections within the same footprint. It updates on local date
changes and derives 8× and 16× directly from 4× on demand. Existing
bilinear sampling, octave blends and the native page fade remain in place.
Distant views use the existing broad sunlight pass. Individual crown shadows
fade with native detail. A new overview bake or replay needs independent
registration to prevent applying the correction twice. An unregistered
overview keeps its original appearance. This companion targets desktop.

Run Blood tests matching `National`. Inspect winter, summer and September
at the camera above. Check both cold and settled frames at widths 128,
129, 170, 171, 220, 255, 256, 456, 660, 912 and 1320. Compare the mixed
edge at world (1799, −489), rough at (1933, −543), range at (1645, −546),
bare ground at (1876, −503) and protected crown at (1722, −587).
Check moving sunlight, dusk, unchanged darkness and a date rewind.
