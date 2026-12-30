# Earth shore coverage

`tools/world_shore.py` prepares one numeric layer for the shared Earth
renderer. It carries the fraction of each angular cell covered by land or
an Antarctic ice shelf. A shoreline cell can have both land and water.

## Build outside Git

Python 3 and NumPy are sufficient. Fetch once, then omit `--fetch` for
offline builds. Use an empty scratch directory for `DIR`.

```sh
python3 tools/world_shore.py --source DIR/shore --output DIR/shore.u8 --fetch
WORLD_SHORE_SOURCE=DIR/shore python3 tools/test_world_shore.py -v
```

The raw output is 58,320,000 bytes, no header. Read unsigned bytes
row-major, north to south, west to east. The 10,800 by 5,400 lattice
covers the full globe at two arcminutes per cell. Centre longitude is
`-180 + (x + 0.5) / 30` and latitude is `90 - (y + 0.5) / 30`.
Wrap horizontally and clamp vertically. Zero means open water or lake,
255 means all land. Preserve intermediate values when filtering.
The verified SHA-256 is
`ce5bbad7c145bce3ccf2a22c191b87182a093cb0300f1d2c19ee0b24a51b9011`.

## Data and interpretation

The inputs are [Natural Earth public domain](https://www.naturalearthdata.com/about/terms-of-use/)
vectors at 1:10 million scale. The tool pins each downloaded archive.

* [Land 5.1.1](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/)
  includes the small islands. The [minor island](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-minor-islands/)
  supplement would count them twice. Its 2,795 shapes all intersect
  existing land. The converter excludes the synthetic Null Island
  record at zero longitude and latitude.
* [Antarctic shelves](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-antarctic-ice-shelves/)
  fill permanent ice margins as mapped in the archive. Seasonal sea ice
  remains outside this mask.
* [Lakes and reservoirs](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-lakes/)
  include the Australia, Europe and North America supplements. The
  converter removes duplicated polygons, nested Great Lakes bays and
  a smaller Lake Chany polygon. Near 42.6° N, 11.9° E it uses the
  European supplement where the main archive overlaps.

The converter splits each oriented edge at grid boundaries and sums the
signed trapezoid areas. Rounding to 1/32,768 of a cell makes coincident
edges cancel before the final byte conversion. Small overlaps at the
ice margin saturate at full land. This is planar coverage of each
longitude and latitude cell. Only the global area check uses cosine
latitude weights.

On 2026-12-30 both 96-row and 73-row builds produced the same digest.
Of 58,320,000 cells, 530,262 had partial coverage and 19,396,295 were
fully land. The latitude-weighted land and shelf share was 28.79%.
Six checks covered holes, narrow islands, antimeridian cuts, the poles,
inland water, the city anchors and broken inputs. These generalized
boundaries cannot resolve every cove or island. They do not measure
present water levels, seasonal lake extent or current ice conditions.
