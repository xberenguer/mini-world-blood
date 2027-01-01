# Paradise Road at LAS

<a href="gallery/readme-terminal.webp"><img src="gallery/readme-terminal.webp" alt="Paradise Road and the airport approaches north of Terminal 1"></a>

Airport Center is near the upper left. Use the Paradise Road camera below to distinguish the three offices.

Reviewed 2027-01-01. Add **Airport Center C only**. In the terrain panel
loop import `paradise` with the other district modules and call this after
the Reno block, before copying the sheet into the district.

```python
if grid.name == "forecourt":
    paradise.extend(grid, base, field, grounds.controls(grid)[0])
```

## What is actually missing

A zero district entry leaves the original map visible. I back-projected
each visible RFS1 roof tap by its own rise on the 5760-column valley grid
and checked SUN1 casters, the city infill spans, district plan and later
airport building selection. In the inspected SDT1 edition `97c61b87`,
every tap in the following mapped outlines already has an older roof.
Rise is stored in half-samples.

| Site | OSM way | Existing taps | Rise |
| --- | ---: | ---: | ---: |
| T1 north, east of tanks | 172577663 | 1,791 | 3 |
| West C | 890100018 | 823 | 2 |
| West pair | 890100015 / 890100016 | 405 / 428 | 4 / 4 |
| Airport Center A / B | 890100023 / 890100021 | 333 / 329 | 5 / 4 |
| [Best Western McCarran Inn](https://www.bestwestern.com/en-us/book/hotel/29058) | 296778998 | 632 | 10 |
| Unresolved narrow building | 890100022 | 140 | 4 |

Keep these roofs untouched. The inn's existing rise exceeds the roughly
8.4 m measured roof, and the warehouse has a small registration offset.
Both need a separate replacement decision to avoid leaving old edges.
Way IDs use the 2026-12-26 extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

## Evidence and fit

The [developer's site plan, p. 3](https://dapperdevelopment.com/wp-content/uploads/2024/12/Airport-Center-Brochure-REV-121624.pdf#page=3)
identifies the three 5030 Paradise offices. The
[September 2025 aerial](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=666605,3996365,666745,3996540&bboxSR=32611&imageSR=32611&size=560,700&format=jpg&f=image) shows the southern stepped
roof, its small central opening and the separate structure east of A.
[December reporting](https://www.reviewjournal.com/business/vegas-business/building-las-vegas/this-is-the-time-new-60m-parking-garage-in-works-near-las-vegas-airport-3924535/)
describes three existing offices remaining alongside the new work.
[Demolition coverage](https://nevbex.com/2026/12/11/nevada-projects-12-11-26/)
and [Clark County permits BD26-13804 and BD26-16487](https://maps.clarkcountynv.gov/arcgis/rest/services/BuildingDepartment/InspectionSites/MapServer/3/query?where=Permit_Number%20IN%20%28%27BD26-13804%27%2C%27BD26-16487%27%29&outFields=Permit_Number%2CAddress%2CScope_of_Work%2CPermit_Issued_Date%2CLast_Inspection%2CLast_Inspection_Date&returnGeometry=false&f=pjson)
do not establish a completed garage or identify the precise demolition
outline. Leave that work and the uncertain 890100022 out of the addition.

[USGS B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
and [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
126219 from 2024-05-16 support the three staggered bays. Coordinates in
[paradise.py](../tools/terrain/south_district/paradise.py) are approximate
UTM 11N offsets from (664000, 3995000) in metres. The roof occupies
E2649–2696, N1398–1432 with a roughly 13 × 8.5 m court. Keep the court
tree out of the height fit. Of 491 roof taps, 490 lie in the 5.8–8.3 m
range. Use the 6.4 m median to avoid alternating rises where the flat deck
straddles a rounding threshold. Existing commercial kind 32 supplies pale
roof, parapet and muted raised equipment. No new light or fixed shade.

## Checks for the next bake

* In-memory comparison yielded 491 new taps at rise 4, with 304 membrane,
  176 edge and 11 equipment taps. All 46 courtyard taps were left open.
  Zero road, parking aisle, prior roof, later campus or city infill hits.
  The nearest mapped service centreline is 8.36 m away. A second call was
  inert. A blocked tap, prior fit, sheet cut, missing heights or newly
  mapped building each suppressed the whole addition in isolation.
* Compare camera `2550 80` at fields 64 and 128. Check the third stepped
  roof south of B, the court, service lanes and three distinct buildings.
  Use `2410 130` for the west group and inn and `2854 477` for the tank yard.
  Repeat at 1782068400000, 1798415100000 and 1798437600000 ms and pan
  across the group. Verify a single moving solar shadow and quiet night
  edges. Final ASCII checks await the integrated bake.
