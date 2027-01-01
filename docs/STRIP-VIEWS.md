# Strip views across zoom levels

## Wynn Golf Club

![Wynn course and its edge, public survey at 1×](gallery/wynn-course.webp)

The course in the illustrated edition was greener on one side of the
join than the other when zooming out. The wide camera now samples
the joined turf before sunlight and tree cover, preserving the actual
bunkers, paths and turf boundaries. The public still shows the location.
It does not demonstrate the defect in the separate illustration.

At the same daylight instant (1798747200000 UTC ms), the largest measured
red–green step on the affected boundary at field 192 fell from 25.27 to
4.19. Compared 17 widths at daylight, dusk and night, plus 96 paired
moving frames. At 128 and after dark the controls matched. These are
render comparisons on matching maps. Only the public survey appears here.

## The Tropicana work site

Watch the hooks move at the ballpark. The other Mac's [site work](BALLPARK.md)
places the cranes and roof sections by construction phase. The exact
worker, load and lamp schedules are simulated. Each loop uses native
5 × 7 ASCII cells and skips elapsed time. The stills are frames from
the same loops.

**Day shift** · One frame every 1.25 simulated seconds

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="gallery/tropicana-work.webp">
  <img alt="The Tropicana ballpark work site during the day" src="gallery/tropicana-work.gif">
</picture>

**Earlier construction** · One frame every 1.25 simulated seconds

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="gallery/tropicana-three.webp">
  <img alt="A different construction phase at the ballpark" src="gallery/tropicana-three.gif">
</picture>

**Work lights** · Thirty simulated seconds per frame

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="gallery/tropicana-lamps.webp">
  <img alt="The work lights change as daylight fades" src="gallery/tropicana-lamps.gif">
</picture>

## Desert Rose courtyard

Moving the rounded ends of a solar ray independently could change which
roof shaded an entire courtyard every ten seconds. A local ray check now
starts from the actual ground receivers. The adjacent roof and contact
shadows keep their usual paths. The correction runs only on a registered
site during a solar refresh.

Across ten winter transitions 10.4 seconds apart, the six worst cells
went from 21 high-contrast changes to zero. The full 448-cell courtyard
went from 242 to five. Its surrounding ring stayed at 33. The first 1×
frame's mean courtyard luma changed from 139.42 to 139.65. The daytime
comparisons change a maximum of 167 cells at field 128, 60 at 224 and
zero at 256. Outside the site and its sampling margin the paired views
matched. The timing tests in other seasons do not establish equivalent
visual results there. At intermediate zooms allow the detailed pages
to settle before comparing two pans.

The [gallery manifest](../tools/gallery.sh) contains the four cameras,
timestamps, intervals and poster frame numbers. Regenerate with the
public numerical survey and run the [ASCII checks](DEVELOPMENT.md#ascii-gallery).
