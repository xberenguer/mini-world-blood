# Las Vegas neighborhood detail

## Coverage at 1 January 2027

The scan footprint is 401 separate 2 km squares with at least eight mapped roofs per square, in WGS 84 UTM zone 11N coordinates (EPSG 32611). It covers 1,604 km². The finer neighborhood treatment intersects roughly 639.5 km² of that footprint (39.9%). This is the union of the southwest sheet interiors and the district panels, with overlaps counted once. A sheet can contain unmodified blocks. The surveys have different jobs.

* [Pool detection](../tools/terrain/premises/poolfill.py) completed a second pass across the remaining 277 squares. 48,296 candidates yielded 45,728 visible additions. The two passes together contribute 103,605 candidates with drawable water, separate from the hand-traced trial. A candidate is a water-colored aerial shape with geometric checks. A detection can miss a shaded pool, reflect an older layout or mistake a different feature for water.
* [Yards](../tools/terrain/premises/yardlinks.py) apply the block surface treatment to 20 district panels and preserve existing detailed receivers. The pass added 134,706 receivers. Vegetation, paving and roof material are inferred from registered imagery and map features.
* [Marion Earl](../tools/terrain/premises/earl.py) distinguishes painted targets and shade structures from water and the neighboring rooftop panels. [Solar panels](../tools/terrain/premises/solarparks.py) have a separate treatment.
* [Building matches](../tools/terrain/brands/links.py) and [fuel forecourts](../tools/terrain/refuel/forecourts.py) identify likely host buildings. Occupants, vehicle entrances and permission to drive onto a site need independent evidence.
* See [regional airports](REGIONAL-AIRPORTS.md) for civil flight support, simulated activity and gaps.

## Reproduce and check

Keep source imagery, private map extracts, reference frames and generated atlas files outside Git. The [vector clipper](../tools/terrain/premises/prefetch.py) prepares overlapping input windows. Use the same pinned imagery and coordinate system as the source panels. Run the premise, brand and refuel test suites before baking, then compare the four output layers and check daylight, twilight, darkness and a wider view in the desktop renderer.

The [spectrum sampler](../tools/terrain/premises/spectrum.py) processed 1,135,770 sample locations on Buffalo and Spanish West with identical results to the previous implementation. Median computation improved about 5.4×, or 2.2× including image decoding. A full twenty-panel build took 19.84 seconds versus 22.73 seconds on this machine. These timings measure offline preparation. They do not measure animation speed.

### Desktop survey update

The additional 199 panels extend the mapped area by approximately 478.4 km². The desktop pass retains 102,250 pool locations. At I-15 and Spring Mountain the junction treatment adjusts 3,359 existing ground samples. The Mojave High School pass adds 4,073 campus samples.

The curved Resorts World wall uses its original color to distinguish glass from foreground occlusion. The terrain compiler excludes 1,732 intersecting samples plus 63 surrounding samples used by fractional pans. Of the 1,732 intersections, 269 lie on the animated display. The exclusion follows the crown and preserves adjacent ground. The rebuilt city layer contains 36,019,832 samples. Run the glass reservation, home junction and Mojave campus tests in tools/terrain/premises when changing these boundaries.
