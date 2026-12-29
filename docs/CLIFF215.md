# CC 215 at Cliff Shadows

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798507768074,-13700,600"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-cliff215.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-cliff215.gif?v=28r2" alt="Headlights and red taillights cross the 215 through the old map edge in both directions at dusk." width="800"></picture></a>

[Cross the old boundary](https://xberenguer.github.io/mini-world-blood/#view=1798507768074,-13700,600) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-cliff215-view.webp?v=28r2) · Normal speed · Dec 28, 2026 · 5:29 PM PST

At pan `-13700,600`, the Bruce Woodbury Beltway crosses the original Summerlin survey at display column 1214. Northbound traffic heads up and left toward W Alexander Road. Southbound traffic curves down and right toward the Cheyenne Avenue and Cliff Shadows Parkway interchange. At dusk, watch a red tail and white headlights pass the seam on opposite carriageways.

```sh
./projector --mountain-proof 1798507770074 -13700 600
```

This is a **simulated ordinary weekday**, December 28, 2026 at 17:29:30 Pacific. The two middle lanes pass the line five milliseconds apart in this replay. The morning comparison is `1798479100640`. The matching Summerlin map carries the in-city lanes in both downloads. Load the full map to follow the road outside the city crop.

## Where the cars travel

The December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) is the same one used to make the [regional road layer](../tools/valley_roads.py). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. These are one-way asphalt carriageways posted at 65 mph.

| Direction | Ordered OSM ways | Modelled path |
| --- | --- | --- |
| Northbound | [663984376](https://www.openstreetmap.org/way/663984376), [1021063760](https://www.openstreetmap.org/way/1021063760), [665227507](https://www.openstreetmap.org/way/665227507) | 1,551 m. The right lane leads to a later Lone Mountain Road exit beyond this section. |
| Southbound | [145182509](https://www.openstreetmap.org/way/145182509), [829620720](https://www.openstreetmap.org/way/829620720), [1339825519](https://www.openstreetmap.org/way/1339825519), [663990935](https://www.openstreetmap.org/way/663990935) | 1,534 m. Keep the three continuing lanes, including the lane that also permits an exit. Leave the fourth, exit-only lane empty. |

Join shared endpoints in travel order. Measure in the same local metres as [strip_xy](../src/mapdata.blood). Clip the paths beneath W Cheyenne Avenue (decks 27631326 and 488751541) and W Alexander Road (98412963 and 640084622). Store rounded metre distances and decimetre coordinates, interpolate with the existing [beltway curves](../src/beltcurve.blood), and mask each lamp, body and shadow at the inside deck edges. The 3.6 m lane pitch and the roughly 100 m tapers for the auxiliary lane are inferred.

At source x = −6243, the mapped centrelines cross y = 692.812 northbound and 708.187 southbound. The regional road file differs by less than 0.005 sample at both points. The smoothed middle lanes cross within 0.25 sample of those centres. Six small daylight patches register the other side on the loaded Summerlin sheet. A mismatched registration suppresses this traffic.

## How often cars pass

The [FHWA Highway Performance Monitoring System](https://www.arcgis.com/home/item.html?id=0f7cd0be2033488e9e1aa496442ffef3) gives **34,693 vehicles per average day in both directions combined**. The [2024 section across the seam](https://services.arcgis.com/xOi1kZaI0eWDREZv/arcgis/rest/services/HPMS_National_Current/FeatureServer/0/query?where=OBJECTID%3D10622371&outFields=*&returnGeometry=false&f=pjson) is route 107810CL, CC215N, six through lanes, facility type 2. Its [source code](https://services.arcgis.com/xOi1kZaI0eWDREZv/arcgis/rest/services/HPMS_National_Current/FeatureServer/0?f=pjson) `AADT_VT=B` identifies a government estimate. The directional and peak factors are blank. [NDOT TRINA](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0) station 0032002 belongs to Alexander Road. The CC 215 counters south of Far Hills are several interchanges away.

Only the **shape** of the week comes from measured hourly traffic. NDOT stations [0030713 near Lone Mountain](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030713.pdf), [0030715 near Craig](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030715.pdf) and [0030716 near Cheyenne](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030716.pdf) are on US 95, about 7.1–7.6 km east. All three peaked southbound at 07:00 and northbound at 17:00 in the Monday–Thursday profile. Their 07:00 southbound shares ranged from 65 to 67 percent.

1. Use complete September 6–11, 2023 local days only. Read the south and north columns separately. Check each hourly sum against the road total. Average Wednesday, Thursday and Monday for Monday–Thursday. Retain Friday, Saturday and Sunday individually.
2. Divide every directional hour by that station’s two-way weekly total, weighting the four profiles 4, 1, 1 and 1. Give the three stations equal weight. Multiply by 7 × 34,693. Round to whole trips. Rounding left four trips, so round up the closest remaining Monday–Thursday fraction at 05:00 southbound.
3. Place those crossings in distinct UTC hours. The spring clock change skips an hour and the fall change has two separate rosters. Divide the count evenly across three lanes, rotate remainders, and vary each passage within its slot. An ordinary week has 242,851 modelled crossings. The model gives 1,614 southbound and 836 northbound from 07:00 to 08:00 on Monday, then 1,064 and 1,625 respectively from 17:00 to 18:00.

Individual speeds, spacing and vehicle choices are simulated. Lane paces are 28.1, 27.2 and 25.85 m/s from left to right. Every ticket has one passage at the seam. The maximum 42-second look in either direction avoids stepping from midnight or saving cars. At this scale adjacent vehicles can occupy a common character cell.

This proof covers uninterrupted mainline motion between two bridges. There are no observed turning fractions, ramp entries, exit queues, emergency incidents, holiday factors or live congestion here. [Clark County’s published Summerlin Parkway work zone](https://www.clarkcountynv.gov/news/news-detail-t28-r1131) between Far Hills and Lake Mead lies farther south. No date-specific restriction on this section was established. Direct counts here would be the most useful replacement for the borrowed timing.

## Verification

Run `blood test --guard -k 'Cliff 215' -k 'Beltway' -k 'Valley city'` and `./projector --ascii-check` on a prepared map. Check the two replays above and both sides of pan x = −12486 and −15046. The mixed and exterior views paint traffic once before aircraft and rain. Fully in-city views in both downloads use the normal moving-road pass and dirty-row restoration.

On the development Mac, all 17 guards and 406 ordinary ASCII frames passed. The separate 41-frame dusk replay passed the final glyph check on every frame. Moving ten display pixels between aligned views gave identical overlapping road samples in summer daylight, winter daylight and winter dusk. Five camera positions passed dial hold, release, reset and an exact half-blend check. Missing and damaged regional road files retained the original city-only output. Three off-route controls matched the previous renderer byte for byte.

A warm 1,200-call sample averaged about 37 μs for this traffic pass with 41 drawn vehicles. That timing excludes terrain, ASCII conversion and presentation. No new map, trip history or persistent allocation is required.
