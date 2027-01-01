# Davis Memorial Park, Las Vegas

<a href="https://xberenguer.github.io/mini-world-blood/#view=1774713607300,6072,365"><img src="https://xberenguer.github.io/mini-world-blood/gallery/long-drive-view.webp?v=two-expressions-1" alt="Eastern Avenue between Davis Memorial Park and Sunset Park"></a>

For orientation, find the grounds along Eastern Avenue in the upper left. Use the camera below to check the planting.

At the east end of LAS, the [Eastern Avenue grounds](https://s3.amazonaws.com/CFSV2/fileuploads/9571/daviscemeterymaps.pdf)
have mature trees in the west, more open lawn near the angled drive and a
separate strip of bare ground to the southeast. [The offline pass](../tools/terrain/south_district/davis.py)
fills only unclaimed ground. It adds no buildings, graves, activity or lights.

## Evidence and limits

* [OpenStreetMap way 27750945](https://www.openstreetmap.org/way/27750945),
  version 9 in the December 26, 2026 Nevada extract, bounds the planting.
  Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
  The [district survey](SOUTH-DISTRICT.md) supplies mapped exclusions,
  [USGS B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
  heights and [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  red, green, blue and near-infrared bands from May 16, 2024, raster 126216.
  The 0.60 m window starts at E 669402, N 3993420 in UTM 11N. Leave the
  westernmost four metres outside the window untouched.
* The [September 12, 2025 comparison](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=669360,3993900,669890,3994390&bboxSR=32611&imageSR=32611&size=848,784&format=jpg&f=image)
  confirms the tree rows and open southeast strip. A square roof appears
  near E 669703, N 3994280 on previously bare ground. Leave the northern
  work area alone. The imagery service changes over time. The reviewed
  Vantor scene reported 8.47 m horizontal accuracy, so use it only for
  comparison.
* [Copernicus Sentinel-2 L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a)
  scenes `S2A_T11SPV_20261222T182757_L2A` and `S2B_T11SPV_20261225T183133_L2A`
  confirm the broad vegetation boundary. Median NDVI on December 22 and
  25 was 0.569 and 0.529 in the gardens (550 pixels), versus 0.071 and
  0.067 in the southeast strip (48 pixels). Use 10 m pixel centres within
  E 669430–669655, N 3993980–3994230 and E 669703–669765, N 3993990–3994070
  respectively. Subtract 1000 from B08 and B04 before taking their
  difference divided by their sum. Both windows had scene classes 4 or 5.
  These observations cannot resolve individual trees or establish current
  construction status. The offline pass needs no network access.

## Ground dispatch

`approach.ground` passes the full way set and the original road, water,
keep, airport and building exclusions to `davis.finish` on the independent
`davis` grid. Preserve the northwest funeral home and parking, south service
areas, circular walk, short paths and turning head on way 441991827.
Sand stays outside the cemetery, west of service way 816382367 and south
of N 3994190.

| Kind | Plan | Half-samples before projection |
| --- | --- | ---: |
| 58 lawn | 0 muted or drier, 1 greener | 10,506 + 11,450 |
| 59 canopy | Rounded local height in metres, 3–18 | 7,888 |
| 4 sand | 2 disturbed mineral ground | 6,630 |

All three use `rise=0` and `detail=0`. Route them through `district_ground`
with the normal open-ground check and retain the old night field. Height
selects a canopy colour only. Crowns require both clustered returns and
vegetation. The lawn vote uses exposed low vegetation over a 9 × 9
neighbourhood. The resulting tones are estimates. No aerial brightness,
cast shadow, extra solar peak or individual tree count is stored. Apply
local evidence only to this park.

## Checks

From the checkout, set `PY` to the survey Python and `CACHE` to the private
input directory. This checks the pinned window and current dispatch in
memory without producing a pack.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$PY" -B - "$CACHE" <<'PY'
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from tools.terrain.south_district import approach, davis, grid, grounds, roofs

root = Path(sys.argv[1])
g = grid.Grid("davis", (1024, 112, 2800, 2416), None, grid.read_ways(root))
z = np.load(grid.verified(root / "davis-z.npy"), allow_pickle=False)
h = nd.median_filter(roofs.fill(z, z > -100), 3)[g.j, g.i].astype("f") * 0.1
bands = []
for name in ("rgb", "nir"):
    with Image.open(grid.verified(root / f"davis-{name}.png")) as im:
        for band in im.split():
            a = np.asarray(band, dtype="f")[::-1]
            bands.append(nd.uniform_filter(a, 3)[g.j, g.i])
f = roofs.Surface(h, *bands)
roads, parking, aisles, _, airport, _, _ = grounds.controls(g)
blocked = roads | airport
buildings = g.mask(p.buffer(1.2) for t, p in g.ways.values() if "building" in t and p.area >= 25)
park = g.mask([g.ways[27750945][1]])
out = np.zeros((*g.shape, 4), "u1")
approach.ground(g, out, f, blocked, parking, aisles, buildings)
k, rise, plan, detail = np.moveaxis(out, -1, 0)
hit = np.isin(k, [4, 58, 59])
assert [int((k == i).sum()) for i in (4, 58, 59)] == [6630, 21956, 7888]
assert not hit[~g.inside | blocked | buildings | aisles | (parking > 0)].any()
assert not hit[davis._reserve(g)].any()
assert not hit[(g.e > 5680) & (g.e < 5728) & (g.n > -739) & (g.n < -694)].any()
assert not hit[(k == 4) & (park | (g.n >= -810))].any()
assert not ((k >= 58) & ~park).any()
assert not (rise[hit].any() or detail[hit].any())
assert (plan[k == 4] == 2).all()
assert np.bincount(plan[k == 58]).tolist() == [10506, 11450]
assert np.array_equal(plan[k == 59], np.floor(h[k == 59] + 0.5))
before = out.copy()
davis.finish(g, out, f, blocked, buildings)
assert np.array_equal(before, out)
print("Davis cover checks passed")
PY
```

For final ASCII, compare the same view before and after at camera
`5192 455`, field 128, timestamp `1782068400000`. In the full 2560 × 1664
`end` frame inspect (1466, 336) and both sides of Eastern Avenue. Repeat
at fields 64 and 220, at dusk and at night, while panning and stopped.
Look for broken drives, green spill onto the east strip, overly dark
crowns, fixed or double shadows and any change to the 26R approach or
registered lamps. Run the shared ASCII check on the integrated package.
