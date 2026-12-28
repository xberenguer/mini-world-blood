# How long aircraft stay at LAS

The [57 surveyed parking positions](AIRPORT.md#aircraft-at-the-surveyed-stands) now fill through the evening and empty in a morning rush. Most daytime visits last about an hour. A jet can spend the night at its bridge, with occasional service visits. These are simulated stays in both offline and live views. A nearby aircraft report takes visual priority.

At camera **(3848, 288)**, compare December 30, 2026 at **10:05 a.m. Pacific** (`1798653900000` ms) with **11:05 p.m.** (`1798700700000` ms). In the morning, look for the short regional jet near the center at E9 and the A321 at D35 to its lower right. The evening view has more occupied stands.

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

The integration on the South Strip branch at `715512f` passed 925 native macOS tests, 920 ARM64 Linux tests and 890 portable tests. The portable renderer matched four fixed images and two 56-frame clock and pan replays. Next compare monthly fleets at stands where there is enough evidence to identify the usual operator, retaining broader estimates at the rest.
