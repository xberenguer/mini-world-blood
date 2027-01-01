# Las Vegas from the desktop camera

The January 1, 2027 survey follows blocks outward from Spanish Trail and St John the Baptist. When two sites look alike at the normal camera, start with their street frontage, height and driveway layout. At this scale a loading court or a break between two roofs often survives reduction better than lettering.

## What to look for

The columns below are desktop pan coordinates at field 128, the nearest normal view. Use a daylight clock for material comparisons. The same sites stay in place at wider fields.

| District | Pan x, y | Ground and roof checks |
| --- | --- | --- |
| Spanish Trail | −2574, 3601 | Compare the green tee strip and five targets against the dry practice ground. Preserve the adjacent nines. |
| St John | −1052, 3036 | Check the west parking area and the 18 roof outlines east of the parish. The existing church, dome and grounds have separate artwork. |
| Tropicana Marketplace | −1535, 2554 | Find the long supermarket roof, connected shopping rows, drives and aprons. |
| Mann and Jones | −794, 3506 | Four southern tennis courts and two northern courts, a low clubhouse, hardstand and fence. |
| Jones and Ponderosa | −246, 3432 | Three separate office roofs. Check the setbacks and leave the intervening openings visible. |
| West Post and Mohawk | 154, 3618 and 488, 3206 | Separate the roof steps, parking edge and service aprons. |
| Otonomus | 136, 2592 | Three open courts interrupt the hotel roof. Only a small part of the center pool is visible from this direction. |
| Mountain West | −1214, 4366 | Two warehouse footprints, recessed truck court and banks of loading doors. |
| Durango | −2110, 6075 | Follow the hotel, deck returns, access ramps, podium, broad work site and adjacent lots. Check the moving hotel shadow at −1977, 5911. |
| Riley and Badura | −2510, 5924 and −1554, 5852 | Ashley occupies the former recreation-ground polygon. Seven separate commercial roofs and internal drives sit along Badura. |
| Craig and Losee | −4156, −7470 | Separate loading courts, trailer tops, marked frontage and grouped container colors. Parked equipment reflects the survey date. |
| Centennial Center | −13499, −3399 and −13869, −3331 | Check Home Depot’s garden canopy, Walmart, Sam’s Club, the curved retail frontage, planted dividers and parking rows. |
| Spring Mountain | −1496, 456 | Follow the orange courtyard roofs through the original west boundary. Look for the small gold monument, the 99 Ranch frontage and the opposing Shanghai Plaza court. |
| West of Procyon | −1042, 284 | The cleared Jewel site replaces old buildings. A warehouse at −1498, 196 has a recessed southern court. The Jade and Diamond construction sites retain their observed stages. |
| Silverton Village | 4285, 3821 | Inspect the Bass Pro Shops and Berkley edges, the garage, Shelbourne and grading south of the shopping area. |
| The LINQ | 356, −138 | The raised station and parking deck remain dry. Follow the short exposed inlet east of the station. |
| Downtown Summerlin | −9728, 3780 | At The Lawn, compare January 1, 2027 at 18:00 and 18:00:02.4 local time. Check the ice between sessions and after closing. |

## Ground truth and uncertainty

The 20 source windows use December 2026 [Overture buildings](https://docs.overturemaps.org/guides/buildings/) and [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) with May and June 2024 [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) color and near-infrared observations. They cover four adjoining southwest windows plus Durango, Craig, Centennial, Chinatown, the airport industrial district, Boulder Highway, Silverado, Nellis, Charleston, Blue Diamond, Veterans, Palo Verde, Darling, Cameron, Spring Valley and Fertitta. The count of buildings touched by each window can include part of a shared building or the same building across two windows.

The material pass rejects unsupported dark patches, small isolated observations and projection conflicts. It classifies paving, earth, plants, blue pools and roof finishes separately. Shadows in source photographs do not become permanent marks. The renderer retains existing night lighting where a new record has no night observation. No photograph, list of private businesses or live service is needed during playback.

* The [Clark County ground-work list, page 65](https://www.clarkcountynv.gov/assets/documents/government/departments/environment_and_sustainability/division_of_air_quality/dcop/dcopsbyarea-october-01-2025.pdf#page=65), September 2025 overhead and December 2026 Sentinel observations support the practice-field conversion. The five contours have about eight metres of registration uncertainty.
* The [parish](https://www.vegasgreekorthodox.com/contact/), [Tropicana Marketplace](https://www.smithsfoodanddrug.com/stores/grocery/nv/las-vegas/tropicana-marketplace/706/00351), [tennis parcel](https://maps.clarkcountynv.gov/assessor/AssessorParcelDetail/parceldetail.aspx?hdnparcel=16335501012&logo=1), [Jones parcel](https://maps.clarkcountynv.gov/assessor/AssessorParcelDetail/parceldetail.aspx?hdnparcel=16336301001&logo=1) and [Mohawk parcel](https://maps.clarkcountynv.gov/assessor/AssessorParcelDetail/parceldetail.aspx?hdnparcel=16336701008&logo=1) anchor the local layouts. New low-rise heights, field colors, court axes and parapets include estimates. Undeveloped ground remains open.
* The [plaza history](https://lvchinatownplaza.com/about/), [December site report](https://chinatownvegas.com/this-week-in-chinatown-december-28-2026/), [Jade groundbreaking](https://chinatownvegas.com/jade-promenade-groundbreaking-las-vegas-chinatown/) and [Desert Inn distribution center plans](https://images2.loopnet.com/d2/Ao8tPGwptwitRWsj9o9inbab2tFg4EQ-XMXVqNZm3J4/document.pdf) guide the Chinatown pass. The warehouse uses its stated clear height as a proxy. Lettering, dock counts and finished project designs remain open.
* The [flood district account, page 16](https://gustfront.ccrfcd.org/pdf_arch1/agendas/2017/Board-September2017.pdf#page=16) describes the ground-level passage. The station and deck use Clark B22 lidar and mapped outlines. The September 1, 2023 replay at 15:52:30 PDT estimates the exposed inlet from rainfall. It provides no garage depth measurement. The guideway masks the water at its projected position.
* [Downtown Summerlin](https://summerlin.com/celebrate-the-holidays-at-downtown-summerlin/) and the [venue calendar](https://summerlin.com/event/rock-rink/) establish the Rock Rink season. Skater movement, rink placement within the lawn and material colors are estimates.

## Rebuilding a private survey

Use a previously verified city and rim pair, the matching original terrain and an independent output directory. The [builder](../tools/terrain/premises/blocks.py) lists the survey stages in paint order. Each stage reads its named directory under the local input root. The district, valley, plaza, Prologis, Losee, southwest and Jones stages share the registered district archive. The two Centennial stages share their plan folder. The [input digests](../tools/terrain/premises/districts.txt) identify the precise observations without distributing the inputs.

```sh
python -B -m unittest tools.terrain.premises.test_blocks
python -B -m tools.terrain.premises.blocks "$SURVEY" "$INPUTS" "$CANDIDATE"
```

VPR1 holds the sorted material records. The optional VSC1 relief table binds to the city checksum, survey date, old heights and receiver flags. Only the registered 201-tile Jewel clearance may lower an existing caster or open a ground receiver. Other changes raise a ground footprint or protect a projected surface. Preflight the full set before mutation, then invalidate the moving shadow field. The outer terrain uses its own checked Durango profiles. A missing or stale table leaves the original solar grid intact.

Run the native test suite and compare field 128 with a wider field at midday, dusk and night. Check east and west camera seams, mixed storm composition, the two city sheets and the independent Los Angeles route. Seasonal activity also needs a held-camera recording and a boundary-date check.
