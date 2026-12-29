# Lake Mead ground materials

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797364800000,22136,-16342"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-callville-noon.webp?v=28r2" alt="Daylight on Callville Bay and the shoreline around its marina." width="690"></a>

Compare the public shoreline with the optional material grids below.

Hemenway and Callville use two optional, independently checked native
grids. Keep the original [ridge](TERRAIN-BUILD.md), the [LMD1 shore
correction](../tools/terrain/mead.py) and both MGD1 files outside Git.
The [packer](../tools/terrain/meadground.py) takes private measured
attributes. Use `--ridge-grid` for each. The decoder accepts only the
4×2 source pitch. Filenames are case sensitive.

| File | Bytes | CRC32C | u,v origin | Knots |
|---|---:|---|---|---|
| `H-ridge.bin` | 3,943,206 | `b62c8e10` | 7552,2816 | 641×1025 |
| `C-ridge.bin` | 1,481,766 | `9b7a0e52` | 7488,1152 | 385×641 |

* Hemenway SHA-256 `ea4cc8ea29d6eb822965f19fdad04ba01369b486a36a8fd4d8710db337a6fb19`
* Callville SHA-256 `470784f57261b9a29a24323c8ac4d66104911ed0e129d53a224b8bb83a91d2b4`

## Native integration

Load once after `ridge.bin` passes CRC32C `c44aa639` and `mead.bin`
passes CRC32C `6cc13521` and applies successfully. Leave each missing or
incompatible material vector empty. Never change the validated ridge
during this step. Select rows once per 256×256 source tile. Adjacent
tiles read identical guard records. Internal edges taper to zero over
about 105 m. The east edge of Hemenway reaches the map limit.

For daytime ridge knots, `mead_surface` takes the original height in
metres, land class, 12-bit soil code, season and gradients. The unlit
mineral tone includes its own gain. Retain vegetation and snow, then
apply the existing solar incidence and height visibility once. The
derivatives are positive uphill east and north. A missing pair leaves
the original derivatives intact. The variation byte measures existing
dispersion and needs no additional noise. Night keeps the original
exposure. Road, basin, dock, building and ASCII passes remain downstream.
Use matching regional overviews for the cold camera path.

## Evidence and limits

* [USGS 3DEP](https://www.usgs.gov/3d-elevation-program) 1 m terrain
  from Lower Colorado B18, Clark County B22, Las Vegas A16 and Southern
  D23. Gradients use a 5 m smoothed surface within one survey. Withhold
  grades at hydroflattened water and its immediate margin. No inferred
  bathymetry. Allow about 3 m relative alignment uncertainty against the
  older regional heights at Callville.
* [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  May 16 and 19, 2024. Trimmed neighborhood measurements from individual
  locked footprints contribute on previously exposed ground. Their
  contribution fades to zero by 330 m.
* Contains modified Copernicus Sentinel data (2026). [Sentinel-2
  L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a)
  December 10, 15, 22 and 25, tiles 11SPV and 11SQA. Repeated visible
  and near-infrared observations support pooled brightness and color.
  Local aspect fits reduce acquisition lighting. Residual shading and
  mixed surfaces remain possible, especially within 10–30 m of water.
  Recheck the mask, grade support and registration on a new survey.

## Checks

Run `blood test --release --guard -k "Mead ground"`. The existing shore
and night relief tests cover separate paths. At display (24400,−8500)
the unlit dry mineral is (176,158,138). At (26492,−8800) it is
(229,203,177), without a new gradient. At the same X, check zero weight
at Y −8840 and dry ground at −8820. Callville (23600,−15740) is dry,
(23680,−15520) stays wet and (23796,−15672) retains dock clearance.
These are inputs before vegetation, live lighting and glyph selection.
