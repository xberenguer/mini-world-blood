# Floating docks on Lake Mead

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797291000000,22136,-16342"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-callville.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-callville.gif?v=28r2" alt="Daylight leaves the floating slips along the shore of Callville Bay and warm dock lights appear." width="840"></picture></a>

[Watch dusk at Callville Bay](https://xberenguer.github.io/mini-world-blood/#view=1797291000000,22136,-16342) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-callville-view.webp?v=28r2) · 96 seconds per frame · Dec 14, 2026 · 3:30 PM PST

These are static, December 2026 landmarks for the regional relief map.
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

## Integration and checks

Call `valley_harbors(mut out,x,y,light,raw)` on each completed
256 by 256 relief tile before cutting out the city and converting to
ASCII. Pass the signed source origin, daylight from 0 to 256 and the
survey starting at the first guard record. Only five aligned tiles
intersect. Every mark, including lamps and hull edges, requires the
nearest knot to have water class 7.

Four targeted release guards cover wet and dry masks, off-map input,
day and night colors, odd cuts and neighboring tiles. A separate
local Blood probe used the actual December survey mask, a uniform
water backdrop and the shared `convert` and `ascii_frame` functions.
Each of the two cameras and a shifted crop passed at light 0, 128,
256 and back to 0, including repeated draws. Across the two harbors
the probe found 7,209 and 1,584 changed source samples respectively,
all on water. The five active tiles took about 4 to 65 microseconds
each on a shared Apple silicon Mac, excluding the surrounding map
and glyph conversion. This isolated check leaves integrated city and
platform verification to the regional build.
