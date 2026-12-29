# Floating docks on Lake Mead

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797291000000,22136,-16342"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-callville.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-callville.gif?v=28r2" alt="Daylight leaves the floating slips along the shore of Callville Bay and warm dock lights appear." width="840"></picture></a>

[Watch dusk at Callville Bay](https://xberenguer.github.io/mini-world-blood/#view=1797291000000,22136,-16342) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-callville-view.webp?v=28r2) · 96 seconds per frame · Dec 14, 2026 · 3:30 PM PST

The two dock layouts use the December 2026 regional survey.
At noon look for pale combs of covered and open slips. After dark,
small warm points pick out the paths between them.

| Place | Pan in display pixels | Suggested whole-cell crop |
| --- | --- | --- |
| Hemenway Harbor | `25032 -9710` | `304 85 144 63` |
| Callville Bay | `22136 -16342` | `242 80 112 47` |

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797364800000,25032,-9710"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-harbor-noon.webp?v=28r2" alt="The long rows of floating slips at Hemenway Harbor seen across the exposed shoreline." width="840"></a>

[Hemenway Harbor by day](https://xberenguer.github.io/mini-world-blood/#view=1797364800000,25032,-9710) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-harbor-noon.webp?v=28r2) · Dec 15, 2026 · 12:00 PM PST

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797303600000,25032,-9710"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-harbor-night.webp?v=28r2" alt="Small dock lamps at Hemenway Harbor stand out against Lake Mead at night." width="840"></a>

[Hemenway Harbor at night](https://xberenguer.github.io/mini-world-blood/#view=1797303600000,25032,-9710) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-harbor-night.webp?v=28r2) · Dec 14, 2026 · 7:00 PM PST

Compare December 15 at noon PST (`1797364800000` ms UTC) with
December 14 at 7 pm PST (`1797303600000`). At Hemenway look right
of center. The long rows of Las Vegas Boat Harbor give way across
a gap to the angled slips of Lake Mead Marina. The camera sits
back from the eastern edge to fit both. At Callville follow the
diagonal line of open slips up toward two pale roofs.

## The boats that stayed at the dock

<a href="https://xberenguer.github.io/mini-world-blood/#view=1796522400000,25032,-9710"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-dockside.webp?v=28d1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-dockside.gif?v=28d1" alt="Four rows of colored lights shimmer on the water as a visitor in turquoise walks up the narrow dock." width="690"></picture></a>

[Walk up the dock](https://xberenguer.github.io/mini-world-blood/#view=1796522400000,25032,-9710) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-dockside-view.webp?v=28d1) · 5.04× speed · Dec 5, 2026 · 6 PM PST

Choose **Mountains & Lake Mead → Hemenway Harbor**. Look three quarters
of the way across the frame, just below center. Follow the fleck of
turquoise up the narrow walkway to the left of the channel. The boats
stay put while their colors ripple below the bows.

The [organizer's rules](https://boatinglakemead.com/paradeoflights-join/)
kept the 48th Parade of Lights at the front of Lake Mead Marina. The
[viewing guide](https://boatinglakemead.com/paradeoflights-viewing/)
lists 4–7 PM on December 5. It gives two voting start times, 4:30 and
5 PM. This replay covers dockside viewing only. It skips the vote and
awards. The display runs once on that date and does not repeat annually.

| Pacific time on December 5 | UTC milliseconds | What to look for |
| --- | --- | --- |
| [3:30 PM](https://xberenguer.github.io/mini-world-blood/#view=1796513400000,25032,-9710) | `1796513400000` | Plain rows of slips |
| [4:30 PM](https://xberenguer.github.io/mini-world-blood/#view=1796517000000,25032,-9710) | `1796517000000` | Colored lights at twilight |
| [6 PM](https://xberenguer.github.io/mini-world-blood/#view=1796522400000,25032,-9710) | `1796522400000` | Visitors, lit boats and reflections |
| [7 PM](https://xberenguer.github.io/mini-world-blood/#view=1796526000000,25032,-9710) | `1796526000000` | Ordinary harbor lights |

The [simulation](../src/valleydockside.blood) uses the December 10 and 15
dock positions below as an estimate for December 5. The 13 participating
boats, their assigned slips, decorations, switch times and visitors are
illustrative. A visitor walks at about 1.1 m/s, stops for 24 seconds
and turns back. The water reflects more color as daylight fades. The
operator's notice establishes neither actual attendance nor lights-out.

On a [prepared map](VALLEYWORK.md#download-prepared-data), capture the
same minute at `25032 -9710`. The clip uses cells `378 123 46 23`.

```sh
./projector --mountain-proof 1796522400000 25032 -9710
./projector --mountain-sequence 1796522400000 25032 -9710 145 420 1890 860 230 161
```

The [checks](../src/valleydocksidetests.blood) cover the date, dry knots,
walkway, reflected light and cropped edges. On one Mac, 63 views matched
when repeated and redrawn from scratch, including a rewind and one-pixel
pans. At 6 PM, 94 cells in the harbor crop changed from `e83ae53`. At
7 PM the same crop matched the earlier build. Recheck the berth positions
after a shoreline update. Next, check seasonal activity in a
[Henderson neighborhood park](OUTERHOMES.md#past-college-drive).

## Location evidence

* The [National Park Service](https://www.nps.gov/places/las-vegas-boar-harbor.htm)
  places Las Vegas Boat Harbor at Hemenway. The
  [operator's directions](https://boatinglakemead.com/map-to-lake-mead/)
  lead to both marinas via Hemenway Harbor Road and Horsepower Cove
  Road. The old marina site farther up the coast is excluded.
* [Callville Bay](https://www.nps.gov/places/callville-bay.htm) is
  reached via Callville Bay Road. Its [slip operator](https://callvillebay.com/slip-rental-information/)
  and [September 2026 coverage of the moving docks](https://www.azfamily.com/2026/09/28/receding-lake-mead-water-levels-keep-callville-bay-marina-constantly-move/)
  explain why a fixed address alone cannot locate a floating pier.
* © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0. The Nevada extract supplied the harbor identities and
  approximate alignments. See ways [540039225](https://www.openstreetmap.org/way/540039225),
  [240681379](https://www.openstreetmap.org/way/240681379),
  [1218150152](https://www.openstreetmap.org/way/1218150152) and
  [1086445572](https://www.openstreetmap.org/way/1086445572).

Contains modified Copernicus Sentinel data (2026). We used the
[Sentinel-2](https://sentiwiki.copernicus.eu/web/s2-mission) Level-2A
red and near-infrared bands at 10 m resolution from the same two
passes as the shoreline survey. Both T11SQV at Hemenway and T11SQA
at Callville use S2C on December 10 at 18:29:52 UTC and S2B on
December 15 at 18:30:20 UTC.

We looked for continuous rows of bright samples in both passes,
using reflectance of at least 0.04 in each band over survey water.
We approximated their axes with 38 short segments at Hemenway and
14 at Callville. All 2,044 positions along those centerlines fall
on survey water and within four signed map samples of a qualifying
return. These are repeated positions along strokes, including joins.
A bright sample can include more than one boat, a roof or a walkway.
The berth counts, individual boats, colors, roof widths and artificial
lights are simulated. The arrangement stays fixed across calendar
dates. Recheck both harbors when refreshing the shoreline or after
a reported move. This layer makes no claim about launch availability.

Seven short strokes now bridge gaps along those same bright rows. Five
are at Hemenway and two at Callville. Their centerlines meet the same
reflectance threshold in both bands on both dates. The shortest join
measures about 8 m and the longest about 59 m. These are visual estimates.
The 10 m samples cannot resolve individual walkways. The central water
gap at Hemenway stays open. The joins add no lamps or reflections.

## Scale and light

The dock endpoints stay registered to the December observations. For
every sample we invert the city projection and measure distance along
the dock and across the water in metres. Two rows at different bearings
now have the same spacing in the ground plane. A right angle on the lake
can look acute on screen. Adjacent roofs, edges and boats follow the
same basis. Gaps between surveyed rows are retained.

The [operator's Hemenway moorage list](https://boatinglakemead.com/moorage-info/)
includes 10- and 12-foot slips and wider covered berths. Open slots use
a modeled pitch of 4.65 or 5.7 m including part of a finger or clearance.
A pair of boats can share one printable cell. Four sub-samples per
map sample resolve small hulls against their actual water background.
Slot sizes, occupancy and colors are examples. The scaled strokes at
Callville use the same rendering convention, with no individual berth
assignments. See the [Callville slip information](https://callvillebay.com/slip-rental-information/).

The illustrative covers stand about four metres above the lake. Their
casts move with the sun at each marina, soften near the horizon and
disappear at night. Roof pitch, railings and shaded openings are local
construction details. The marina does not move with a replay's lake level.

### Older footprints and shore access

The [National Park Service photographs](https://www.nps.gov/lake/planyourvisit/changing-lake-levels.htm)
show the separate Hemenway dock fields and the long Callville headwalk
on June 20, 2026. They help distinguish open berths and large light
roofs. The December alignment takes precedence after the autumn moves.
A floating walk is never a driving connection.

At Hemenway the terrestrial survey also holds six older, partly offset
building shapes under the observed dock field. At the pinned editions,
2,669 roof samples and 651 height samples fall in those wet footprints.
The water check retires their old heights along with the surfaces. The
separate small structure nearer land and dry knots remain. Check these
counts on a survey refresh. Ordinary lamp reflections use six existing warm
bulbs with clear water beneath them. The short ripples are simulated
after the current tile is copied, with phase shared across cameras.

## Integration and checks

Call `valley_harbors(mut out,x,y,sky,raw)` on each completed
256 by 256 relief tile before cutting out the city and converting to
ASCII. Pass the signed source origin, the regional sky for this minute
and the survey starting at the first guard record. Only five aligned
tiles intersect. Every mark, including lamps, hull edges and projected
shadows, requires the nearest knot to have water class 7.

The release tests cover wet and dry masks, off-map inputs, matching
section edges, an offset crop, bright and dark palettes, ground-plane
right angles and a changing solar vector. Check both harbor cameras
above. Pan across the angled open slips on the right at Hemenway and
the joined center walk at Callville. Compare a morning, an afternoon
and a night at the same pan before refreshing the shoreline.
