# Harry Reid runway pavement

<a href="gallery/landing.webp"><img src="gallery/landing.webp" alt="A jet over the runway at Harry Reid International Airport"></a>

Follow the jet onto runway 1L in the replay to check the dark tire marks against the pale concrete.

The clearest clue from the Strip is the dark landing wear inside pale concrete.
It stays broad through much of 1L/19R. On 1R/19L it almost disappears between
the two landing zones. The [daylight finish](../src/klaswest.blood) follows those
different profiles and the measured paint locations. The [aircraft, taxi moves
and lights](AIRPORT.md) keep their existing geometry and timing.

## Coverage

Distances in this table start at each physical pavement end on the west or
south side. All four runways are 150 ft wide. Mixed boundary samples keep
their original finish.

| Runway | Reviewed section, ft | Landing thresholds displaced, ft | Visible check |
| --- | ---: | --- | --- |
| 1L/19R | 0–9,770 | 586 and 783 | Three, two and one-bar touchdown groups on the 1L approach only |
| 1R/19L | 0–9,769 | 490 and 877 | The 1R designation follows the 8L crossing |
| 8L/26R | 0–14,835 | 2,459 and 1,399 | Two crossings before the 8L keys, a narrow worn track approaching 26R |
| 8R/26L | 0–10,526 | Neither | Stronger, broader rubber beyond the 26L aiming marks |

Each end has twelve threshold stripes, called keys. The letter is nearest
the keys, then the number. Both are about 60 ft long. Most pairs begin
210 and 290 ft past the threshold. The 1R pair starts around 445 and
525 ft to clear the crossing. The ground paint may resolve to only a few
characters in the shared ASCII grid.

### Eastern approaches

Measure west from each FAA landing threshold. The 26R bar is at station
13,436 ft from the physical 8L end. The 26L bar is at 10,526 ft from 8R.
The extra gap after the 26L bar carries through the markings below.

| Feature | 26R, ft | 26L, ft |
| --- | --- | --- |
| Threshold stripes | 20–170 | 30–180 |
| Letter and number starts | 210, 290 | 220, 300 |
| First centerline dash | 390 | 400 |
| Three bars per side | 520 | 530 |
| Aiming pair | 1,020–1,170 | 1,030–1,180 |
| Two bars per side | 1,520 and 2,020 | 1,530 and 2,030 |
| One bar per side | 2,520 and 3,020 | 2,530 and 3,030 |

Four arrowheads precede the 26R bar. Five center arrows are distinguishable
farther east, starting about 95 ft before the bar at 200 ft intervals.
The remaining displacement keeps the measured wear. Two shorter dashes
flank a roughly 64 ft gap at the midpoint between the 8L and 26R landing
thresholds. The 8R/26L centerline has a continuous dash there.

