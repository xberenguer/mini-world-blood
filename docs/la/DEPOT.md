# Long Beach empty-container depot

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1790708778000,1906000,-30143000,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-depot-service.webp"><img src="../gallery/la-depot-service.gif" alt="The container service area at the depot in Long Beach."></picture></a>

[Whole yard](https://xberenguer.github.io/mini-world-blood/la/#view=1790708778000,1920000,-30152000,9000) · [Dry doors](https://xberenguer.github.io/mini-world-blood/la/#view=1790708778000,1906000,-30143000,32000) · [Refrigeration check](https://xberenguer.github.io/mini-world-blood/la/#view=1790708977000,1983000,-30161000,32000) · [After hours](https://xberenguer.github.io/mini-world-blood/la/#view=1790737811200,1920000,-30152000,9000)

Look between West Anaheim and West 9th in Long Beach. At 9×, rows of
boxes follow the bend in the southern road. At 32× on September 29, 2026,
a technician opens the red container on a parked chassis at 12:06 p.m.
Pacific. Three minutes later the east camera catches a refrigeration
panel lifting above the service cart. The crew leaves the yard quiet at
4 p.m.

## How to read the scene

[American Transportation Services](https://atsicontainer.com/index.html)
lists the dry yard on West 9th and the refrigerated yard on West Anaheim.
Its [services](https://atsicontainer.com/services) include storage and
maintenance. The [FAQ](https://atsicontainer.com/faqs) gives a longer
shop day and mentions appointments. The model uses the shorter posted
weekday gate window of 7:30 a.m. to 4 p.m. Pacific. Each modeled visit
lasts 96 seconds and repeats every six minutes. Individual visits, holiday
exceptions, box contents and current occupancy are unknown.

The [September 2026 port permit](https://ceqanet.lci.ca.gov/2026090596)
covers additional parcels farther east. Those lots need their own survey.
Vessel reports have no bearing on this independent land operation.

## From a single stack to the chassis

On Tuesday, September 29, 2026 the six-minute simulation starts at
12:06 p.m. Pacific. Stand at [the end of the row](https://xberenguer.github.io/mini-world-blood/la/#view=1790708760000,1980000,-30120000,32000)
and follow the pale 40 ft box next to the two blue tiers.

| Elapsed | What to watch at 32× |
| ---: | --- |
| [34 s](https://xberenguer.github.io/mini-world-blood/la/#view=1790708794000,1980000,-30120000,32000) | A red handler backs out with the box. Four scuffs remain on the vacant pavement. |
| [53 s](https://xberenguer.github.io/mini-world-blood/la/#view=1790708813000,1980000,-30120000,32000) | The empty chassis reverses into the clear lane. |
| [70 s](https://xberenguer.github.io/mini-world-blood/la/#view=1790708830000,1980000,-30120000,32000) | The handler lowers the same box onto the stopped chassis. |
| [128 s](https://xberenguer.github.io/mini-world-blood/la/#view=1790708888000,1984000,-30140000,32000) | After a 22 m drive a technician walks back to the rear wheels. |
| [326 s](https://xberenguer.github.io/mini-world-blood/la/#view=1790709086000,1980000,-30120000,32000) | The return trip fills the original footprint. |

[ATSI](https://atsicontainer.com/services) confirms empty storage, handling,
equipment on wheels and inspections. The sequence, worker, vehicle types,
tyre wear and six-minute cycle are illustrative. Individual lifts and the
actual fleet are unknown. The side spreader follows the [Kalmar DCG90-45ES
four-high reference, p. 10](https://www.kalmarglobal.com/4a5661/globalassets/media/215551/215551_Kalmar-Empty-Container-Handler-DCG80-11_web-version0-English--Metric.pdf#page=10).
Its 4.55 m wheelbase, 4.1 m front width, 4 m cab, 7.1 m lowered mast and
12.22 m extended spreader set the silhouette. The lift carries low at
0.68 m, pauses, then raises to 1.84 m to clear the 1.40 m chassis.

Slot 5, the sixth surveyed footprint, is centred at (1969.5, −30118.1) m.
The projected path stays inside the surveyed yard. Its nearest other stack
is 1.67 m from the swept box footprint. The tractor and handler use separate
lanes until the chassis stops. A single cargo pose feeds both vehicles
and the shadow, so a replay, pause or zoom never duplicates the box.
The 266 estimated boxes include this one, even while its slot is vacant.

## Survey and limits

* Fit row axes, lengths and dominant top colors on [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  tile `m_3311815_sw_11_060_20240506` from May 6, 2024. The source has
  0.6 m samples. Use the Los Angeles EPSG:32611 origin (385288, 3768814)
  and the window from (1800, −30270) to (2045, −30070) m. Clip the 11-point
  yard outline to occupied pavement. Six ambiguous or overhanging positions
  were omitted. The retained 109 footprints cover about 3,078 m² out of
  22,153 m². Chassis, equipment racks and refrigerated units are estimates.
* Sample [USGS 3DEP CA Los Angeles 1 B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  between offsets (1810, −30250) and (2035, −30075) m transformed to
  EPSG:3857, from −12 to 57 m elevation. The 41 nodes yielded 594,726
  returns dated October 3, 2023 UTC. Fit a plane through 354,944 ground
  returns, approximately 2.315 m NAVD88. For each footprint, take median
  height 0.32 m inside its edges and round to the nearest 2.82 m tier.
  Clamp to one through five tiers. Treat 19 uncertain heights outside
  2.1–15 m as one tier. This gives 31, 26, 26, 25 and 1 stacks respectively.
  The two dates describe different inventories. The resulting 266 boxes
  are an estimate. The service box on the chassis is separate.
* Seventeen palm crowns follow local high returns. Three inferred roots
  move by at most 1.2 m to leave the stacks clear. The closest storage
  footprint is 1.72 m from a surveyed building and the yard is over 1 km
  from the nearest modeled dock stack.
* One local [LRS1](../../tools/terrain/LA_REGIONAL_TRAFFIC.md) segment,
  record 157519 in tile 208, threads through those rows. The nearest
  stack edge lies 2.81 m from its centerline. Draw 5 m of plain asphalt
  there without changing the connection, traffic or priority. The geometry
  check leaves any different record untouched. Recheck after a road
  pack change. Public access and lane controls remain unverified.

## Checks

Run `blood test --release --guard -k 'LA Depot'` in the integrated tree.
Check Pacific hours in winter and summer, weekend closure, fixed-time
replays, depth, unobstructed service paths and final printable ASCII.
Keep imagery, returns and working captures outside Git.

On December 30, 2026, paired native day, dusk and night captures at
1×, 9× and 32× covered the yard, crew and access lane. At 9× daylight
brightness and contrast on changed pixels moved from 133/46 to 121/45,
against 130/52 nearby. The red and blue containers raised the share with
RGB spread above 85 from 0 to 0.93%. At dusk mean brightness changed from
41 to 50, with 55 nearby. At night it changed from 26 to 29, with 39 nearby
and no new saturated lights.

Two native camera sweeps with reversals and holds passed 192 final ASCII
frame checks. At 32×, the cached static yard took 5.8–6.5 ms to rebuild
and the crew took about 7 µs per frame on this Apple silicon run.
These timings exclude presentation. Check live panning and the public
links again after deployment. Revisit occupancy when a newer matched
aerial and elevation survey becomes available.

On December 30, 2026, 63 focused guards passed with the transfer enabled.
The new checks sample both handoffs every 10 ms, test swept footprints
and check the vacancy, wet finish, blocked pixels and printable replay.
Two paired native zoom sweeps covered 192 before/after ASCII frames at
daylight, dusk and night, including reversal and a stationary hold.
At 32×, changed daytime pixels near pickup moved from 130/48 brightness
and contrast to 114/53, compared with 120/43 nearby. The red handler
raised the fraction with RGB spread over 85 from 0.09% to 2.84% on those
pixels. At night brightness moved from 29 to 26 with no new saturated
lights. Median cost of the animated depot pass during transfer was
108–116 µs at 32× and about 2 µs at 1× on this Mac. The complete native
sweep took 56–70 ms per moving frame and 1.6 ms on hold, excluding
presentation. The browser and Linux still need integrated visual checks.
