# LAS east cargo concrete and T3 apron

<a href="gallery/readme-terminal.webp"><img src="gallery/readme-terminal.webp" alt="Terminal 3 and the east cargo apron at Harry Reid International Airport"></a>

Compare the broad concrete beside Terminal 3 with the cargo stands farther east.

Reviewed 2027-01-01. E and N are metres from (664000, 3995000) in UTM 11N,
EPSG:32611. This is a daylight material correction in
[`airfield.ramp_detail`](../tools/terrain/south_district/airfield.py).

## East cargo apron

* The [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  input (126219, 2024-05-16) predates the pale, jointed surface in the
  [2025-09-12 aerial](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=668210,3994410,668450,3994840&bboxSR=32611&imageSR=32611&size=480,860&format=jpg&f=image).
  [World Imagery metadata](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/0/query?where=OBJECTID%3D634098&outFields=OBJECTID%2CSRC_DATE%2CSRC_RES%2CSRC_ACC%2CNICE_DESC&returnGeometry=false&f=pjson) identified Vantor scene
  634098, 0.34 m source resolution and 8.47 m reported horizontal accuracy.
  The online mosaic can change. Treat edges as approximate.
* [Copernicus Sentinel-2 L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a)
  corroborates the lighter surface. Compare E4280–4330, N−470…−270 with
  the west slab E4135–4200, N−450…−285. At 10 m, median B03 surface
  reflectance over 100 and 112 pixel centres respectively was **0.300 / 0.270**
  on [2026-12-22](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2A_T11SPV_20261222T182757_L2A)
  and **0.302 / 0.271** on [2026-12-25](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2B_T11SPV_20261225T183133_L2A).
  Use the ordering only. A 10 m pixel cannot locate a joint or set a display colour.
* [FAA construction outlook, LAS p. 63](https://www.faa.gov/about/office_org/headquarters_offices/ato/service_units/systemops/perf_analysis/sys_cap_eval/Q2_2026_508_Airport_Construction_Impact_Report.pdf#page=63)
  distinguishes completed Hold Pad 7 work from warehouse project 2365 to
  its north, scheduled into 2027. The report gives context only. Leave the
  scraped inset E4465–4560, N−495…−330 and adjacent works untouched.

Within −525 ≤ N < −198 use [apron 183291238](https://www.openstreetmap.org/way/183291238)
and the adjoining strip from E4310 inside the polygon to
`E < 4338 - 0.019 * (N + 198)`. The latter follows the visible east edge
conservatively. Use only eligible apron, slab and bare island samples inside
the airport. Keep the existing masks for buildings, roads, reserved centres
and taxiways. Reuse plan 9 and the existing joint and wear logic in
[`district_ramp`](../src/districtairport.blood), which passes through the
registered night field. No new lights, markings, shadows or aircraft.

## T3

Remove only the extra `+4` shade flag at E3360–4140 where
`-53 < N - 0.019 * (E - 3396) < -44`. Across three 150 m slices from E3610
to E4060, NAIP median green was 216–219 in that band and 217–220 on nearby
concrete. The stronger line near corrected N−30 in the
[T3 aerial](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=667320,3994940,668140,3995398&bboxSR=32611&imageSR=32611&size=1025,573&format=jpg&f=image) follows existing
[service road 1305751802](https://www.openstreetmap.org/way/1305751802).
Keep the stand shoulders, road, jet bridges and elevated walkways as supplied.
Way references use the 2026-12-26 extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

## Checks

Compared the previous and revised pavement functions in memory on the
`middle`, `delta` and `terminal` survey windows. Counts are changed half-samples
for these two edits in isolation. The previous values matched the saved plan
at every changed point. Repeating with tighter crops gave identical changes
at the same coordinates.

* Cargo changed 4,630 + 5,259 samples to `(kind, rise, plan, detail) = (7, 0, 9, 16)`,
  including 2,229 former island samples. All 741 eligible samples across
  E4261–4341 within 12 m of N−380 agree across the join. Minimum distances
  to [taxiway 480523516](https://www.openstreetmap.org/way/480523516) and
  [service road 183285257](https://www.openstreetmap.org/way/183285257)
  were 16.0 m and 28.4 m. No blocked, building or taxiway samples changed.
  The nearest changed point to a stand centreline was 2.0 m away. Near
  E4332–4338, N−295…−282, 17 outside-apron returns above the 1.6 m ground
  cutoff retain their previous zero override. Check this small patch in the
  close view before extending concrete over it.
* T3 changed 1,919 + 876 samples by `detail -= 4` alone. All 31 overlapping
  shoulder samples retain their wear. No rise changed in either area.
* After baking, compare the same 2560 × 1664 ASCII views at camera (4201, −111).
  In the two boxes above, pre-change median 5 × 7 cell luma was **142 / 177**
  in `landing` (field 64, near pixel 1695,1441) and **107 / 135** in
  `landingpm` (field 128, near 1488,1137). Check that the dark diagonal
  recedes without a bright panel or window seam. At (880,1481) in `landing`,
  check for one service road and intact stand wear. Compare the registered
  night field at fixed time separately. Final render checks remain open.
