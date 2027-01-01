# How long aircraft stay at LAS

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798653900000,3848,288"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/gate-stays.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/gate-stays.gif?v=vegas1" alt="Time lapse of aircraft occupying and vacating a diagonal row of Harry Reid gates from morning into night" width="740"></picture></a>

[Open the morning view](https://xberenguer.github.io/mini-world-blood/#view=1798653900000,3848,288) · Each frame advances ten minutes. Follow one bridge from 10:05 a.m. to 11:05 p.m. as different aircraft park there.

The [57 surveyed parking positions](AIRPORT.md#aircraft-at-the-surveyed-stands) now fill through the evening and empty in a morning rush. Most daytime visits last about an hour. A jet can spend the night at its bridge, with occasional service visits. These are simulated stays in both offline and live views. A nearby aircraft report takes visual priority.

At camera **(3848, 288)**, compare December 30, 2026 at **10:05 a.m. Pacific** (`1798653900000` ms) with **11:05 p.m.** (`1798700700000` ms). In the morning, look for the short regional jet near the center at E9 and the 42.1 m 737 at D35 to its lower right. The evening view has more occupied stands.

## What the public data measures

* **Volume.** The [airport fact sheet](https://www.harryreidairport.com/pubfile/9b556ab1-841b-4cbc-b609-2263a3c320d6/1401960/LAS%20at%20a%20Glance.pdf#page=1) counts 109 aircraft gates. The [BTS T-100 sample](AIRPORT.md#aircraft-sizes-in-the-offline-fleet) has 184,706 performed segments into LAS from October 2025 through September 2026, including domestic and international service. It uses scheduled service F and passenger configuration 1, excluding cargo-only, charter and private movements. All sizes contribute to volume. The nine available outlines represent 173,495 of those arrivals.
* **Timing.** The [BTS reporting carrier table](https://www.transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=FGJ) gives domestic gate times. Matching consecutive LAS arrival and departure records for the same aircraft produced **166,146** stays between ten minutes and 24 hours. The median was **69 minutes**. About **16.2%** spanned 03:00 Pacific. Those stays had a median of 567 minutes.
* **Coverage.** Equal use per gate gives a target of 184,706 × 57 / 109, about **96,589 visits per year**. Actual operators can share gates and differ in frequency. International arrivals may have different timing. Between gate events a plane can move to a [remote stand](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC-150-5360-13A-Airport-Terminal-Planning.pdf#page=61) or change gates. A paired interval measures time at LAS, with no evidence that it spent every minute at one bridge. The four separate [animated D-gate turns](AIRPORT.md#clearance-at-the-four-active-stands) run on an accelerated cycle. Adding those counts to this sample would misstate airport activity.

## Reproducing the estimates

Use the Nevada [on-time fields](https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ) from September 2025 through October 2026, including a month on each side for matching. Keep flights with LAS as origin or destination. Drop cancellations, diversions and missing actual times.

1. Place departures on their scheduled flight date in Las Vegas time. For arrivals, choose the scheduled arrival day closest to the scheduled departure date and time plus scheduled elapsed minutes. This resolves midnight for domestic origins. Add the reported arrival or departure delay, then take the nearest occurrence of the actual clock reading. Treat 24:00 as midnight.
2. Sort LAS events in memory by operating carrier, aircraft and local time. For each arrival in the target year, keep the next event only if it is a departure. Apply Pacific offsets at both ends. The filter excluded 1,146 unpaired arrivals, four ambiguous local times and 1,921 intervals over 24 hours. Retain aggregate counts only.
3. Bucket arrival time to the middle of its ten-minute interval. Use elapsed minutes to determine whether the stay crosses 03:00. Within each month, multiply that fraction by the T-100 daily rate per gate. This gives an overnight probability. The remaining rate counts other visits per gate per day. The [booking tests](../src/gatebookingtests.blood) recover every monthly T-100 total after rounding.

## Turning counts into a scene

[Bookings](../src/gatebookings.blood) derive from the stand key and time. The schedule uses no saved state or network calls. An 11:00 Pacific boundary separates service days, even on 23- and 25-hour days. Each stand can receive one overnight booking per service day. Draw arrival and departure independently from twentieths of their observed distributions relative to midnight. The tails are bounded to arrivals from 15:15 to 01:55 and departures from 04:29 to 10:50. Separate local offsets at the two ends preserve elapsed time across clock changes.

Other visits follow the hourly arrival shares of the remaining sample. Six groups start at 00:00, 03:00, 06:00, 11:00, 16:00 and 20:00. Each has fifteen equal-probability intervals for elapsed time, with interpolation and limits for unusually short and long visits. Two 97-minute windows and one 249-minute window rotate across the day. Their 443-minute period is coprime with 1,440 minutes. A stand has its own phase and up to four minutes of jitter. The first two windows sample the lower ten intervals and the longer one samples the upper five. Early morning arrivals from 03:00 to 06:00 tend to stay longer. Only one interval goes to the shorter windows then, with correspondingly fewer bookings.

The simulation allows five minutes between visits. To estimate how often an overnight stay rules out another visit, sample all 60 minute midpoints in each hour and 300 evenly spaced probability midpoints for each window length. Compare the proposed stay plus the gap with the overnight arrival and departure distributions. Divide hourly demand by the expected available opportunities, capping the probability at one. Check the actual overlap again for each [visit](../src/gatevisits.blood). A missed opportunity leaves no queue. A short stay can last up to four hours, so the long tail of the measurements is compressed.

## Check the fit

Run `blood test --release --guard -k 'KLAS parked'` without artwork. The checks use synthetic keys across 24 days, including both Pacific clock changes. They cover arrival and departure endpoints, the minimum gap, overnight occupancy, type continuity, size limits and clipping.

<details>
<summary>Occupancy targets and replay results</summary>

A separate Apple silicon replay used all 57 decoded keys and sampled every five minutes in Las Vegas calendar year 2026. It counted each arrival once and checked the same size again two seconds before departure. No size changed. The smallest gap was 300.426 seconds. The busiest departure periods and individual gates remain estimates.

| Measure | Historical input or scaled target | Simulation |
| --- | ---: | ---: |
| Annual arrivals at 57 positions | 96,589 | 96,554 |
| Median stay | 69 minutes | 69 minutes |
| Mean stay | 162.2 minutes | 157.6 minutes |
| Stays spanning 03:00 | 16.2% | 16.3% |
| Average aircraft present at 01:00–03:00 | 42.9 | 43.6 |
| Average aircraft present at 11:00–13:00 | 19.9 | 18.4 |

The last two targets apply the estimated visit rate to the domestic intervals on an average day. The model tracks the overnight rise but is light around noon and late evening. The next useful check is how much time long layovers actually spend away from the bridge.

A second local check covered 52 camera positions, time seeks and alternating live reports. On Apple silicon, 2,808 frames matched clean redraws in each of the original and ASCII views. Each run included 780 time blends, 316 frames with visible synthetic reports and 20 cases with a visible shadow from a parked aircraft outside the view. The ASCII check also validated the final text grid. The geometry check compared 48,340 poses on the four moving routes with the swept outlines of the parked jets. The smallest gap was 30.61 m. These measurements describe the scene only.

The baseline without operator hints at `715512f` passed 925 native macOS tests, 920 ARM64 Linux tests and 890 portable tests. The portable renderer matched four fixed images and two 56-frame clock and pan replays.

</details>

## Aircraft sizes by operator

A parked Southwest aircraft now draws from the three 737 sizes it flew into LAS in this sample. At Frontier's E8 and E10, the model fits its A320 but lacks room for the larger A321. At the four moving stands, Delta supplies the size mix for D41, D40 and D42, and American for D14. These choices estimate what fits the drawing. They do not identify a particular flight.

The [Chockwise LAS survey](https://chockwise.com/airports/las) for November 29 through December 26, 2026 associates a gate with an airline when the airline and its regional partners together flew at least 70% of movements there. It reports activity at 108 gates. The [109-gate airport count](#what-the-public-data-measures) remains the denominator for estimating visits. The survey is a short, rolling sample. Airlines share gates and can change their assignments.

For the [monthly counts](../src/operatorfleet.blood), split the [T-100 arrivals](AIRPORT.md#aircraft-sizes-in-the-offline-fleet) by `UNIQUE_CARRIER`, calendar month and size group. Each row below shows the reporting carrier's totals at LAS from October 2025 through September 2026. Regional carriers retain their own codes. A reporting carrier can cover several brands, so an aircraft size alone cannot confirm the paint. The count in the eight supported groups excludes other sizes before any further limits at the stand. Only the airport-wide fallback includes the E175.

<details>
<summary>Arrival counts and parking positions by airline</summary>

| Gate survey | T-100 code | All arrivals | In eight groups | Parked positions using this mix |
| --- | --- | ---: | ---: | ---: |
| [Southwest](https://chockwise.com/airports/las/southwest) | WN | 86,067 | 86,067 | 11 |
| [Delta](https://chockwise.com/airports/las/delta) | DL | 15,428 | 11,417 | 4 |
| [United](https://chockwise.com/airports/las/united) | UA | 15,188 | 14,847 | 4 |
| [American](https://chockwise.com/airports/las/american) | AA | 14,002 | 13,910 | 4 |
| [Frontier](https://chockwise.com/airports/las/frontier) | F9 | 13,363 | 13,363 | 7 |
| [Alaska](https://chockwise.com/airports/las/alaska) | AS | 7,250 | 6,363 | 3 |
| [Allegiant](https://chockwise.com/airports/las/allegiant) | G4 | 6,954 | 6,954 | 4 |
| [JetBlue](https://chockwise.com/airports/las/jetblue) | B6 | 4,030 | 4,028 | 1 |
| [Breeze](https://chockwise.com/airports/las/breeze) | MX | 2,003 | 0 | 0 |
| [Viva Aerobus](https://chockwise.com/airports/las/viva-aerobus) | VB | 971 | 971 | 1 |

</details>

Of the 57 positions, 13 lack a clear [operator hint](../src/gateoperators.blood). Five others lack a represented size that fits in every month. The carriers at E9 and D3 have no fitting size. At D5, only American's 115 A319 arrivals would fit, and at E14 only Alaska's six 737-700 arrivals. Both have months with none. Breeze's types at D32 fall outside these eight sizes. All 18 positions keep their previous monthly size selection for the available space.

At the other 39 positions, the simulation drops sizes that exceed the available length, then samples the remaining monthly counts in proportion to their frequency. The same visit keeps the same draw, including overnight and across a change of month. This set of stands has its own mix of operators and space limits, so its combined proportions can differ from the whole airport.

Run `blood test --release --guard -k 'KLAS operator'`. The [tests](../src/operatorfleettests.blood) check annual totals, both ends of each size interval, the 18 fallbacks and a year of moving turns. In a local calendar 2026 replay, 66,280 of the 96,554 visits used operator counts. The other 30,274 retained the original size draw. Weight each position's fitted proportions by the number of visits there that month. Across the 39 positions, the largest difference from the resulting monthly share was 0.82 percentage points or less. The annual difference was below 0.18 points. Single gates vary more.

A second replay used the updated solar clock for UTC 2026. All 34,369 booked turns kept the same size through approach, docking and climb. For the 25,789 modeled Delta turns and 8,580 American turns, monthly shares stayed within 1.06 and 1.33 percentage points of their respective supported mixes. The four routes still run on an accelerated clock. A new run of the 52 camera positions on the ASCII map matched clean redraws on all 2,808 frames.

The next useful refinement is to measure how often a specific operator actually uses each shared gate and check additional aircraft outlines against the bridges. The current model applies each supported hint to every simulated visit there.

## Aft galley service

A small [catering high loader](../src/rampservice.blood) approaches an eligible stopped aircraft on the right, raises the box, extends the plate, then retracts, lowers and backs away. The model covers the last metres at the rear door. The existing flight and gate booking set the clock. Fixed clearance lists cover nine LAS and twelve LAX leads. Fuel work, pushback and incompatible geometry suppress the visit. The box uses the local sun and depth tests. It adds no lamp.

Aircraft layout follows the [Airbus A320 planning document](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2025-07/AC_A320_20250715.pdf) sections 2 and 5 and [high loader dimensions](https://www.doll-airport.com/en/catering-highloader.html). Inflight catering appears in [Clark County's support provider list](https://assets.ctfassets.net/2pnrhs9eukyp/1ubMgQboy39E2Myyv6z4LD/61ae1edb04b2baa90b656cce8828a86e/DOA_-_List_of_Approved_Aviation_Support_Providers_-_Domestic_-_08.28.2026.pdf#page=4) and [LAWA's ground service list](https://www.lawa.org/sites/lawa/files/documents/CSPP%20Regulated%20Services.pdf#page=1). Eligibility, timing, truck finish, movement and assignment are estimates. No flight-specific service claim is made.

Test LAS D17 at pan 4135,344 from UTC ms 1798314293760 through 1798314560322. Check the rear door shadow and retraction. Test LAX 85 near 33.940946, −118.397682 at 3007 m from 1798323142238 through 1798323412689, then the skipped visit at 49B at 1798321686665. Keep the effect small enough to fade in the wide view.
