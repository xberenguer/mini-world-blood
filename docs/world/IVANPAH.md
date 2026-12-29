# Two passes over Ivanpah Dry Lake

In [the drive](DRIVE.md), open **Along the route → Ivanpah Dry Lake · 2023**.
Compare **Aug 28 · Bare lakebed** with **Sep 7 · Pools on the playa**.
Both stop at 64.25 km on I-15 south at 3.5×. Look to the right of the
road on screen, beyond the northbound lanes. The long brown patches are
darker sediment. The small grey-brown pools have additional evidence of
surface water. Zoom out to 1.5× to see both groups, or continue towards
65.15 km to follow the second one.

| Aug 28 · exposed sediment | Sep 7 · shallow pools |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1693245348364,64250000,3500,wx"><img src="../gallery/weather-drive-ivanpah-dry.webp" alt="Pale dry lakebed beside both carriageways of I-15" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1694109347983,64250000,3500,wx"><img src="../gallery/weather-drive-ivanpah.webp" alt="Patches of water east of I-15 in the September satellite survey" width="100%"></a> |

The August view uses the ordinary ground survey. On September 7 the
extra layer appears at **11:34:32.933 PDT** (18:34:32.933 UTC), the
catalogue time for the Sentinel-2A tile. It has full weight for 45 minutes,
then fades over 15 minutes. This one-hour display limit describes the age
of the observation. The drying time and water depth are unknown. It does
not repeat the next year or imply any change to traffic or road access.

The command takes **departure** time, distance in millimetres and zoom
in thousandths. The two paired stops take 2,324,950 simulated ms from
the Strip. A separate departure places the second group at the same
September observation time. All work without selecting Weather.

```sh
./projector --drive-at 1693245348364 64250000 3500
./projector --drive-at 1694109347983 64250000 3500
./projector --drive-at 1694109317947 65150000 3500
```

## What the satellite saw

The [Bureau of Land Management](https://www.blm.gov/visit/ivanpah-windsailing-special-recreation-management-area)
describes the dry lake by Primm. A [National Weather Service report archived
by Iowa State](https://mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py?wfo=VEF&sts=2023-09-02T17:00Z&ets=2023-09-03T10:00Z&fmt=csv)
records flooding **north** of Primm on September 3 at 00:30 UTC. That
report supplies regional context only. The pools on this stretch come
from the satellite comparison south of the state line.

**Contains modified Copernicus Sentinel data 2023.** The
[Level-2A product](https://sentiwiki.copernicus.eu/web/s2-products)
for tile 11SPV, Collection 1, processing baseline 05.09, uses 20 m
[scene classes](https://sentiwiki.copernicus.eu/web/s2-processing).
The times below come from the Earth Search item metadata. The product
name gives the start of the larger acquisition.

| Scene | UTC on the scene date | At the 67 sites retained as pools |
| --- | --- | --- |
| [Aug 28 · S2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2A_T11SPV_20230828T182431_L2A) | 18:34:33.314 | All bare |
| [Sep 2 · S2B](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2B_T11SPV_20230902T182553_L2A) | 18:34:32.442 | 65 bare, 2 cloudy |
| [Sep 7 · S2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2A_T11SPV_20230907T182253_L2A) | 18:34:32.933 | All water |
| [Sep 12 · S2B](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2B_T11SPV_20230912T182849_L2A) | 18:34:30.998 | 25 bare, 15 shadowed, 27 cloudy |

Only August 28 and September 7 determine the rendering. We compare
green B03 and red B04 averaged from 10 m to 20 m with narrow near
infrared B8A and shortwave infrared B11 at 20 m. The median modified
normalized difference water index, (B03 − B11) / (B03 + B11), went from
−0.246 to +0.823 at the pool sites. A further 340 sites went from −0.255
to +0.771 but stayed in class 5 (bare). The latter get a darker ground
tone only. Mixed pixels, wet clay, shadows and registration uncertainty
limit the precision of both classifications.

## Ground checks

* The input window in WGS84 UTM zone 11N runs from (642000, 3935000)
  to (648000, 3943000) metres. Require a bright bare August cell.
  A September pool also needs class 6, green greater than four times
  shortwave infrared and a near-infrared drop exceeding 25%. Dark soil
  needs class 5 and a red drop of at least 20%. Both require a clear
  3 × 3 neighbourhood with at least six changed sites, including three
  of the same category. The recipe lists the complete reflectance limits.
* On the registered 8 m [drive grid](DRIVE-SOURCES.md), keep only
  light bare materials at 794–795 m, with at most 0.5 m local relief
  in [USGS 3DEP](TRIPRELIEF.md). Require [USDA NAIP plant coverage](TRIPPLANTS.md)
  at the centre and reject any detected vegetation in the surrounding
  3 × 3 samples. Reject water, developed or vegetated ground classes in
  that neighbourhood. This uses newer surveys as conservative exclusions.
* Stay at least 32 m from [both carriageways](I15ROUTE.md), secondary
  road centrelines in the [U.S. Census TIGER/Line survey](DRIVE-SOURCES.md)
  and [building bounds](TRIPBUILDINGS.md).
  Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
  Minimum retained distances are 72.59 m southbound, 33.97 m northbound,
  32.08 m on the secondary map and 926.5 m from a building tile bound.
* Discard connected patches smaller than 16 ground samples. Of 4,094
  initial candidates, 2,342 remain at 794.25–794.50 m. There are 410
  pool samples and 1,932 darker bare samples. The narrow survey ends
  partway across the playa. Missing sites say nothing about dryness.
  The 8 m placement preserves the source's 20 m classification limits.

## Reproduce and check

Use Python 3.12, NumPy, SciPy and Rasterio. Point MAPS at the extracted
public drive survey. Keep CACHE outside the checkout. Only the first
command needs public HTTP range access. The optional controls check
September 2 and 12 without using them for the derived classes.

```sh
python3 tools/terrain/trip_ivanpah.py "$MAPS" "$CACHE" --download --controls
python3 tools/terrain/trip_ivanpah.py "$MAPS" "$CACHE" --controls
python3 tools/terrain/test_trip_ivanpah.py
blood test --release --guard -k Ivanpah
```

The [recipe](../../tools/terrain/trip_ivanpah.py) checks the pinned
survey and source windows, then verifies all 687 north-going numeric
runs in [the table](../../src/tripivanpahdata.blood). Each 32-bit word
stores, from the least significant bit, a pool flag, two bits of inward
edge taper, two bits of green-plus-red change, six bits of length minus
one, ten bits of north offset and eight bits of east offset. The origin
is (643904, 3935744) metres. No raster or extra runtime file is needed.
[Blood](../../src/tripivanpah.blood) shades the existing ground before
road and structure rendering and the shared ASCII pass. The sky tone on
water, the four brightness levels and the inward edge taper are visual
choices. The [browser checks](../../web/drive/check.cjs) compare both
menu stops and a rewind against the native 2560 × 1664 frames.
