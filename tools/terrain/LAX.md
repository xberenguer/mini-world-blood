# Runways and gates at LAX

[Gate 76A](https://xberenguer.github.io/mini-world-blood/la/#view=1798645151000,-14578000,-12378000,15000) · [Stand layout and occupancy](LAX-STANDS.md) · [Apron lights](LAX-APRON.md) · [Taxiways and holds](LAXTAXI.md)

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798645151000,-14578000,-12378000,15000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../../docs/gallery/la-pushback.webp"><img src="../../docs/gallery/la-pushback.gif" alt="An aircraft powers up and backs away from the bridge at gate 76A on the yellow lead-in."></picture></a>

Watch the beacon before pushback. The animation covers 56 seconds of simulated operations. On the updated desktop, west-flow landings also continue across the inner runway to a stand.

[![LAX aircraft stands and apron lighting](../../docs/gallery/la-terminal.webp)](https://xberenguer.github.io/mini-world-blood/la/#view=1798514508000,-15300000,-12000000,1600)

## After landing

Two morning arrivals on December 30, 2026 illustrate the [west-flow routes](LAXTAXI.md#west-flow-arrivals-and-runway-crossings). The aircraft and clearance times are simulated. The clips advance 1.2 seconds per frame at 10 frames per second.

**North side, 8:42:31 a.m. Pacific** · Follow the aircraft off 24R onto taxiway V. It stops before 24L while another aircraft departs, then crosses.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798648951824,-16752000,-11507000,1600"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../../docs/gallery/la-arrival-v.webp"><img src="../../docs/gallery/la-arrival-v.gif" alt="A jet clears runway 24R, waits on taxiway V and crosses 24L behind a departing aircraft"></picture></a>

**South side, 8:52:21 a.m. Pacific** · Look near the top right for the arrival on 25L. It turns onto H7, crosses 25R and heads for the apron.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798649541630,-15511000,-12762000,1290"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../../docs/gallery/la-arrival-h7.webp"><img src="../../docs/gallery/la-arrival-h7.gif" alt="A jet rolls off 25L, curves toward the terminal on H7 and crosses runway 25R"></picture></a>

Rebuild these crops from the public Los Angeles survey with `tools/gallery.sh render --la-arrivals MAPS NEW_DIRECTORY`.

## Runway banks

Watch the west-flow arrival and departure banks over the public LA map. The model uses all four runway axes, regional ground, streets and airport buildings. No additional data file or network access is required.

| View | UTC milliseconds | City Hall offset in metres | Zoom | Aircraft in the test view |
| --- | ---: | --- | ---: | ---: |
| Morning airport overview | 1798478546000 | −15417, −12240 | 0.435 | 4 |
| Evening airport overview | 1798514508000 | −15417, −12240 | 0.435 | 4 |
| North runway pair | 1798478546000 | −16550, −11485 | 1.2 | 2 |
| Wide-body takeoff on 25R | 1798514508000 | −15021, −12709 | 5 | 1 |

Compare each replay with the same camera two seconds later. `la_lax_runways_at(mut view,v,day,ms)` belongs on cached ground after regional roads, before buildings. `la_lax_aircraft_wet(mut view,depth,v,ms,day,wet)` takes the same camera, UTC milliseconds, light level 0–256 and the working depth plane after vehicle motion. Pass `region_wet(frame.air)` for the optional wet pavement. Both operate before the printable 5×7 conversion. The normal airport view uses offsets in millimetres and zoom in thousandths in the capture command.

```sh
blood test --release --guard -k 'LA LAX'
./la --la-view 1798514508000 -15417000 -12240000 435
./la --la-view 1798514510000 -15417000 -12240000 435
./la --la-view 1798514508000 -15021000 -12709000 5000
```

## Follow a departure on 24L

Watch the plane move relative to the pavement centerline at 4.3×. The
camera follows its ground position. On the morning run the nose pitches
up four seconds before lift. The A321neo reaches a modeled 10° at lift,
then eases toward 15° as it climbs. The predawn 737 follows a separate
three-second rotation. The [Airbus rotation guide](https://safetyfirst.airbus.com/a-focus-on-the-takeoff-rotation/)
informs the A320 family curve. Both aircraft gain height gradually while
the shadow moves away across the ground. Before sunrise the landing and
position lights remain visible with no solar shadow.

| Time from lift | Modeled height above runway | Morning A321neo | Predawn 737-800 |
|---|---:|---|---|
| −3 s | 0 m | [1798567269044](https://xberenguer.github.io/mini-world-blood/la/#view=1798567269044,-16261175,-11453427,4300) | [1798547396086](https://xberenguer.github.io/mini-world-blood/la/#view=1798547396086,-16261175,-11453427,4300) |
| Lift | 0 m | [1798567272044](https://xberenguer.github.io/mini-world-blood/la/#view=1798567272044,-16485492,-11477848,4300) | [1798547399086](https://xberenguer.github.io/mini-world-blood/la/#view=1798547399086,-16485492,-11477848,4300) |
| +3 s | 8.325 m | [1798567275044](https://xberenguer.github.io/mini-world-blood/la/#view=1798567275044,-16718118,-11503174,4300) | [1798547402086](https://xberenguer.github.io/mini-world-blood/la/#view=1798547402086,-16718118,-11503174,4300) |
| +8 s | 44.4 m | [1798567280044](https://xberenguer.github.io/mini-world-blood/la/#view=1798567280044,-17105827,-11545383,4300) | [1798547407086](https://xberenguer.github.io/mini-world-blood/la/#view=1798547407086,-17105827,-11545383,4300) |
| +15 s | 96.2 m | [1798567287044](https://xberenguer.github.io/mini-world-blood/la/#view=1798567287044,-17648620,-11604477,4300) | [1798547414086](https://xberenguer.github.io/mini-world-blood/la/#view=1798547414086,-17648620,-11604477,4300) |

Both narrow-body flights lift after a simulated 42-second roll, at
1,930.14 m along the measured runway axis. The following departure
on that runway is a modeled 777-300ER. It lifts after 53 seconds, 2,544.64 m
along the same axis. These are repeatable simulation cases for
29 December 2026. The times and climb rates do not describe observed
individual flights.

At +15 s the morning aircraft’s center projects near (640, 300) in the
1280 × 832 working frame, with its shadow near (328, 347). The projection
includes 3.2 m from the ground reference to the fuselage center. The
[test](../../src/laxlifttests.blood) checks the drawn silhouettes against
the local sun and camera, tests low and high occluders, and repeats with
a shadow target inside the frame after dark. The shadow is drawn on
clear ground only.

```sh
blood test --release --guard -k 'LA LAX 24L'
node tests/la.cjs /path/to/staged/la/index.html
```

The [worker check](../../tests/la.cjs) compares all ten full-size ASCII
frames to the 24-file public edition, then returns each camera to lift.
The 19-file edition keeps its existing checks. For a native comparison
take the four values after `#view=` in the links above and supply them
as separate arguments to `--la-view` in the same public data directory.
The order is UTC milliseconds, east and north offsets in millimetres,
and zoom in thousandths.

## February 4, 2024 storm

During the evening landing, watch the runway lights lead inland from the
Pacific. The north outer strip goes dark. Look for warm light ahead of the
wheels and two short wakes behind them. Load the [weather archive](../../docs/la/WEATHERPLAYBACK.md)
for the wet effects. The dated traffic pattern also works in `--la-view`.

```sh
# February 4 PST. Full airport, south pair and the 07R rollout.
./la --la-weather 1707099657000 -15417000 -12240000 435
./la --la-weather 1707099657000 -16440000 -12910000 1200
./la --la-weather 1707099661000 -16030000 -13060000 6800
./la --la-weather 1707099663000 -15940000 -13010000 5200
# Daylight comparison on the same strip.
./la --la-weather 1707084027000 -15940000 -13010000 5200
./la --la-weather 1707092753000 -15940000 -13010000 5200
```

[Archived pilot reports](https://mesonet.agron.iastate.edu/cgi-bin/request/gis/pireps.py?sts=2024-02-04T00:00:00Z&ets=2024-02-06T12:00:00Z&artcc=ZLA&fmt=csv)
name these approaches. The heights and times come from the reports.
The last three UTC reports are on February 5.

| PST | UTC | Type | Runway | Reported ft | Estimated touchdown PST |
| --- | --- | --- | --- | ---: | --- |
| 13:37 | 21:37 | A321 | 06R | 1,800 | 13:39:24 |
| 14:00 | 22:00 | B737 | 07R | 400 | 14:00:24 |
| 16:25 | 00:25 | B738 | 07R | 700 | 16:25:50 |
| 18:20 | 02:20 | B738 | 07R | 900 | 18:21:00 |
| 18:21 | 02:21 | B738 | 07L | 900 | 18:22:06 |

[LAWA's flow guide](https://www.lawa.org/sites/lawa/files/documents/LAX%20Air%20Traffic%20Flows.pdf)
describes reversal in easterly winds. The [FAA operations plan](https://www.fly.faa.gov/adv/adv_otherdis?adv_date=02042024&advn=83)
listed wind at LAX and a separate 06L/24R closure. The closure was already
in effect. The [quarterly report](https://www.lawa.org/sites/lawa/files/documents/Quarterly%20Report%201Q24.pdf#page=15)
supports mixed use of 06R, departures on 07L and arrivals on 07R.

The simulation covers 13:37 to 18:24 PST, through the last estimated rollout.
These are replay boundaries. The exact ATC switch times are unknown. Other
hours, including Monday reports of easterly operations, retain the usual
model. Approximate touchdowns use the [threshold elevations and 3° slopes](https://www.airnav.com/airport/KLAX)
and 69 m/s approaches. Reports have minute precision and no aircraft identity.
Treating each as a separate arrival, staggering other movements about 182 s
apart on each runway and assigning L, B5 and H1 as the eastbound exits
are illustrative choices.

[FAA approach lighting](https://www.faa.gov/about/office_org/headquarters_offices/ato/service_units/techops/navservices/lsg/malsr)
sets the 200 ft spacing, crossbar and direction of the five flashers.
The [temporary closure crosses](https://www.faa.gov/Air_traffic/publications/aim_html/chap2_section_3.html),
[landing lights](https://www.faa.gov/air_traffic/publications/aim_html/chap4_section_3.html)
and [tire spray](https://ntrs.nasa.gov/citations/19870015025) are modeled.
The three archived radar samples give 0.80, 1.30 and 4.10 mm/h at the close
camera. They do not measure water depth on the runway.

## Geometry

The [FAA data for LAX effective 24 December 2026](https://www.airnav.com/airport/klax) give the two physical ends, widths, displaced thresholds and lighting equipment. Convert the decimal minutes to signed WGS84 degrees, project to EPSG:32611, then subtract (385288, 3768814) m. Values here run east end to west end. The local projected distance differs slightly from the published ground length.

| Runway | East end in m | West end in m | Projected length in m | Width in ft |
| --- | --- | --- | ---: | ---: |
| 24R | −14832.46, −11083.36 | −17536.49, −11377.80 | 2720.01 | 150 |
| 24L | −14566.69, −11268.95 | −17864.23, −11627.95 | 3317.03 | 150 |
| 25R | −12801.88, −12466.88 | −16716.83, −12893.23 | 3938.10 | 150 |
| 25L | −13076.99, −12742.09 | −16438.16, −13108.09 | 3381.04 | 200 |

The [FAA airport diagram for cycle 2613](https://aeronav.faa.gov/d-tpp/2613/00237AD.PDF) shows rapid exits from the outer runways toward the inner pair. [Mapped taxiways and holding lights](LAXTAXI.md) place the first seven simulated exit paths on surveyed centerlines. On the updated desktop, west-flow arrivals follow the surveyed guides to the terminal. Crossings, timing and stand assignments are simulated. The historical east-flow exits are shorter. The [FAA lighting](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_1.html) and [marking](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_3.html) references guide the aiming marks, threshold bars, 50 ft centerline lights, end colors and approach cues. The painting simplifies individual lights and paint at small scales.

## Traffic assumptions

[Los Angeles World Airports, fourth quarter 2025 noise report](https://www.lawa.org/sites/lawa/files/2026-03/LAX%204q25_20260319_Quarterly%20Report.pdf#page=15), pages 15–16, reports 713 average daily westward departures and 694 westward arrivals, out of 785 and 784 in all directions. Outside the dated storm replay the simulation uses those westward totals all year. It omits alternating over-ocean configurations, live flight schedules, other closures and seasonal demand changes.

The 24 blue hourly bars in each page 16 chart were measured from the PDF's vector rectangles. Scale each series to its published westward total, round down and allocate the remainder in order of descending fractional parts, earliest first for ties. The Pacific clock selects the hourly buckets. The 24-hour reference totals apply to ordinary days. A daylight saving transition skips or repeats an hour.

The period shares on page 15 weight the north and south streams. Arrivals use 24R and 25L, departures use 24L and 25R. Less common runway assignments are redistributed between those main roles. Aircraft are staggered within each hour with a stable variation up to nine seconds. The type tables on pages 17–20 support the sample of A320, A321, A321neo, 737-800, 787-9 and 777-300ER traffic. The mix of types, colors, speeds, flare, acceleration and rollout timing are illustrative.

The shared airframe outlines use nominal dimensions from the [aircraft catalog](../../src/airframes.blood). At overview scale the silhouettes enlarge by up to 2.9 times for legibility. At zoom 1.25 and above the renderer uses nominal dimensions. Ground position and shadow displacement stay in projected metres throughout.

## Aircraft lights and color

The shared [flight lights](../../docs/FLIGHT-LIGHTS.md) use the local
runway phase. Lined-up departures show taxi lights until the roll.
Arrivals keep landing lights and strobes through the turn until the
tail clears the pavement. The red beacon and navigation lights stay
on during taxi. Clearance here is an approximation from the runway
width, heading and length, not a surveyed holding point.

[LAWA's 2025 revenue operations](https://www.lawa.org/sites/lawa/files/2026-01/aircarrier%202025.pdf#page=1)
weight the simulated carrier assignment across 544,550 movements.
The six scheduled types keep their own distribution. The common
[aircraft catalog](../../src/airpaint.blood) rejects incompatible
operator and type pairs. Those flights, unrepresented carriers and
the February replay keep neutral paint. These are simulated colors
for the body and engines. No individual aircraft is identified.

## Verification

The release tests check the four lengths, daily flight totals, separation of movements on each runway, continuous travel through the roll and exit, aircraft visibility, replay after a clock jump and occlusion. The public-map harness used LAG1, LRS1, LRT1 and the central LAH1 buildings. Eight day and night 2560 × 1664 printable frames matched byte for byte on two runs. No personal wallpaper inputs were used.

## Terminal complex and courtyards

County record 1654917 covers a connected 145,319 m² airport complex. Its 677 half-metre vertices after rounding and removal of collinear points exceed the 640-edge limit of the broad building pass. The small supplementary table restores that one object alongside the central LAH1 edition. The original regional files and their hashes remain unchanged.

[County of Los Angeles, LARIAC, Pictometry and EagleView, Countywide Building Outlines 2020](https://www.arcgis.com/home/item.html?id=e6a1e375e12a4fe6849d896a26ec028a), accessed December 29, 2026 Pacific time. The [County terms of use](https://egis-lacounty.hub.arcgis.com/pages/terms-of-use) and [regional data credits](../../docs/la/BASINBUILDINGS.md#sources) apply. The County provides the survey for information without warranty. No endorsement is implied.

The original eight rings include seven courtyards. A topology-preserving 0.5 m simplification followed by quarter-metre rounding brings the base to 584 edges and 145,254 m². The revised outline has no positive-area intersection with other LAH1 buildings in the terminal area. The nearest runway edge is about 243 m away. This is a dated outline. Later terminal construction, bridges and individual gates may differ.

[USGS 3DEP, CA Los Angeles 1 B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) covers winter 2023–24. Nine level-nine nodes provide 210,144 points. For each of 25,185 unclassified returns inside the terminal, the preparation subtracts the median elevation of the nine nearest ground returns outside. The resulting relative-height quartiles are 10.56, 14.71 and 21.19 m. Terrain under the building and exact roof surfaces cannot be observed by this calculation.

The preparation pools heights from 2.5 to 45 m into 14 m squares aligned with runway 25R. Cells with at least four returns contribute a median. Breaks at 12.5, 17.5, 23.5 and 30.5 m separate the five bands. Each level uses its median cell height. Upper bands are simplified, clipped to the preceding footprint and stripped of small isolated patches. Their edges model the principal roof steps. The glass, roof materials and evening illumination are illustrative.

| Height | Area inside this band | Edges |
| ---: | ---: | ---: |
| 10.3 m | 145,254 m² | 584 |
| 14.5 m | 105,709 m² | 482 |
| 20.1 m | 59,188 m² | 188 |
| 26.2 m | 28,757 m² | 66 |
| 34.1 m | 7,063 m² | 19 |

Use Python 3.12, Shapely 2.2.0, NumPy 2.3.5, SciPy 1.18.1, pyproj 3.8.0, laspy 2.7.0 and lazrs 0.9.0. The first command fetches one County page and nine USGS nodes. The second repeats the comparison offline. The generated table in `src/laxhall.blood` holds 1,374 unsigned words. Each band starts with its height in decimetres in the high 16 bits and a ring count in the low 16 bits. Each ring has a vertex count followed by pairs of 12-bit quarter-metre coordinates relative to (−15800, −12600) m.

```sh
python3 tools/terrain/lax_terminal.py /tmp/lax-survey --download
python3 tools/terrain/lax_terminal.py /tmp/lax-survey
blood test --release --guard -k 'LA LAX'
```

For the combined viewer, repeat the morning, evening, two-second and takeoff commands above and add `./la --la-view 1798478546000 -15300000 -12000000 1600` and `./la --la-view 1798514508000 -15300000 -12000000 1600` to inspect the terminal. All six public-map frames passed the release viewer's printable check and reproduced byte for byte. Each band is checked for winding, area, edge count and separation from all four runways.
