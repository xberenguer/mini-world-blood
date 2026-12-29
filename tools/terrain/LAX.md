# LAX runway traffic

Watch the west-flow arrival and departure banks over the public LA map. The model uses all four runway axes, regional ground, streets and airport buildings. No additional data file or network access is required.

| View | UTC milliseconds | City Hall offset in metres | Zoom | Aircraft in the test view |
| --- | ---: | --- | ---: | ---: |
| Morning airport overview | 1798478546000 | −15417, −12240 | 0.435 | 4 |
| Evening airport overview | 1798514508000 | −15417, −12240 | 0.435 | 4 |
| North runway pair | 1798478546000 | −16550, −11485 | 1.2 | 2 |
| Wide-body takeoff on 25R | 1798514508000 | −15021, −12709 | 5 | 1 |

Compare each replay with the same camera two seconds later. `la_lax_runways(mut view,v,day)` belongs on cached ground after regional roads, before buildings. `la_lax_aircraft(mut view,depth,v,ms,day)` takes the same camera, UTC milliseconds, light level 0–256 and the working depth plane after vehicle motion. Both operate before the printable 5×7 conversion. The normal airport view uses offsets in millimetres and zoom in thousandths in the capture command.

```sh
blood test --release --guard -k 'LA LAX'
./la --la-view 1798514508000 -15417000 -12240000 435
./la --la-view 1798514510000 -15417000 -12240000 435
./la --la-view 1798514508000 -15021000 -12709000 5000
```

## Geometry

The [FAA data for LAX effective 24 December 2026](https://www.airnav.com/airport/klax) give the two physical ends, widths, displaced thresholds and lighting equipment. Convert the decimal minutes to signed WGS84 degrees, project to EPSG:32611, then subtract (385288, 3768814) m. Values here run east end to west end. The local projected distance differs slightly from the published ground length.

| Runway | East end in m | West end in m | Projected length in m | Width in ft |
| --- | --- | --- | ---: | ---: |
| 24R | −14832.46, −11083.36 | −17536.49, −11377.80 | 2720.01 | 150 |
| 24L | −14566.69, −11268.95 | −17864.23, −11627.95 | 3317.03 | 150 |
| 25R | −12801.88, −12466.88 | −16716.83, −12893.23 | 3938.10 | 150 |
| 25L | −13076.99, −12742.09 | −16438.16, −13108.09 | 3381.04 | 200 |

The [FAA airport diagram for cycle 2613](https://aeronav.faa.gov/d-tpp/2613/00237AD.PDF) shows rapid exits from the outer runways toward the inner pair. Short curves approximate the beginning of these exits. Aircraft fade before reaching the neighboring runway. Terminal stands, full taxi routes and runway crossings remain outside this model. The [FAA lighting](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_1.html) and [marking](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_3.html) references guide the aiming marks, threshold bars, 50 ft centerline lights, end colors and approach cues. The painting simplifies individual lights and paint at small scales.

## Traffic assumptions

[Los Angeles World Airports, fourth quarter 2025 noise report](https://www.lawa.org/sites/lawa/files/2026-03/LAX%204q25_20260319_Quarterly%20Report.pdf#page=15), pages 15–16, reports 713 average daily westward departures and 694 westward arrivals, out of 785 and 784 in all directions. The simulation uses those westward totals only, all year. It omits east-flow and alternating over-ocean configurations, weather, closures, current flight schedules and seasonal demand changes.

The 24 blue hourly bars in each page 16 chart were measured from the PDF's vector rectangles. Scale each series to its published westward total, round down and allocate the remainder in order of descending fractional parts, earliest first for ties. The Pacific clock selects the hourly buckets. The 24-hour reference totals apply to ordinary days. A daylight saving transition skips or repeats an hour.

The period shares on page 15 weight the north and south streams. Arrivals use 24R and 25L, departures use 24L and 25R. Less common runway assignments are redistributed between those main roles. Aircraft are staggered within each hour with a stable variation up to nine seconds. The type tables on pages 17–20 support the sample of A320, A321, A321neo, 737-800, 787-9 and 777-300ER traffic. The mix of types, colors, speeds, flare, acceleration and rollout timing are illustrative.

The shared airframe outlines use nominal dimensions from the [aircraft catalog](../../src/airframes.blood). At overview scale the silhouettes enlarge by up to 2.9 times for legibility. At zoom 1.25 and above the renderer uses nominal dimensions. Ground position and shadow displacement stay in projected metres throughout.

## Verification

The release tests check the four lengths, daily flight totals, separation of movements on each runway, continuous travel through the roll and exit, aircraft visibility, replay after a clock jump and occlusion. The public-map harness used LAG1, LRS1, LRT1 and the central LAH1 buildings. Eight day and night 2560 × 1664 printable frames matched byte for byte on two runs. No personal wallpaper inputs were used.
