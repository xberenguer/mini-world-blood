# Measured heights north of Downtown

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798390800000,-2500000,12500000,4500"><img src="../gallery/la-glendale.webp" alt="Morning light falls on low-rise blocks in Glendale" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,12500000,11500000,4410"><img src="../gallery/la-pasadena.webp" alt="Short walls in Pasadena and the gaps between houses" width="100%"></a>

The expanded `la-basin-repairs.bin` keeps the [initial 204 outlines](BASINREPAIRS.md) verbatim, adds **9,383 surveyed footprints** and gives **2,607 previously flat roofs** a measured height. The 11,990 additions and corrections cover 3,322,334.5 m². Of these, 10,062 have an area of 60–350 m² with axis-aligned box sides between 5 and 36 m. Size alone cannot establish residential use. Their new wall and roof finishes are illustrative unless the earlier layer already carried a color sample.

## Dated sources

The [County terms and USGS credits](BUILDINGS.md#dated-sources-and-permission), [regional sources](BASINBUILDINGS.md#sources) and [street survey credits](../../tools/terrain/LA_REGIONAL_ROADS.md) apply. The source is County of Los Angeles, LARIAC, Pictometry and EagleView, [Countywide Building Outlines 2020](https://www.arcgis.com/home/item.html?id=e6a1e375e12a4fe6849d896a26ec028a). The matching records are dated 1992 (4,793), 2003 (984) and 2008 (6,213). [USGS 3DEP CA_LosAngeles_1_B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) supplies public elevation observations from winter 2023–24. The runtime file carries numerical geometry, height and the existing color estimates. It contains no imagery, addresses or source identifiers.

## Coverage and refusals

Of 11,719 flat LAH1 bodies, 11,714 had no measured County height. Five had a published height previously withheld by the high-rise audit, which remains in force. The other 100,374 candidates had usable outlines but neither a usable color nor height in LAH1. Blank blocks can therefore contain actual buildings.

The guard excludes 5,765 candidates touching an earlier survey or conflicting with a neighboring existing floor. For a previously flat outline, the matching LAH1 body must occur exactly once. Party walls with zero shared area are allowed among new buildings. Positive overlap rejects both, removing 775 more candidates. The regional through-street check rejects 136 records, including earlier exclusions. It uses the [same inset](BASINREPAIRS.md#reproduction-and-independent-checks) as the first edition. This leaves 11,663 flat and 93,758 absent records to measure.

| Local window from City Hall in km | New bodies | Raised flats | Total |
| --- | ---: | ---: | ---: |
| Glendale vicinity, east −6.5 to 4.5, north 6.5 to 20 | 5,260 | 1,190 | 6,450 |
| Pasadena vicinity, east 4.7 to 18, north 6 to 22 | 3,935 | 1,394 | 5,329 |
| Elsewhere | 188 | 23 | 211 |

These reporting rectangles describe the survey clusters and extend outside city boundaries. The original 100,374 omissions still include 90,991 unresolved outlines. Of the original 11,719 flat observations, 9,112 stay flat. The largest remaining causes were insufficient interior observations (47,321), uneven ground (11,482), irregular roof heights (10,742), low returns (9,729), open ground (5,343) and unavailable lidar windows (3,953). Two additional measurements exceeded the culling rank of the existing outline and were withheld.

## Measurement and independent checks

The [estimator](../../tools/terrain/la_north_lidar.py) searches the 225 registered regional depth-9 nodes plus [608 more](../../tools/terrain/la_north_lidar.txt), 218,138,085 additional bytes. Ground uses class 2 points outside the footprint, with at least 12 inliers in a plane supported on three or more sides. Roof observations use unclassified or building returns at least 0.85 m inside the registered boundary, covering both horizontal axes. At least ten distinct square metres are required. Reject roofs with too much ground, irregular dispersion or inconsistent position groups. Compare the two groups' medians to 1 m and 90th percentiles to 1.35 m. A single height uses the measured 90th percentile above the fitted ground at the centre. No height is supplied by a neighboring building.

A [separate check](../../tools/terrain/check_la_north.py) uses [30 depth-8 nodes](../../tools/terrain/la_north_checks.txt) withheld from the build, 11,160,332 bytes. It refits ground independently and requires at least six deep interior returns. The 1,200 comparable buildings had 12,599 such returns. Absolute height difference had median 0.298 m and mean 0.520 m. Agreement was within 1 m for 1,039 buildings, within 2 m for 1,171 and within 3 m for 1,185. Five coarse checks had median interior readings below 2 m. Coverage is selective and both sets come from the same flight survey. Ambiguous vegetation, uneven ground, roof pitch and changes since the older footprint survey remain possible.

## Reproduction

Use the [initial repair recipe](BASINREPAIRS.md#reproduction-and-independent-checks) first. Keep its raw output as `$initial`. Use fresh, separate `$north` and `$out` directories outside the checkout. The two explicit download flags can be omitted with verified inputs already present.

```sh
export PROJ_NETWORK=OFF
python3 -B -m unittest tools.terrain.test_la_basin tools.terrain.test_la_orange tools.terrain.test_la_repairs tools.terrain.test_la_north
python3 -B tools/terrain/la_north_lidar.py "$county" "$north" --download
python3 -B tools/terrain/la_north_buildings.py "$county" "$north" "$atlas" "$initial" "$out"
python3 -B tools/terrain/check_la_basin.py "$out/la-basin-repairs.bin.gz" --north
python3 -B tools/terrain/check_la_north.py "$out/la-basin-repairs.bin" "$county" "$north" "$atlas" "$initial" --download-checks
```

## Wire data and rendering

The [packer](../../tools/terrain/la_north_buildings.py) keeps the LAP1 header and sparse directory. It contains 9,587 outlines across 1,386 occupied tiles. Only the initial 204 carry observed color. The remaining records require a measured height. The LAU1 table begins at byte 374,066. Each of its 2,607 sorted six-byte records stores an unsigned 32-bit LAH1 byte address with bit 31 selecting the ring, then an unsigned 16-bit decimetre height. The last 24 bytes contain `LAU1` and five little-endian 32-bit words for core CRC32C, ring CRC32C, table offset, count and peak height in decimetres. The raw file is 389,732 bytes with CRC32C `96322b85`. Gzip size is 274,342 bytes. The [standalone verifier](../../tools/terrain/check_la_basin.py) pins both SHA-256 values.

Only an exact match to a flat address can change its visible height. The original LAH1 files remain immutable. Before discarding off-screen tiles, the [shared renderer](../../src/labasinbuildings.blood) combines the old tile peak with a conservative 26.1 m bound from the LAU1 table. The same heights drive walls, roofs, contact shading and projected shadows.

All 17 paired native views passed the 5×7 printable-cell check. At zoom 4.5, the view centred at (−2,500, 12,500) m gained 97,028 occupied samples and (12,500, 11,500) m gained 55,263 at times 1798488000000 and 1798516800000 ms. The City Hall, Orange County, Santa Monica, western Downtown and zoom 0.010 controls retained their original hashes.
