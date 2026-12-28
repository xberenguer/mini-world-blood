# Outer valley streets

The [neighborhood supplement](OUTERHOMES.md) uses the same integer street samples to reject overlapping structures. Daylight asphalt now preserves a worn shoulder along the surveyed width. The separate [I‑11 simulation](OUTERHOMES.md#past-college-drive) runs near College Drive and Horizon Drive.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798479000000,14916,-2576"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-henderson.webp?v=28r2" alt="The street grid around the mapped center of Henderson." width="840"></a>

[Explore Henderson](https://xberenguer.github.io/mini-world-blood/#view=1798479000000,14916,-2576) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-henderson.webp?v=28r2) · Dec 28, 2026 · 9:30 AM PST

The optional VST1 companion adds about **4,221 km** of mapped centreline to the [mountain study’s main roads](MOUNTAINROADS.md). It covers the area outside the [registered city rectangle M](VALLEYPLAN.md). Each section draws streets on the same scale as the main survey. The overlay contains no house numbers, street labels, traffic, intersection rules or destination data.

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), via the [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) of December 26, 2026 at 21:21:21 UTC. Carry the credit with any visible map and the license with a redistributed derived database. The companion uses the same survey as VRD1.

| OSM class | Ways with length outside M | Approximate km |
|---|---:|---:|
| Residential | 21,171 | 3,905.51 |
| Unclassified | 985 | 298.68 |
| Named service | 48 | 16.93 |
| Living street | 2 | 0.20 |

Lengths use the inverse [local projection](../src/mapdata.blood) after clipping to the outer rectangle and subtracting M. Each mapped carriageway counts separately. The selector omits mapped restricted access, driveways, alleys, parking aisles, tunnels and explicitly loose surfaces. Streets that specify no surface receive modeled pavement. OSM coverage, access tagging and widths vary, especially in gated subdivisions. Existing collectors from tertiary up and the special lower-class access ways in VRD1 stay in that pack.

Including shoulder margins, 22,323 candidate ways supply seven usable widths, 1,632 lane counts and 20,684 class estimates. The [preparation code](../tools/valley_streets.py) uses the same width model as VRD1, limiting estimated widths on service and living streets to 5 m when neither width nor lanes are known.

## Regeneration and use

Prepare the [main roads](MOUNTAINROADS.md#preparation-and-checks) first. Then run these commands with the same offline tools. Keep all survey files outside the checkout.

```sh
OSMIUM_POOL_THREADS=1 python3 -B tools/valley_streets.py /path/to/nevada-latest.osm.pbf /path/to/mountain-roads.bin /path/to/mountain-streets.bin
blood test --engine native --guard -k 'Mountain roads' -k 'Outer streets'
```

The 1,665,044-byte file reproduced byte for byte with SHA-256 `009acc00dbc9a9b7d121dcc4cca4590998e6ad8b319199f0c6fbc78756fc0b59`. The first 16 bytes are `VST1` and three little-endian u32 words for the expected VRD1 CRC32C, companion payload CRC32C and payload length. The payload reuses the VRD1 section directory and stroke format. The wrapper prevents accidental substitution of this subset for the main roads.

Bound the optional read by `VALLEY_STREET_MAX`. Call [`valley_streets_valid(streets,roads)`](../src/valleystreets.blood) on attachment, then keep each validated buffer immutable. On failure pass an empty street slice. A single `valley_street_light(mut out,roads,streets,x,y,sun,night)` draws both sorted lists in grade order, with no per-section allocation. An absent companion uses the existing main-road pass. Discard cached sections if switching surveys. The added strokes stop before any registered city sample, including at the four partially shared corner sections.

## Checks

The offline check covered six pinned sections and a fresh regeneration. Independent decoding found 122,478 distinct pieces, including 11,777 crossing section boundaries or touching adjacent sections with their shoulders. All required exterior copies were present. All 142,931 exterior vertex occurrences in the selected ways matched the quantized geometry. The two packs share 7,049 vertices. No whole segment was repeated between them.

The 135,165 records occupy 1,495 sections, 309 without major roads. The busiest section with streets has 499 street strokes. The highest combined count in a street-bearing section is 627. An isolated native pass compared those sections by day on uniform ground. It found 4,102,347 changed exterior samples and zero changed interior samples. Seventeen final ASCII frames exercised daylight, dusk, midnight, movement, a stationary repeat and rewind. Source (−9216, −1280) gained 67,607 road samples by day. The Red Rock control at (−6656, 4096) stayed identical. These tests measure the isolated overlay before full terrain and city integration.

## Bounding the cost on slopes

A long diagonal occupies a fraction of its bounding box. At each row, the [stroke pass](../src/valleyroadink.blood) starts near the extended centreline and allows for both the projected horizontal radius and the possible shift over the vertical radius. It tests the original finite segment inside this interval. Nearly horizontal and short pieces keep the original box.

Two paired native runs alternated the old and new draw order between sections. Each compared every source sample of all 2,768 occupied sections across both packs at day, twilight and night, with varying background and light codes. All 544,210,944 samples per run matched exactly. Across the six comparisons this reduced isolated road shading time by about 33–36% on the test Mac. The 17 final ASCII frame hashes and changed-cell counts also matched. These numbers exclude terrain, caching and presentation.
