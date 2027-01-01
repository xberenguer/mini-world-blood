# A short stop south of Russell Road

On the joined Las Vegas survey, a disabled sedan waits on the outside of northbound I-15. An assistance pickup appears behind it. Watch for two quiet amber rhythms. The sedan clears first, leaving the pickup for a few seconds. Both positions are stationary throughout. Through traffic keeps its existing speed and bookings.

## Desktop replay

Use camera **2380,2188** at scale **128**. The sedan is near screen coordinate 1276,831 and the pickup near 1284,837. Times are Unix milliseconds. The dates are Pacific. These encounters are fictional.

| Date | Waiting | Together | Pickup alone | Clear |
| --- | ---: | ---: | ---: | ---: |
| April 23, 2028, afternoon | 1840146950000 | 1840147240723 | 1840147701143 | 1840147714644 |
| December 16, 2029, night | 1892173217000 | 1892173519037 | 1892173920307 | 1892173933808 |

The [clock](../src/aidstop.blood) selects at most one start per Pacific date from 2026, between 06:00 and 20:00, excluding December 31. The simulated wait is 3½–6½ minutes, followed by 6½–8 minutes together. The sedan fades over ten seconds. Three seconds later the pickup begins a twelve-second fade. No approach, merge, tow or closure is implied.

A visit has one job key, its own sedan and a recurring pickup. Those synthetic identities stay separate from moving vehicles. The entire interval must clear the [Spring Mountain visit](../src/assistance.blood) by fifteen minutes and two-car calls on either carriageway by one minute. Nearby scheduled works, diversions and the historical Russell slowdown also take precedence. Rejected dates get no replacement. A passing assistance vehicle keeps its ordinary lights.

## How often

The [Las Vegas service counts](SERVICE-COUNTS.md) include 19,810 disabled vehicles in 2023. [NDOT's historical coverage table](https://www.dot.nv.gov/home/showpublisheddocument/20252/637876932400900000#page=37) gives 93 centerline miles. Spreading those contacts evenly over two directions and taking just 45.9 metres on one side gives about 3.04 contacts per year. Applying the [under-15-minute share](https://www.dot.nv.gov/home/showpublisheddocument/23875/638912969671070000#page=41) across all categories, 27,955 of 40,931, gives **2.07 short visits per year** before exclusions. The model uses 5,684 chances per million eligible dates. Neither local demand nor waiting times were measured here.

A numerical calendar replay for 2026–55 gives 57 candidates, five Spring Mountain exclusions and two overlapping calls. The remaining 50 visits average 1.67 jobs and about 21 minutes of scene time per year. They add zero through trips.

## Placement and checks

The [registered geometry](../src/aidstoppaint.blood) uses northbound rows 677 and 680 on [OpenStreetMap way 123222367](https://www.openstreetmap.org/way/123222367) in the December 26, 2026 survey, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The May 16, 2024 aerial survey and 2022 Clark County elevation samples support a narrow exposed band. Exact edge clearance is uncertain. These game positions give no guidance about stopping on the real freeway. The old map and a changed survey disable the scene.

Compact paint, glass and amber lighting share one clipped footprint. The [wide pass](../src/aidstopwide.blood) spreads the same source energy across the visible area. The [clock tests](../src/aidstoptests.blood) and [drawing tests](../src/aidstoppainttests.blood) cover identities, exclusions, replay, the nearest through stream, release weights and clipping. Verify the finished ASCII at odd and even camera offsets, on a hold, through a scale change and after a reverse seek. Los Angeles and other roads need separate local evidence.
