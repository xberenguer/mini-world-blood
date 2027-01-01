# Harry Reid west runway pavement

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
| 8L/26R | 0–4,500 | 2,459 and 1,399 | The approach crosses both northbound pavements before the 8L keys |
| 8R/26L | 0–3,000 | Neither | A darker roll area beyond the 8R keys |

The two eastbound sections blend back to the prior map over their last
650 ft. The 26L and 26R ends remain on the original survey. The six reviewed
ends retain twelve threshold stripes. Approaching aircraft see the letter
nearest the stripes, then the number. Most pairs begin about 210 and 290 ft
past the threshold. The 1R pair begins about 445 and 525 ft past it. Each
stencil is about 60 ft long. On the ground grid these may read as a few
painted cells. They never use an overlaid text font.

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
* The [USDA NAIP survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  is raster 126219, `m_3611563_ne_11_060_20240516`, captured May 16, 2024
  at 0.60 m. The measurements describe that observation. Resurfacing,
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
axes and 6 ft left on the northbound axes. Apply it only to the observations.
Keep the shared FAA axes for all drawing and movement.

Every 500 ft take a 320 ft window. Compute brightness as
`(54 R + 183 G + 19 B) / 256`. Use the median 34–68 ft from center below
235 for the concrete reference. Record its difference from the medians at
5–17 and 24–28 ft on both sides combined. Interpolate between the stations,
holding the last observation to the physical end. For the taxiway table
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

An independent numerical check on both prepared source pairs predicted
36,916 changed runway samples and 5,133 taxiway samples, all distinct.
All seven search bands cleared the 11 nearby mapped aprons. For each
changed taxiway sample all four subsamples cleared the existing centerline
paint radius of 1.38 half-samples. At those 42,049 source locations mean
daylight brightness moved from 124.4 to 135.3, standard deviation from
27.1 to 20.8 and peak from 244.0 to 218.5. These are pre-composite estimates.
The [Blood tests](../src/klaswesttests.blood) use sparse synthetic receivers
with measured colors.

Run `blood test --release --guard -k 'KLAS west'`, then the surrounding
KLAS tests and the prepared binary's `--ascii-check` and `--road-check`.
Compare matched still and moving captures at fields 128 and 220. Use camera
`2682 1533` for the [1L landing](AIRPORT.md) at `1798402811600` UTC ms,
`2960 1618` for the crossing and `2260 380` for the northern thresholds.
Check `1782068400000`, `1798419000000` and `1798437600000` for daylight,
dusk and night. Inspect the taxi centerlines, aircraft shadows, hold paint
and approach flashes through a seek and a zoom reversal. Verify the
unchanged night view and compare load time and frame gaps before release.

The native loader, browser stream and distant overview have separate
integration paths. Verify each before claiming coverage. LAX and Barcelona
need their own dated pavement profiles and registration checks. No KLAS
station, local marking position or wear value transfers to another airport.
