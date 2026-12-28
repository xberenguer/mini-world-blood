# How much of the Las Vegas Valley should the map cover?

At the current camera angle, a rectangle that takes in Charleston Peak, Red Rock, Henderson, Sloan and Jean spans **13 times today’s area**. The current map covers **44.8% of the Census urban area** and **3.77% of Henderson** (4.58 of 121.48 mi²). These are area estimates. Population coverage and the share of roads can differ.

The larger footprints are proposals. The current desktop and browser camera keep their existing limits. The first terrain study follows the western edge toward Red Rock. Its coarse terrain and the existing street map use different levels of detail.

## Land and storage estimates

| Footprint | mi² | km² | × current | Raw MiB | Extra MiB |
|---|---:|---:|---:|---:|---:|
| M · current map | 201.00 | 520.59 | 1.00 | 336 | 0 |
| U · Census urban area | 435.88 | 1,128.93 | 2.17 | 728 | 402 |
| V · U plus selected places | 600.61 | 1,555.57 | 2.99 | 1,003 | 671 |
| Plan · V, M and road corridors | 654.71 | 1,695.69 | 3.26 | 1,094 | 758 |
| Snug rectangle around Plan | 1,678.09 | 4,346.23 | 8.35 | 2,805 | 2,469 |
| Mountain rectangle · 64 × 42 tiles | 2,613.21 | 6,768.18 | 13.00 | 4,368 | 4,032 |

**U** is [2020 Census urban area](https://www2.census.gov/geo/tiger/TIGER2025/UAC20/) 47995, Las Vegas–Henderson–Paradise. **V** adds Las Vegas, North Las Vegas, Henderson and nine [Nevada census-designated places](https://www2.census.gov/geo/tiger/TIGER2025/PLACE/), including Blue Diamond, Enterprise, Nellis AFB, Paradise, Spring Valley, Summerlin South, Sunrise Manor, Whitney and Winchester. [TIGER/Line 2025](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2025.html) dates legal boundaries to January 1, 2025. North Las Vegas reaches toward Apex. The [official metropolitan area](https://www.bls.gov/oes/2025/may/msa_def.htm) includes all of Clark County, well beyond this valley proposal.

**Plan** adds M and one mile on each side of selected roads, including the Red Rock scenic loop, visitor road, Calico Basin, Moenkopi and Blue Diamond village. Jean at Exit 12 fits only the mountain rectangle.

The [December 26, 2026 Nevada road extract](https://download.geofabrik.de/north-america/us/nevada.html) connects the [Scenic Loop exit](https://www.openstreetmap.org/node/137106239) by SR 159 to the [SR 160 junction](https://www.openstreetmap.org/node/5072451679), then via Blue Diamond Road and I-15 Exits 33 and 25 to [Sloan Road](https://www.openstreetmap.org/node/439760006). Both directions stay inside Plan, including ramps omitted from the sketch. The check used shared nodes and one-way tags. It excluded turn restrictions and live closures. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.

## Moving through the rectangle

The [camera study](../src/valleytiles.blood) divides each 512-square planning tile into four 256-square sections. The 128 by 84 grid has 10,752 sections. A 2,560 by 1,664 display needs at most 30 at once. Including one extra source sample around the viewport brings the maximum to 35, or **14.22 MiB** at 6.5 bytes per sample. That estimate covers only the raw terrain touched by the camera. The renderer, shadow data, seams and extra cache capacity add memory.

The new bounds are in a separate helper. They do not enlarge the desktop pan range. A half-pixel offset must sample the next column or row even when the camera coordinate is negative. The [tests](../src/valleytilestests.blood) cover all 62,977 horizontal and 41,345 vertical positions independently and verify the four corners where the original city meets the proposal.

## Which summits fit?

[USGS GNIS Nevada](https://prd-tnm.s3.amazonaws.com/StagedProducts/GeographicNames/DomesticNames/DomesticNames_NV_Text.zip) gives the official names and positions below (November 2, 2026). The snug rectangle fills gaps in Plan, including La Madre and Gass. Mount Charleston is the community near Charleston Peak.

| Summit | GNIS ID | Source x | Source y | Smallest rectangle |
|---|---:|---:|---:|---|
| La Madre Mountain | 860283 | −9228 | 3185 | Snug |
| Turtlehead Mountain | 844462 | −7941 | 3658 | Snug |
| Calico Hills | 845394 | −7169 | 3764 | Snug |
| Gass Peak | 856250 | −7865 | −5569 | Snug |
| Sunrise Mountain | 844104 | 2437 | −5159 | Snug |
| Frenchman Mountain | 856248 | 3267 | −3833 | Snug |
| Black Mountain near Henderson | 845295 | 9488 | 2325 | Snug |
| Charleston Peak | 859203 | −16880 | 5872 | Mountain |
| Potosi Mountain | 845942 | −2948 | 9251 | Mountain |
| Hayford Peak | 840925 | −16018 | −10799 | One extra row above |

Hayford Peak misses by 47 samples. The relief study uses [Copernicus GLO-90](https://registry.opendata.aws/copernicus-dem/) and [ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221) for context.

## Reproducing the estimate

Apply [`strip_xy(lat, lon)`](../src/mapdata.blood) in source samples. The opposite corner is exclusive. Mountain bounds align to multiples of 512.

| Frame | First corner | Opposite corner |
|---|---:|---:|
| M | (−6243, −1664) | (4893, 3200) |
| Snug, rounded outward | (−13524, −10041) | (12834, 7128) |
| Mountains | (−18944, −10752) | (13824, 10752) |

Use SR 159, the scenic and visitor roads, Calico Basin Road, Moenkopi Road, Castalia Street and Village Boulevard. Clip SR 160 to (−1700, 1650)–(2760, 5600), I-15 and Sloan Road to (1700, 2000)–(6500, 5030), and the selected Exit 33 and 25 ramps to (1900, 1700)–(6350, 5120) in source coordinates. Buffer roads by 1,609.344 m in UTM zone 11N, then merge with M and V. Subdivide the unsimplified outlines and unrounded rectangles at most every 20 samples. Convert back to geographic coordinates, then measure geodesic area on the GRS80 ellipsoid. Include water and subtract holes.

For raw MiB, multiply the area in source samples by 6.5 and divide by 1,048,576. This assumes two RGB views and two shadow bytes per 2 × 2 block. Extra counts only area outside M before tile rounding.

For an incremental build, whole 512 × 512 tiles aligned at (−6243, 3200) cost 1.625 MiB each. Plan needs **633 additional tiles (1,029 MiB)**, rising to **866 (1,407 MiB)** to center a ±640 × 416 viewport anywhere in Plan. Partly filled tiles count in full. Allow separately for seams, shadow reach, caches, compression and delivery.

The Mojave seasonal grid misses 2.41 km² of Plan near Apex and 1,180 km² of the mountain rectangle.
