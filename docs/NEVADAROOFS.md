# Nevada building footprints

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798401600000,-2880,3984"><img src="https://xberenguer.github.io/mini-world-blood/gallery/spanish-roofs.webp?v=vegas1" alt="Residential roofs along the greens of Spanish Trail." width="695"></a>

[Inspect the rooflines](https://xberenguer.github.io/mini-world-blood/#view=1798401600000,-2880,3984) · The finished neighborhood combines both footprint sources. The image does not distinguish individual providers.

The [offline reader](../src/nevadaroofs.blood) supplements two parts of the Las Vegas survey with candidate building outlines. Source © Microsoft, [USBuildingFootprints](https://github.com/microsoft/USBuildingFootprints), [Open Data Commons Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). Microsoft extracted these polygons by computer vision from imagery of varying ages. A footprint alone establishes neither current construction nor a building's height, use or occupancy. Keep source credit with any redistributed survey.

## Input and output

Use the [Nevada v2 archive](https://minedbuildings.z5.web.core.windows.net/legacy/usbuildings-v2/Nevada.geojson.zip) from the Microsoft table. In an external preparation directory, run `unzip -n Nevada.geojson.zip Nevada.geojson`. Preserve the original bytes, including CRLF line endings. Keep both files outside Git. Preparation and playback require no network access.

`read_nevada_roofs(file)` accepts a bounded regular file without following symlinks. `nevada_roofs(data)` accepts the same bytes in memory. The March 26, 2021 archive member is 310,487,266 bytes with CRC32C `05ab3c07`. Both entry points return `.None` on a mismatched snapshot. The checksum catches accidental changes. It is not an authenticity guarantee.

The reader walks the fixed FeatureCollection layout without building a statewide JSON tree. It checks coordinate syntax, the regional bounds, count, ring closure and nonzero signed area before returning a survey. Longitudes are negative, latitudes positive. The input has single-ring Polygons with up to 15 fractional digits. Coordinates beyond the first point never change the selection decision.

A ring qualifies when its first point is within 2,550 m of either site. Compute squared distance with 90,000 m per longitude degree and 111,000 m per latitude degree, matching `strip_xy`.

| Centre | Latitude | Longitude | Exclusive rings |
| --- | ---: | ---: | ---: |
| El Camino Road | 36.091667 | −115.228384 | 6,913 |
| Spanish Trail | 36.095271 | −115.261717 | 9,620 |

The circles share another 3,453 rings, each emitted once. The [projection](../src/mapdata.blood) retains every selected point in source order, including the closing point and adjacent duplicates. Each closed `.Tower` has an exclusive end index and ID `0x4000000000000000 + ordinal`, where the first statewide record has ordinal one. The loader supplies no heights or use tags. Resolving stale outlines, overlaps with existing sites, road conflicts and zero-length edges belongs to the map preparation step.

## Recheck on updates

Run `blood test --engine native --release --guard -k 'Nevada roofs'`. Synthetic cases cover both sides of the first-point cutoff, crossings, the shared area, repeated vertices, precision, unclosed rings, partial rows, invalid coordinates and unsupported layouts.

Independent scans counted 1,006,278 statewide rings and 7,134,970 vertices. The selected survey has 19,986 ways and 154,577 points. The longest ring contains 33 points. There are 141 selected rings with adjacent duplicates. A guarded native read matched those counts, the first and last selected ordinals (14,367 and 998,085), and their full ordinal sum of 10,083,336,625. Separate checks rejected a missing file, a symbolic link, an oversized input, a one-byte truncation and a changed byte. For a new release, verify its license, record layout, imagery dates and independent geometry counts before updating these bounds.

## One exclusion pass across both sheets

Call [`nevada_filter(roofs,base)`](../src/nevadaroofsfilter.blood) before cutting either west or valley rows. It expects untranslated `strip_xy` coordinates and one common, complete OSM survey. The result has one byte per candidate in source order. A value of one allows further review. Mark a candidate `.Ignore` before filtering to remove it from contention. Zero is also returned for all candidates if the base is empty or the pass detects malformed blocking geometry.

The [mask](../src/nevadaroofsmask.blood) has 6,528 × 4,480 bits (3,655,680 bytes), with one bit per ground half-sample. Its world bounds are [−1984, 1280) × [1024, 3264). The selected rings have more than 128 source samples of clearance on every side. The two sheets therefore consult the same decisions at x = −867. The test concerns actual ground contact. A projected upper story can still appear in front of a road.

* Reserve mapped building outlines, parking, work sites, parks, sports surfaces, golf features and water. The broad residential and commercial land-use blocks remain available. Even-odd filling covers interiors and a separate boundary pass catches thin edges between sample centers.
* Give road and trail segments their existing `road_brush` widths, including curbs and round caps. Add the half-diagonal of a grid cell to cover subpixel contact. This conservatively drops some close neighbors.
* Convert each candidate to local metres. Require at least 45 m² and four times area divided by perimeter of at least 5 m. These are display thresholds to reduce small sheds and long slivers. They excluded 186 candidates in the reference extract.
* Probe the entire polygon before claiming any bits. The first acceptable outline wins a conflict. An earlier rejection leaves the mask unchanged.

## District replay

The December 26, 2026 [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) is © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). A local replay used the valley tag and relation rules with nodes in [−2650, 1950) × [560, 3800). The complete district contained 93,815 ways and 777,026 points. From the unchanged Microsoft input, 5,992 ways and 40,868 points survived the geometric filter. Of these, 22 rings cross x = −867. Those counts precede any further imagery check.

An independent GEOS pass used projected coordinates rounded to 0.00001 source samples. It checked the accepted polygons against each other and 47,929 mapped buildings, 502 water features, 1,410 sports or vegetation features, 554 other protected areas and 39,873 linear ways with their full road brushes. The check repaired invalid comparison polygons for geometric queries. Every addition was valid and there were no intersections. Repeat this comparison after changing either source or any width or clearance rule.

## Optional aerial comparison

Call [`read_nevada_evidence(directory, roofs, keep)`](../src/nevadaroofsevidence.blood) with the original survey and the geometric mask from the same bake. It returns an optional byte vector in the same order. It can only remove candidates. A missing, swapped, truncated or changed tile fails the comparison. All processing is offline. Keep the eight source images in a private preparation directory. The function retains no image data.

[USDA Farm Production and Conservation](https://www.fpacbc.usda.gov/geospatial-services/customer-services) identifies its aerial photography and orthophotography as public domain. The [NAIP service](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) has two relevant 60 cm acquisitions from May 16, 2024. The western raster is [126223](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126223?f=pjson), `m_3611562_ne_11_060_20240516`. The eastern raster is [126220](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126220?f=pjson), `m_3611563_nw_11_060_20240516`. These images support a comparison with the older Microsoft outlines. Dates, registration, shadows and roof overhangs limit the inference.

For each row below, request two [exportImage](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/exportImage) responses, one at a time. Use `bboxSR=3857`, `imageSR=3857`, `interpolation=RSP_BilinearInterpolation`, `adjustAspectRatio=false`, `f=image` and a URL-encoded `mosaicRule` of `{"mosaicMethod":"esriMosaicLockRaster","lockRasterIds":[126223]}`, replacing the number with the first field of the stem. For `rgb-<stem>.png` use `format=png24`, `bandIds=0,1,2`. For `nir-<stem>.png` use `format=png`, `bandIds=3`.

| Stem | size | bbox in Web Mercator metres |
| --- | --- | --- |
| `126223--5448_-2464_-2000_232` | 3448,2696 | `-12833903.57165448,4310184.38704803,-12829638.798273865,4313529.883751636` |
| `126223--5448_232_-2000_2928` | 3448,2696 | `-12833903.57165448,4313529.883751636,-12829638.798273865,4316876.414541462` |
| `126220--2000_-2464_2560_232` | 4560,2696 | `-12829638.798273865,4310184.38704803,-12823998.610740338,4313529.883751636` |
| `126220--2000_232_2560_2928` | 4560,2696 | `-12829638.798273865,4313529.883751636,-12823998.610740338,4316876.414541462` |

The [bounded decoder](../src/nevadaroofsnaip.blood) checks the exact file sizes and CRC32C values of these exports, 100,181,943 bytes in total. Only the specified PNG layouts are supported. The temporary RGB plus near-infrared mosaic is 8,008 × 5,392 pixels with CRC32C `8b44b1cf`. Check new service encodings against that mosaic before updating any file registration.

## What counts as support

* One displayed sample represents approximately one local metre. [Row registration](../src/nevadaroofssurface.blood) accounts for Web Mercator scale in both northing intervals. The interior normally excludes two layers of boundary pixels. A three-step exterior ring supplies local brightness context. Near-infrared contrast helps distinguish blue roofs from water and vegetation. Nearby trees and pools alone do not veto a roof.
* [Edge tests](../src/nevadaroofsedges.blood) sample across each side from 5 m outside to 5 m inside. A candidate needs either a relatively even plane with aligned edge contrast or several consistent sides with different orientations. A dark grey plane with predominantly parallel transitions can resemble paving. These thresholds are heuristic. They use displayed channel values and cannot establish occupancy or current physical condition.
* The native replay and an independent numerical implementation agreed on all 19,986 bytes. The input mask CRC32C was `7760a84c`. The output CRC32C was `57a3eade`, retaining 4,316 rings, 29,852 points and 20 rings across the join. The 500 m first-point checks retain 14 additions near El Camino and 22 near Spanish Trail.
* A separate control set retained 1,210 of 1,500 mapped buildings. Seventy of 2,000 synthetic road-aligned rectangles also passed when bypassing the geometric mask. This is why public road and building exclusion must precede the aerial check. The thresholds sacrifice some genuine roofs under shadow, trees or complex surfaces. The control groups do not estimate general accuracy.

## Geometry-only supplement

The optional [preparation function](../src/nevadaroofsprep.blood) is `prepare_nevada_roofs()`. Run it in an external directory containing the registered `Nevada.geojson`, `nevada-latest.osm.pbf` and `naip/` inputs. It reads only local files. The dedicated `Survey.hacienda` flag selects the union window with valley tags and relation handling. It defaults to false on all existing bakes. This pass pins the Nevada PBF to 124,670,407 bytes, CRC32C `2aefa508` and timestamp `1798320081`. The survey must contain the church outline and have no way IDs in the reserved source range.

The function returns zero for a newly written or byte-identical `nevada-roofs.bin`. It returns three for missing or changed data or a conflicting existing cache. It validates the supplement before calling the shared atomic map writer. No source image, colour, personal information, local state or raw data belongs in the repository. Keep the generated supplement outside Git and credit the original data sources with redistributed map data.

The [reader](../src/nevadaroofssupplement.blood) accepts `read_nevada_supplement(file, stamp)` or `nevada_supplement(bytes, stamp)`. Supply the active map timestamp. A valid result is a separate, untranslated survey with the original ordered IDs and closed `.Tower` ways. New input data, changed registration or a changed timestamp require another verification pass. Never add these ways more than once to a survey.

| MWRF v1 element | Little-endian layout |
| --- | --- |
| 32-byte header | ASCII `MWRF`, version 1 as u32, OSM timestamp as u64, way and point counts as u32, source GeoJSON and decoded mosaic CRC32C as u32 |
| Per way | One-based statewide ordinal as u32, closed point count as u8, then one fewer coordinate pair than that count |
| Each coordinate | u32 encoding the nearest integer to `(value + 4000) × 100000` in untranslated source samples, x before y |
| Trailer | CRC32C of all preceding bytes, pinned to `2cc42aff` |

Readers check source registrations, the 225,904-byte length, 4,316 ascending ordinals, 29,852 reconstructed points, geometry bounds and the exact terminal offset. They restore the omitted closing vertex from the first coordinate. An independent encoder reproduced every byte. Two consecutive native guarded preparations completed in 4.90 and 4.96 seconds on the test Mac. All 29,852 corners round-tripped within 0.00000501 source samples per axis and 0.000023 local metres.

In the original sheet layout 2,071 rings lie wholly west, 2,167 wholly in the valley, 20 cross that join, 49 lie wholly south, two wholly north and seven cross the south/valley edge. Account for those seven before enabling a single side of the latter join. Check both ground and solar cuts against the same registered survey.

## Optional Linux district bake

The ordinary preparation flags continue to use only the PBF, even if an outline cache sits beside it. `--nevada-roofs-prepare` builds the supplement. `--district-prepare` explicitly requires it and generates a matching map set. Both commands run offline on the two native hosts without artwork, a window or a live data feed.

Use the [Linux build dependencies](../README.md#build) plus curl, unzip and GNU coreutils. Allow space for the existing native build and about 1 GB of separate preparation files. Use an empty directory outside the repository. The [dated Geofabrik extract](https://download.geofabrik.de/north-america/us/nevada/nevada-261226.osm.pbf) is subject to archive rotation. Keep a matching local copy when available. A newer daily extract requires another registration.

```sh
set -eu
repo=$(pwd -P)
work=$(mktemp -d)
blood build --release -o "$work/projector"
cd "$work"
mkdir naip
curl -fsSL --max-filesize 124670407 -o nevada-latest.osm.pbf \
  https://download.geofabrik.de/north-america/us/nevada/nevada-261226.osm.pbf
curl -fsSL --max-filesize 39893988 -o Nevada.geojson.zip \
  https://minedbuildings.z5.web.core.windows.net/legacy/usbuildings-v2/Nevada.geojson.zip
sha256sum -c <<'SUMS'
9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25  nevada-latest.osm.pbf
5a6a9e51368e427d0e9c6b5485cb40c77af89be167319ffe46f824c15feefe0c  Nevada.geojson.zip
SUMS
unzip -n Nevada.geojson.zip Nevada.geojson
echo '0d99e0dd66a799d615689447e3f5014bff2f349cce0bf51fd105a1e69c39492b  Nevada.geojson' | sha256sum -c -

url=https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/exportImage
while read -r id stem width bbox rgb nir
do
  rule=$(printf '{"mosaicMethod":"esriMosaicLockRaster","lockRasterIds":[%s]}' "$id")
  for plane in rgb nir
  do
    if [ "$plane" = rgb ]
    then
      bands=0,1,2
      format=png24
      size=$rgb
    else
      bands=3
      format=png
      size=$nir
    fi
    file="naip/$plane-$id-$stem.png"
    curl -fsSLG --max-filesize "$size" -o "$file" "$url" \
      --data-urlencode "bbox=$bbox" -d bboxSR=3857 -d imageSR=3857 \
      --data-urlencode "size=$width,2696" -d "format=$format" \
      --data-urlencode "bandIds=$bands" --data-urlencode "mosaicRule=$rule" \
      -d interpolation=RSP_BilinearInterpolation -d adjustAspectRatio=false -d f=image
    test "$(wc -c < "$file")" -eq "$size"
    sleep 2
  done
done <<'TILES'
126223 -5448_-2464_-2000_232 3448 -12833903.57165448,4310184.38704803,-12829638.798273865,4313529.883751636 15400656 5018694
126223 -5448_232_-2000_2928 3448 -12833903.57165448,4313529.883751636,-12829638.798273865,4316876.414541462 17215188 5637416
126220 -2000_-2464_2560_232 4560 -12829638.798273865,4310184.38704803,-12823998.610740338,4313529.883751636 20431782 6688351
126220 -2000_232_2560_2928 4560 -12829638.798273865,4313529.883751636,-12823998.610740338,4316876.414541462 22336526 7453330
TILES
./projector --nevada-roofs-prepare
./projector --district-prepare
./projector --summerlin-prepare
```

The [district pass](../src/nevadaroofsbake.blood) adds 4,258 complete lower-band rings with 29,424 points. The seven south/valley crossings and 51 rings wholly on the older two sheets remain excluded. Both lower-band crops include the same 20 seam crossings. Existing OSM way indices, raised surfaces and marked ground take priority. The ordinary height and colour estimates still apply. Keep the six maps together for [Summerlin](SUMMERLIN.md). The last preparation step uses the same Nevada extract. The viewer has no dependency on the project inputs or the supplemental file.

## Reference and compatibility checks

The reference Mac run took 24.44 s for the map stage. North and south stayed byte-identical, including when standard commands ran beside a valid supplement. The solar correction count changed from 595,797 to 606,490. All 136 sampled registration pixels agreed before and after the solar corrections on both sets, covering Spanish Trail, Lake Sahara, El Camino, Hacienda and Russell.

At `bcacb5d`, native ARM64 Linux with Blood 0.0.22 rebuilt all six files byte for byte from the pinned local inputs used on ARM64 macOS. The Linux replay used the extracted GeoJSON and eight retained exports. It did not repeat the network requests. The supplement is 225,904 bytes. The five runtime files in the order below are 42,467,360, 65,667,108, 87,012,388, 21,286,236 and 84,983,844 bytes, totaling 301,416,936 bytes. Check this MWLW v1 set from the preparation directory before staging.

```sh
sha256sum -c <<'DISTRICT'
5c5964f30ebbac5e54629cec2a4426628f57ea621262c372738d34bcc7289859  nevada-roofs.bin
9b732abd8b2ec3b7478ab7d02cde45d8cf5e1b12ca8a2a3c87f9bebc9e9a44a2  south.bin
b18a7acfe57b28807954fe38f70a2de6f34a3729fff81b392aefd9f1adb01d6d  north.bin
d8daff2dac9dadd4f1afdcbb5be219bc4b41874eace0c2890f8b3618275f3f47  valley.bin
d1c777b9809fc24ebb6658866bb61b2df0fc88cab52f58324ca83c361e3f1d23  sun.bin
207b7aa31768baacd7558df8ada11dd483054f938b5ffb0e5536566f059d483a  west.bin
DISTRICT
```

With the same registered local plates and no recorded feeds, nine cold `--view-proof` runs produced identical 2560 × 1664 PPMs across those hosts. At UTC millisecond `1798401600000`, replay camera pairs `-1052 3038`, `-2014 3222`, `-3014 3840`, `-3013 3841`, `-1735 3095` and `-1734 3095`. Then replay El Camino at `1798420200000`, Spanish Trail at `1798437600000` and the original daytime Spanish Trail view. The final hash matched the first Spanish Trail frame. Two reference SHA-256 values for this renderer are below.

```text
4fdcfdfd6dad5a1f8dbb71640ea729306e88a2d44e07294472715b7e0009d4e0  El Camino daytime
4f37869cfeb93ef86d1edcd77fb42c300f38c396cdf87fc1487feb4631272003  Spanish Trail daytime
```

The [western attachment check](../src/westsolar.blood) runs after survey and file validation, before mutating any sunlight state. Both editions share the OSM timestamp `1798320081`. SUN1 binds the valley file to its solar data. Each side of x = −867 identifies the district edition by the matching reference checksum or at least five of six shared roof heights. This allows an unrelated change at the far boundary. The ordinary reference maps have six zeros. A mixed set leaves the older regions usable and disables the west.

The guarded Mac release reproduced all nine hashes. Both mixed orders failed western attachment, and both complete pairs worked. `--valley-check` passed 120 crop comparisons and 121 redraws. `--west-check` passed 120 crops, 151 redraws and the VGT checks. From the repository root, run `blood test --engine native --release --guard -k 'District roof' -k 'Nevada roofs' -k 'West solar'` for the geometry, precedence and compatibility cases.

For a Summerlin MWLW v2 release, retain the v2 header requirement and wider shared OSM margins. Apply the district pass before cropping west and valley. Rebuild the adjoining Summerlin sheet using that same survey and verify both joins, the six shared heights and the new hashes. The tests cover a changed checksum and header at the attachment step. These v1 hashes do not certify a v2 district bake. For another survey timestamp or changed geometry, remeasure the shared heights and pin both files again. A future format can carry a common edition identifier.

## Deployment

Keep the six runtime files together in a fresh native map directory with the matching viewer and the user's registered plates. Leave the entire preparation directory out of Git. The viewer's `--credits` includes the building sources.

For a Linux browser build, use a fresh, unpublished directory. After the [native preparation](#optional-linux-district-bake) above, the same shell has all the source files for an offline [district package](BROWSER.md#optional-district-roofs). The headless builder verifies the sources, rebuilds the maps in isolation and adds the credits in Help. For automatic retrieval, omit `DISTRICT_INPUTS` and leave `PBF` unset.

```sh
set -eu
site=$(mktemp -d)
"$repo/web/build.sh" "$site"
DISTRICT=1 DISTRICT_INPUTS="$work" "$repo/web/maps.sh" "$site"
for layer in south north valley sun west summerlin
do
  gzip -dc "$site/$layer.bin.gz" | cmp - "$work/$layer.bin"
done
```

Keep the OSM and Microsoft credits, ODbL link and USDA NAIP 2024 acknowledgment in the browser's attribution. Exclude the supplement, raw source files, local artwork, captures and personal state. Test the published viewer's west and valley joins separately. The native render checks above cover neither WebAssembly nor a live deployment.
