# Las Vegas Convention Center east campus

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798848097000,0,-1344"><img src="https://xberenguer.github.io/mini-world-blood/gallery/westgate-view.webp?v=two-expressions-1" alt="The convention campus and Westgate on Paradise Road"></a>

For orientation, follow Paradise Road to the connected halls just right of center.

The [Blood pass](../src/conventionfront.blood) is confined to the connected North, Central and South halls east of Paradise Road. The Grand Lobby turns from the south face of North Hall to the west face of Central. The narrow roof over Desert Inn joins South Hall. West Hall and its activity remain under [the existing implementation](LVCC.md).

## Integration

Call `convention_front(mut n.light,mut n.dark,cover)` once on the matched north survey near the end of `join_exposures`, after solar repairs, the guideway and original-sample checks. Use the northern exposures and their four-bit shelter mask. The 1280 × 832 central plates are too short. The caller owns survey registration. The function checks lengths and touches neither the mask nor the solar grid. There is no per-frame pass, new event, sign program or fixed cast.

The ground outline is [OpenStreetMap way 27925846](https://www.openstreetmap.org/way/27925846), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Its bounds in Strip samples are x 711.59–1055.94, y −286.35…−123.09. The bounded scan uses x 711–1056, y −298…−123. Six local intervals distinguish adjacent structures where their projections meet. All four cover bits must be set. Break a column at every nonmember, so the equipment, walls and overhangs cannot extend across a gap.

For the 26 December 2026 21:21:21 UTC prepared survey, an independent numerical check intersected the supplied outline at the four quarter offsets and through the original four half-samples of vertical rise. The underlying hall covers 21,342 complete samples. Three additional insets protect 57 of those where a separate roof or bridge can occupy the same sightline or touch its edge. The final selector accepts **21,285** samples at x 713–1055 and y −287…−124 with zero foreign or mixed cells. This is a pre-render ownership check. It excludes Paradise Bridge 948545266 and neighboring roof ways 565876959, 948550322, 1421196962, 948546622 and 948546623. Repeat the comparison before admitting a new survey.

## Measured roof sections

The [USGS Clark County 3DEP survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json) predates the renovation. [Survey report](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf) dates acquisition to July–August 2022. Use metres east and south of 36.1359826° N, 115.1595118° W as in `lvcc_xy`. Three depth-8, eight depth-9 and 22 depth-10 nodes yielded 350,004 usable returns within an 18 m buffer of the footprint. Exclude withheld points, retain classes 1, 2 and 6. Fit class 2 outside the building, rejecting large residuals including the depressed roadway. The final 35,986 points give ground elevation in metres of approximately `625.1611 − 0.0061651 e + 0.0003011 s`, with 0.39 m residual standard deviation.

| Section | Approximate profiles retained |
| --- | --- |
| North | Ridges at e ≈ 539 and 692 m, 17.4 and 18.1–18.7 m above local ground. |
| Central | Lower northeast shoulder near 11 m, western section near 12 m and main slopes meeting near s ≈ 545 m. The taller eastern section rises to about 20 m. |
| South connection | A lower neck, 20–21 m crossing, paired raised groups and a short lower east return. |
| South | Upper deck roof near 22–26 m, an irregular equipment bank near s ≈ 810–817 m and a low rounded west end. Adjacent returns are grouped at display scale. |

The [2024 reroof specifications](https://awfarrell.com/farrell-roofing-project-of-the-year/) and [manufacturer's account](https://usa.sika.com/en/resource-center/sika-usa-events/world-of-concrete.html) support pale PVC membrane and localized coatings. The [roofers' early 2025 photographs, printed pp. 2–5](https://unionroofers.com/wp-content/uploads/2025/04/25Q1.pdf#page=4) show equipment against substantial clear roof areas. Individual equipment survival after the work is unconfirmed. The numerical model groups major returns and omits most small penetrations.

## Current entrance and limits

[LVCVA announced completion on 5 January 2026](https://press.lvcva.com/news-releases/las-vegas-convention-center-completes--600-million-renovation--welcomes-ces-2026/s/347816b0-e3ad-4eea-911a-130df7d34c6a). The [architect's description](https://www.architecturepressrelease.com/gold-winner-las-vegas-convention-center-phase-iii-renovation-project-klai-juba-wald-architecture-interiors/) and [engineer's account](https://cfsei.memberclicks.net/2026-cfsei-design-excellence-first-place-winner-municipal-lochsa-engineering-las-vegas-convention-center-renovation-las-vegas-nevada) establish the tapered roof, curved soffits, glazed entrance and metal panels. The [July 2026 campus plan](https://res.cloudinary.com/simpleview/image/upload/v1785534933/clients/lasvegas/LVCC_Facility_Overview_Map_Digital_FNL_July_2026_1c6c6f86-b809-4b63-b11d-73b7ee1c1d34.pdf) shows a diagonal lobby transition. Approximate its rise and taper inside the old right-angle outline. Canopy dimensions, bay spacing, reflection and night colors are estimates. No new exterior lettering, lamps or screens are inferred from the interior displays.

The material pass represents the completed campus across the clock. It cannot reproduce earlier construction stages, extend the surveyed silhouette, move traffic masks or recalculate building heights for sun occlusion. Retain the existing solar contribution. The distant east entrance is largely turned away. No specific rear artwork or uncertain extensions are added.

## Roof equipment

The [compact raised areas](../src/conventionroofs.blood) are 102 local
height peaks on the east campus. They also have distinct darker centers
in both the visible and near-infrared May 2024 NAIP data. The measured
dimensions are rounded, and the small tones represent roof housings
without identifying their function. The broad white membrane, the
separate South Hall bank and the renovated glass lobby stay distinct.
The 2022 heights and 2024 imagery cannot rule out later equipment changes.

## Checks for integration

The [tests](../src/conventionfronttests.blood) exercise roof profiles, glazing direction, mask holes, strides, repeated application and exposure isolation. Compare the integrated and original final ASCII at native pan (−107, −1192), then move one pixel on each axis and zoom out. Check the entrance corner near (1722, 752) in that native view, the gap over Desert Inn, the long South ridge, and the unchanged West roof and bridge. Inspect day, dusk, night, motion, release and the solar pass. Recheck the road and ASCII proofs before promotion.