Three straight taxiway sections use the 1L axis from 1,000 to 9,000 ft.
Looking north along 1L, the offsets are [643 ft left](https://www.openstreetmap.org/way/480508875),
[402 ft left](https://www.openstreetmap.org/way/183054090) and
[397 ft right](https://www.openstreetmap.org/way/183050005). Each search
extends 29 ft either side of its own line. Only bare taxiway concrete can
change. The finish fades over 180 ft at either end. Curves, apron lanes,
holds, taxiway centerlines, shoulders, infields, buildings and fixtures
remain outside this treatment.

## Evidence and limits

* The [FAA NASR airport tables effective December 24, 2026](https://www.faa.gov/air_traffic/flight_info/aeronav/Aero_Data/NASR_Subscription/2026-12-24/)
  list grooved concrete for all four LAS runways. Compare the LAS entries in
  `APT_RWY` and `APT_RWY_END` with [the axes](../src/klas.blood) and
  [the existing runway model](../src/runways.blood). Projecting the published
  end and displacement coordinates onto those axes in UTM zone 11N gives
  less than 0.5 ft of station difference at each end. The
  [FAA marking guide](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_3.html)
  distinguishes threshold, aiming, touchdown and displacement paint.
  The FAA identifies 26R and 26L as precision ends. [AC 150/5340-1M,
  change 1](https://www.faa.gov/documentLibrary/media/Advisory_Circular/150-5340-1M-Chg-1-Airport-Markings.pdf#page=45)
  describes both the 20 ft and older 30 ft stripe offsets. The model
  follows the spacing visible at each end.
* The [USDA NAIP survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  uses rasters 126219 (`m_3611563_ne_11_060_20240516`) and 126216
  (`m_3611564_nw_11_060_20240516`), captured May 16, 2024 at 0.60 m.
  The second covers the last part of the 26R displacement. Resurfacing,
  fresh paint and rubber removal since then are unverified. Recheck against
  the next dated aerial before carrying the finish forward.
* The parallel taxiway lines and apron exclusion use the December 26,
  2026 Nevada extract, geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
  No imagery, individual aircraft observations or source maps are needed
  at runtime.

For a repeat survey, sample the RGB bands at 2 ft intervals in runway
coordinates. Center the photographic cross sections on the observed edge
stripes. The registration adjustment was about 2 ft left on the eastbound
axes and 6 ft left on the northbound axes. The observed 26R and 26L bar
starts lie roughly 4–6 ft west of the FAA stations. Reference the paint
spacing to the bars. Keep the shared FAA axes for drawing and movement.

Every 500 ft take a 320 ft window. Compute brightness as
`(54 R + 183 G + 19 B) / 256`. Use the median 34–68 ft from center below
235 for the concrete reference. Record its difference from the medians at
5–17 and 24–28 ft on both sides combined. Interpolate between the stations,
holding the last observation to the physical end. On the new eastern
sections also measure the median loss at 34–40 ft excluding paint above
the cutoff. At station 8,500 on 8R that loss is 63 levels. It falls to
9 by station 9,500. Fade the measured fringe to zero at 46 ft.

For the dash contrast, subtract the mean at ±2 ft from the center sample.
In each 430 ft window compare the median result on dashes and in gaps,
allowing a 5 ft registration shift. Negative excess counts as zero. Blend
from a quarter of the normal paint strength to full strength at 14 levels
on 8L/26R and 25 on 8R/26L. The 26R inner keys and designation are also
faint in this image. The pale outer keys retain full contrast. These
display weights are estimates. For the taxiway table
use 1,000 ft spacing, a 700 ft window and the 18–30 versus 6–16 ft bands.
The displayed palette, softened differences, grain and small stroke widths
are approximations. Faint individual dashes and rubber edges are unresolved.
This illustration cannot establish runway availability or clearances.

## Integration and checks

Call `klas_west_prepared(mut map.light,map.solar,map.survey_time,south_crc,map.gates.fitted)`
once after `klas_prepared` in the native loader. The two recognized south
checksums are `2135795e` and `08520df3`, each with its own north and valley
headers. Keep the original gate registration, SUN1 receiver bits and four
daylight subsamples. A missing grid, wrong edition, closed receiver or
changed material skips the affected work. No night plane, shadow mask,
fixture, flight or survey file is writable through the hook. The final
shared ASCII pass and sun exposure still apply. There is no new frame loop.

The south plate ends at world column 3356. The easternmost pavement
corner is at x 3249.90. A conservative world crop for the full finish is
`[1626,3252) × [460,1320)`. Subtract `MAP_LEFT` from x for south buffer
indices. The wide plate should sample the finished daylight array before
area filtering. Keep the registration and per-sample checks in one place.

An independent numerical check on both prepared source pairs predicted
61,525 changed runway samples and 5,133 taxiway samples, all distinct.
The 8L/26R and 8R/26L totals are 19,868 and 14,488. The seven bands
cleared all 24 mapped aprons in the expanded survey. For each
changed taxiway sample all four subsamples cleared the existing centerline
paint radius of 1.38 half-samples. At the 66,658 source locations mean
daylight brightness moved from 122.1 to 135.2, standard deviation from
26.7 to 20.3 and peak from 244.0 to 218.5. These are pre-composite estimates.
Recheck any district overlays separately. Overriding bare taxiway slabs
can hide the original texture even when centerline paint remains visible.
The [Blood tests](../src/klaswesttests.blood) use sparse synthetic receivers
with measured colors.

Run `blood test --release --guard -k 'KLAS west'`, then the surrounding
KLAS tests and the prepared binary's `--ascii-check` and `--road-check`.
Compare matched still and moving captures at fields 128 and 220. Use camera
`2682 1533` for the [1L landing](AIRPORT.md) at `1798402811600` UTC ms,
`2960 1618` for the crossing and `2260 380` for the northern thresholds.
Use `4062 784` to inspect the former joins at stations 4,500 and 3,000
through to the eastern ends. A calculation with the shared font at 128
compared outer concrete cells 36–58 ft off center in 200 ft windows.
The median cell brightness at stations 3,900 and 4,700 on 8L was about
139 and 102 before the extension and 140 at both stations afterwards.
At 2,400 and 3,200 on 8R the medians changed from 135 and 108 to 137
and 139. This check uses the daylight plate without atmospheric effects.

At `4803 372`, compare the modeled 26R
touchdown at `1782928817000` with the parallel 26L threshold. Their
world centers are (3125.86, 545.20) and (3207.25, 604.85).
Check `1782068400000`, `1798419000000` and `1798437600000` for daylight,
dusk and night. Inspect the taxi centerlines, aircraft shadows, hold paint
and approach flashes through a seek and a zoom reversal. Verify the
unchanged night view and compare load time and frame gaps before release.

The native loader, browser stream and distant overview have separate
integration paths. Verify each before claiming coverage. LAX and Barcelona
need their own dated pavement profiles and registration checks. No KLAS
station, local marking position or wear value transfers to another airport.
