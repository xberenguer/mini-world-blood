# Adding a site to the valley survey

<a href="https://xberenguer.github.io/mini-world-blood/#view=1783188021568,4195,3805"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/silver-tray.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/silver-tray.gif?v=vegas1" alt="A guest carries a tray across the Silverton pool deck." width="490"></picture></a>

[Visit the Silverton deck](https://xberenguer.github.io/mini-world-blood/#view=1783188021568,4195,3805) · The covered part of the route hides the guest before the tray comes into view.

[Shared site helpers](../src/valleysite.blood) handle small relief
models and outdoor spaces on both bands of the map.
[Silverton](SILVERTON.md) uses one for the hotel, pool and canopy.

1. Establish a geographic centre. `site_origin(latitude, longitude)`
   gives its world position in half-samples. In this coordinate system
   a unit corresponds to one pixel on the 2560 × 1664 output.
   `site_point` takes east, north and height in metres from that origin.
   `site_base` inverts a position on the ground. `site_inside` takes a
   sequence of east/north pairs in decimetres and a query in metres.
2. Select a few stable interior patches. Call `site_stamp` after valley
   validation. It reads daytime pixels on the eastern or southern band,
   taking top-left x/y pairs, width and height in whole map samples.
   Reject unknown fingerprints and keep the ordinary map. Check real
   sites on both map versions before accepting their registration.
3. Build a temporary row-major raster of `SiteTone` values at half-sample
   spacing, including a transparent border. Both colors zero means
   transparent. Keep the uppermost surfaces and record any visibility
   masks needed by the moving elements. Pass the raster, world top-left
   corner, width and estimated sample count to `site_palette`. It stores
   only covered cells at the four possible camera alignments.
4. Cull against `pan.valley` and the bounds. Inside `district_view`,
   paint the palette with `site_ground` after the terrain snapshot and
   before moving traffic or time-release copies. The function marks
   its touched groups for restoration. Apply native details with normal
   damage tracking before `district_details` so aircraft remain above them.

For sites close to roads, a covered source sample can still influence an
entire five-by-seven character across the kerb. The optional
[cell guard](../src/valleycells.blood) rejects those samples. Before
discarding the raster, call `site_cells(palette, tones, x, y, width)`.
Keep its result and pass it as the last argument to `site_ground_cells`
in place of the ordinary `site_ground` call. Each sample holds a bit for
every phase of the character grid. A bit is set only when every pixel of
every affected character lies within the opaque site. Native details can
still follow the boundary exactly.

The [shared checks](../src/valleysitetests.blood) exercise joins, odd
origins, negative camera coordinates and projection. A site also needs
a before/after comparison covering all four camera alignments, clipped
edges, warmed and fresh renders and its visible schedule transitions.
