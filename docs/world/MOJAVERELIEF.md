# Closer views of the Mojave passes

[Open the full survey offline](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-fine-20261230/Regional.html) · [Numerical packs and checksums](https://github.com/xberenguer/mini-world-blood/releases/tag/mojave-regional-20261229) · [Road comparisons](MOJAVENETWORK.md)

The [optional 50 m material survey](MOJAVEMATERIAL.md) adds soil and
vegetation variation to the same slopes in the native replay.
See [Telescope Peak at 128 km across](MOJAVEMIDDLE.md) for the
current blend into the 200 m survey. For narrower washes, compare the
[25 m surveys across the whole region](MOJAVE25.md).

## Black Mountains at 25 m

Select **Black Mountains** in the [regional viewer](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-fine-20261230/Regional.html).
Extract [mojave-fine.zip](https://github.com/xberenguer/mini-world-blood/releases/download/mojave-fine-20261230/mojave-fine.zip) and use **Layers & info**
→ **Open layer files** to open `mojave-fine.bin`. For the colors below,
also load [mojave-material.bin](MOJAVEMATERIAL.md).
The 25 m survey covers a single 16 × 16 km tract. It blends into the 50 m
terrain outside that tract. The [source notes](MOJAVEFINE.md) include the
USGS 3DEP survey dates, precision and limits.

Compare the same slope at 10 a.m. Pacific on December 28, 2026.
Look for the branching shadows that run through the central saddle.
The camera and vegetation stay fixed. Each picture contains 120 columns
and 70 rows at the original character size.

**Regional 50 m relief**

![A broad highlighted saddle above dark washes in the Black Mountains](../gallery/mojave-black-fine0.webp)

**With the 25 m survey**

![Narrow shaded side gullies inside the same saddle with USGS relief](../gallery/mojave-black-fine1.webp)

**The same 25 m view at 3 p.m.**

![Shadows across the Black Mountains ridge after the sun moves west](../gallery/mojave-black-pm-fine1.webp)

For a local comparison, the 10 a.m. camera is
`--mojave-view 1798480800000 516800 4021600 25`.
Use `1798498800000` for the afternoon. To reproduce the three public crops,
supply separate directories or the same local directory for each input.
The gallery renderer verifies each pack before use.

```sh
bash tools/gallery.sh render --mojave-fine "$base" "$relief" "$material" "$fine" "$out"
bash tools/gallery.sh check --mojave
```

The [continuous desktop view](ATLASTERRAIN.md) now reads the 50 m terrain
across the region. The 25 m comparison above uses the regional viewer.

## Beyond the road corridor

**Charleston Peak, Nevada.** Follow the sunlit ridge down the middle.
Smaller spurs now break up the bright slope, and narrow shadows run
between them. Both views use December 28, 2026 at 10 a.m. Pacific.

| Original corridor · MJR1 | Full region · MJR2 |
| --- | --- |
| <a href="../gallery/mojave-charleston-mjr1.webp"><img src="../gallery/mojave-charleston-mjr1.webp" alt="Broad green and brown slopes below Charleston Peak in the original regional view" width="100%"></a> | <a href="../gallery/mojave-charleston-mjr2.webp"><img src="../gallery/mojave-charleston-mjr2.webp" alt="Fine dark ravines divide the sunlit shoulder below Charleston Peak at the same hour" width="100%"></a> |

**Telescope Peak, California.** On the east side of the Panamint Range,
look for the narrow lit ribs inside the larger shadow near the centre.
This pair uses the same clock and scale as Charleston Peak.

| Original corridor · MJR1 | Full region · MJR2 |
| --- | --- |
| <a href="../gallery/mojave-telescope-mjr1.webp"><img src="../gallery/mojave-telescope-mjr1.webp" alt="A smooth dark band between the rounded slopes east of Telescope Peak" width="100%"></a> | <a href="../gallery/mojave-telescope-mjr2.webp"><img src="../gallery/mojave-telescope-mjr2.webp" alt="Sunlit ribs and branching gullies on the same east slope of the Panamint Range" width="100%"></a> |

The original **MJR1** selects blocks within 21 km of the regional
itinerary. Both cameras sit entirely outside those blocks, so the left
column shows the 200 m base terrain. **MJR2** samples the full
**384 × 320 km** region at 50 m spacing. The sun, camera, vegetation and
200 m base grid stay fixed across each pair. The shading models the
light on the measured surface. It cannot establish whether a wash holds
water.

### Replay both peaks

Use a directory containing `mojave.bin` and one edition of
`mojave-relief.bin`. These UTM 11N cameras show 32 km across at 25 m
per displayed sample. Each command writes `mojave.ppm`. The gallery
keeps 144 × 64 complete ASCII cells from each frame, with the route
and historical weather layers off.

```sh
./projector --mojave-view 1798480800000 617169 4014930 25
./projector --mojave-view 1798480800000 491996 4002697 25
```

### Rebuild the full survey and comparisons

Start with the [base survey](MOJAVEPACK.md) in `$base` and the nine
[Copernicus GLO-30](https://registry.opendata.aws/copernicus-dem/)
sheets in `$glo30` from the [original recipe](#reproduction-and-checks).
MJR2 adds [twelve pinned sheets](../../tools/mojave_extent_inputs.txt).
Both editions use the [same Copernicus credits and conditions](#data-notices).
Choose four new directories outside the checkout for `$extra`, `$old`,
`$full` and `$pictures`.

```sh
(
  set -e
  mkdir "$extra" "$old" "$full"
  while read -r name size digest; do
    case "$name" in Copernicus_DSM_COG_10_*.tif)
      curl -fsS "https://copernicus-dem-30m.s3.amazonaws.com/${name%.tif}/$name" -o "$extra/$name"
    esac
  done < tools/mojave_extent_inputs.txt
  python3 tools/pack_mojave_relief.py "$old/mojave-relief.bin" \
    --build "$base/mojave.bin" "$glo30"
  python3 tools/pack_mojave_extent.py "$full/mojave-relief.bin" \
    --build "$base/mojave.bin" "$glo30" "$extra"
  python3 tools/pack_mojave_extent.py "$full/mojave-relief.bin"
  tools/gallery.sh render --mojave "$base" "$old" "$full" "$pictures"
  tools/gallery.sh check --mojave
)
```

The [full packer](../../tools/pack_mojave_extent.py) checks the lengths
and hashes of all 21 sheets. It stores 46,677 blocks with nonzero
corrections and omits 1,323 all-zero blocks. A side table preserves 13
differences beyond the ordinary signed range of −127 to +127 metres.
The 47,893,416-byte MJR2 file has SHA-256
`9538332808efaac5a9177ad51c7fc33c94d049a04f8454ccc0eb0191ef181511`.

The [gallery recipes](../../tools/mojave-shots.txt) use identical crop
coordinates for both editions. Rendering checks the full frames and
the decoded WebPs. The focused check verifies the committed copies.
On these cameras, panning 2 km east and 1.75 km north left the complete
overlapping cells pixel-identical. The original editions also matched
at midnight and in the 100 m daytime overview. Current MJR2 builds
retain [grouped daytime relief](MOJAVEMIDDLE.md) at 100 m.

## Original corridor download and examples

[Download Regional.html](https://github.com/xberenguer/mini-world-blood/releases/download/weather-days-20261229/Regional.html) · [Native survey and relief files](https://github.com/xberenguer/mini-world-blood/releases/download/weather-days-20261229/mojave-survey.zip)

Open the HTML file in a desktop browser to explore the terrain offline.
It contains the base map and the finer pass survey. To reproduce a
historical sky in Blood, also extract [observations.zip](https://github.com/xberenguer/mini-world-blood/releases/download/weather-foothills-20261229/observations.zip)
in a separate local data directory alongside the survey layers. Keep
the source notices from each download.

Select **Cajon Pass** in the regional viewer. At the 64 km view, look
west of the road at the branching drainage cuts. Zoom in twice to 32 km
to see how they meet the main ravine. Halloran Summit Road and Jean
also show the change. Advance the clock a few hours to see opposite
faces light up. The optional gold line still follows the original
[regional route](MOJAVEROAD.md).

Place `mojave-relief.bin` beside the [200 m survey](MOJAVEPACK.md)
`mojave.bin` and run these native examples at noon Pacific on December
28, 2026. Each writes `mojave.ppm` after checking the printable grid.
A directory containing the original survey alone gives the earlier view.

```sh
./projector --mojave-view 1798488000000 456287 3796833 50
./projector --mojave-view 1798488000000 456287 3796833 25 --route
./projector --mojave-view 1798488000000 609743 3918392 25
./projector --mojave-view 1798488000000 651076 3960927 25
```

With the [regional weather archive](MOJAVEWEATHER.md) also present, the
same relief sits under the historical sky. Compare the February 5 and
February 12, 2024 scans at 21:56 UTC.

```sh
./projector --mojave-weather 1707170160000 456287 3796833 25 --route
./projector --mojave-weather 1707774960000 456287 3796833 25 --route
```

The offline browser file picker accepts `mojave.bin` alone or both
files selected together in either order. To embed the local numerical
surveys, use new output names with Blood and Binaryen available.

```sh
web/mojave/build.sh "$out/atlas.wasm"
python3 web/mojave/assemble.py "$out/atlas.wasm" "$out/Regional.html" \
  --survey "$out/mojave.bin" --relief "$out/mojave-relief.bin"
python3 web/mojave/assemble.py "$out/atlas.wasm" "$out/Choose.html"
node tests/mojave.cjs "$out/Regional.html"
node tests/mojave.cjs "$out/Choose.html" "$out/mojave.bin"
node tests/mojave.cjs "$out/Choose.html" "$out/mojave.bin" "$out/mojave-relief.bin"
```

## Coverage and interpretation

The original MJR1 layer adds **50 m elevation differences** for close daylight
views along the 432.981 km regional itinerary. Its 6,398 occupied tiles
span 16,378.88 km² including tapered edges. Land cover, seasonal colour,
recurring snow, night lights and the point readout retain their original
200 m support. The [drive](DRIVE.md) follows a different path in a much
narrower corridor, with [8 m ground heights](TRIPRELIEF.md). The global
Earth view is unchanged.

The surface comes from nine existing [Copernicus GLO-30
sheets](https://registry.opendata.aws/copernicus-dem/) pinned in the
[drive input inventory](../../tools/terrain/trip_inputs.txt), checked
December 29, 2026. This [digital surface model](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)
can include structures and vegetation. Buildings, individual trees, current
snow depth and exact channel boundaries cannot be inferred from its
shading. The terrain difference is relative to the GLO-90-derived
MJV1 grid. Only numerical terrain products enter this supplement.

The route window uses U.S. Census Bureau
[2026 TIGER/Line All Roads](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html).

## Data notices

Include the standalone [survey notice](MOJAVE-NOTICE.md) with the
release, alongside the numerical files and any offline viewer.

The [official Copernicus DEM licences](https://dataspace.copernicus.eu/sites/default/files/media/files/2025-06/copernicus_contributing_mission_data_access_v2_cop_dem_licenses.pdf)
cover GLO-90 on pages 19–21 and GLO-30 on pages 22–24. Articles 3–6
grant rights to adapt, combine and distribute the data worldwide and set
the conditions for their use. These data retain their own terms.

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus
> Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European
> Union and ESA; all rights reserved.

> The organisations in charge of the Copernicus programme by law or by
> delegation do not incur any liability for any use of the Copernicus
> WorldDEM-30.

> produced using Copernicus WorldDEM™-90 © DLR e.V. 2010-2014 and © Airbus
> Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European
> Union and ESA; all rights reserved.

> The organisations in charge of the Copernicus programme by law or by
> delegation do not incur any liability for any use of the Copernicus
> WorldDEM™-90.

No endorsement is implied. Anyone redistributing or publicly displaying
these data, including modified versions, must comply with Article 6 of
the applicable licence. Keep the relevant notices and require downstream
distributors to observe the same obligations.

## Sampling and lighting

The first three steps describe MJR1. MJR2 uses the same 50 m sites and
200 m reference surface across every block, without the route taper.
Both editions share the daylight and shadow calculations.

1. In EPSG:32611, choose the 1,600 m blocks whose centres are within
   21 km of route samples spaced every 80 m, including the endpoint.
   A 240 × 200 directory runs east then south from (320000, 4032000).
2. Each of the 32 × 32 sites per block lies 25 m from its 50 m square
   edges. Transform its centre to WGS84. Bilinearly sample the one
   arc-second nodes, using the adjacent degree sheet at seams. Gaps in
   source coverage and the perimeter taper the correction inwards over
   approximately 4 km.
3. Subtract the bilinear MJV1 elevation at each site and round the tapered
   difference to signed metres. Skip a block if all differences are within
   ±1 m. The observed values fit without saturation. Missing blocks add zero.
4. At a new clock setting, reuse the regional skyline mask. On the first
   visit to a visible block, reconstruct the fine heights with neighbouring
   taps across block edges. Use a 100 m centred derivative and the solar
   vector at block centre to update the local daylight response. Keep
   water and permanent snow samples neutral and attenuate the change in
   developed areas. The atmospheric colour and long-range occlusion still
   come from the regional model.
5. Cache a brightness correction per occupied site. Sample it with the
   same half-metre camera registration as the regional plane. Fade the
   correction with scale from 35 to 100 m per displayed sample. MJR1
   stops there. Current MJR2 builds blend in 100 m groups and then
   return to the base survey by 200 m. Neither layer adds light at
   night. Draw the route key after the correction and before the
   common 5 × 7 glyph pass.

## Low sun in the ravines

Compare 08:00 and 15:00 Pacific on 28 December 2026. At Cajon, look
southeast of centre, where a series of lit spurs runs into the wash.
A slope may face the sun yet sit in the shadow of a nearer ridge. The
morning contrast remains visible with 64 km across the map.

```sh
./projector --mojave-view 1798473600000 456287 3796833 25
./projector --mojave-view 1798498800000 456287 3796833 25
./projector --mojave-view 1798473600000 456287 3796833 50
./projector --mojave-view 1798473600000 643000 3931000 25
./projector --mojave-view 1798473600000 609743 3918392 25
```

For each 50 m site with direct light, trace eight grid crossings toward
the sun, taking the larger of the two horizontal components as the step
axis. This tests 400 to 566 m along the surface projection. Interpolate
the height at each crossing, including across tile boundaries. A ridge
8 to 24 m above that ray gradually removes the remaining direct light.
This margin allows for differences within a sample. It leaves ambient
light and existing shade intact. Clouds and rain still act afterwards.

Stop at missing relief, water, permanent snow or built-up land. The
[height check](../../tools/check_mojave_relief.py) also finds 31 dry
200 m cells with at least four separate 32 m means differing by more than
25 m between the surveys. Skip these and their immediate neighbours, 118
cells in total. The largest cluster lies near the [Mountain Pass mine](https://ceqanet.lci.ca.gov/2025100264).
Survey dates, surface type and ongoing earthworks can all affect agreement.

The same check compares the heights above the morning solar ray at
three shaded sites in UTM 11N. Both columns are metres. The Drive
column comes from the separate [USGS terrain](TRIPRELIEF.md).

| Site | East | North | 50 m regional | 8 m Drive |
| --- | ---: | ---: | ---: | ---: |
| Cajon | 461075 | 3790725 | 29.35 | 31.52 |
| Mountain Pass | 631475 | 3924375 | 27.64 | 29.48 |
| Halloran | 605875 | 3917975 | 24.72 | 28.59 |

These are terrain checks. Actual illumination also depends on atmospheric
conditions and smaller features within each cell. The comparison cannot
establish the location of a waterline or the presence of flowing water.

## Reproduction and checks

The MJR1 packer reads only the nine `Copernicus_DSM_COG_10_*` files listed in
the drive inventory. It uses Python 3.12, NumPy 2.3.5, SciPy 1.18.1,
Pillow 13.0.0 and pyproj 3.8.0. Keep survey inputs and outputs outside
Git. The independent check also takes the directory containing
`i15-height.bin` and `i15-land.bin`. To obtain only the elevation files,
start with a new directory. The packer verifies each length and hash.

```sh
mkdir "$glo30" && (
  set -e
  while read -r name size digest; do
    case "$name" in Copernicus_DSM_COG_10_*.tif)
      curl -fsS "https://copernicus-dem-30m.s3.amazonaws.com/${name%.tif}/$name" -o "$glo30/$name"
    esac
  done < tools/terrain/trip_inputs.txt
)
```

```sh
python3 tools/test_pack_mojave_relief.py
python3 tools/pack_mojave_relief.py "$out/mojave-relief.bin" \
  --build "$out/mojave.bin" "$glo30"
python3 tools/pack_mojave_relief.py "$out/mojave-relief.bin"
python3 tools/check_mojave_relief.py "$out/mojave.bin" "$out/mojave-relief.bin" "$drive" \
  --sources "$glo30"
gzip -n -9 -c "$out/mojave-relief.bin" > "$out/mojave-relief.bin.gz"
blood test --engine native --release --guard -k 'MJR1' -k Mojave -k MJV1 -k 'Earth '
```

The 64-byte header lists magic, length, EPSG, northwest origin, grid
width and height, site pitch, block side in sites, populated count, payload
offset, original pitch, units per metre, selection distance, taper and the
MJV1 checksum. The directory uses little-endian u16 one-based block IDs.
Each populated block stores 1,024 signed bytes in row order from byte
96,064. MJR1 has 6,647,616 bytes, CRC32C `f542ec13`, SHA-256
`9f4d0730661a6664ed0a1d3c359fd167efe0e068b65de47db7a7b837a7727fb4`.
The reference gzip stream is 2,900,384 bytes, SHA-256
`baf5044fef4cbac798d826c4c2e5529d6e234d4dd05aebdee567f8f82be13001`.
Other encoders may change the compressed bytes. Verify the uncompressed
survey. The matching MJV1 trailing checksum is `a52ceee4`.

The nine source sheets cover all 86,598 route checks, taken every 5 m
and at the endpoint. Of these checks, 82,975 fall in occupied blocks,
including all 18 named stops. Of the 7,476 candidate blocks, 131 have
no source coverage and 54 have partial coverage, all away from the
route. The 95th percentile absolute difference between adjacent signed
corrections is 11 m inside occupied blocks and 10 m across block edges
touching an occupied block, in each direction. The largest step into
an omitted block is 2 m eastward and 3 m southward.

[The audit](../../tools/check_mojave_relief.py) compares reconstructed
surfaces against 144 interior 32 m means from each of 7,020 TRH1 blocks.
It uses 96 m centred east/north grades from the USGS data. The table
shows mean absolute height error and mean Euclidean grade-vector error
(rise/run). The two pass subsets use a 12 km radius around each stop.

| Subset | Sites | Height error, 200 → 50 m | Grade error, 200 → 50 m |
| --- | ---: | ---: | ---: |
| All | 1,010,880 | 2.523 → 1.066 m | 0.0433 → 0.0168 |
| Grade over 15% | 131,352 | 9.364 → 2.411 m | 0.2114 → 0.0546 |
| Cajon Pass | 63,843 | 7.260 → 1.878 m | 0.1406 → 0.0425 |
| Halloran Summit | 56,087 | 1.816 → 0.657 m | 0.0323 → 0.0106 |

These comparisons apply within the overlapping drive survey. The two
products differ in acquisition date, vertical reference and definition
of surface. The comparison cannot establish accuracy beyond that overlap.

For the original MJR1 release, the paired native noon replay changed at least one pixel in 110,171 of
121,856 glyph cells at Cajon Pass at 25 m and 73,174 at 50 m. Night,
100 m and full-route 300 m controls remained byte-identical. Sixty
WebAssembly worker comparisons matched native frames across both
loading modes with and without relief, including reversed time, repeat
views, route visibility and survey corners. Offline Chrome checks covered
all 18 stops and a 375 px viewport. A repeat 25 m Cajon worker frame took
13–16 ms locally with the supplement and 8–10 ms without it. The first
frame at a new clock setting also rebuilds the original regional plane.

Adding nearby shadows to MJR1 changed 12,062 of 121,856 glyph cells
at Cajon at 08:00 and 25 m, 9,229 at 50 m and 4,756 at 75 m. The
night, summer noon, 100 m, 300 m and base-only controls stayed identical.
Held and panned checks at five scales yielded no changes in overlapping
ground pixels after integer-pixel shifts or a return to the original time.
The [browser checks](../../tests/mojave.cjs) matched native frames for
14 views in each of three runs, loading the base file, both files and
the offline viewer with embedded relief.
