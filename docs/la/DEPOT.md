# Long Beach empty-container depot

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
