# Traffic and streetlights in the expanded valley

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798418773000,11837,14084"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-sloan-dusk.webp?v=28c1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-sloan-dusk.gif?v=28c1" alt="White headlights and red tail lamps on the separate I-15 carriageways. South Las Vegas Boulevard follows a different line at right." width="640"></picture></a>

[Visit the southern corridor at dusk](https://xberenguer.github.io/mini-world-blood/#view=1798418773000,11837,14084) · [Full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-sloan-dusk-view.webp?v=28c1) · [Same camera at 10 pm](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,11837,14084) · [Sloan bend in daylight](https://xberenguer.github.io/mini-world-blood/#view=1798479000000,11244,11580)

At this camera the two freeway carriageways each have three mapped lanes. South Las Vegas Boulevard has one each way. The 2025 Nevada counts near Sloan put the freeway at 47,500 vehicles a day and the boulevard at 2,300. These are two-way annual daily averages. The ratio changes by time and direction. You may go several seconds without seeing a car on the boulevard.

## How the cars get there

* The map follows the [registered pavement](MOUNTAINROADS.md) using the same oblique projection and December 26 Nevada survey. The expansion adds 41,663 directional routes on top of the existing city fleets. The 42,169 streams are schedules for generating traffic. They do not describe the number of cars visible at once.
* Both directions near Sloan use measured hourly lane patterns. The next 170 routes use a short count or a matched hourly profile. The remaining 41,491 routes use estimates, including some constrained by annual counts. Quiet roads, ramps and freeways have different demand. There is no live vehicle feed.
* Every driver has a departure slot, lane, speed and lamp settings. A car keeps its identity as it crosses a section boundary. Short changes in lane alignment ease through successive bends. Where mapped, traffic passes behind a bridge deck and reappears on the other side. A queue releases progressively. Typical signal timing here is simulated. The model does not know every turn restriction, phase plan or driveway.
* The original city owns its existing roads. Some rural tracks, access-controlled roads and incomplete junctions are held out. A road drawn in the background need not carry traffic. A quiet view may also be between arrivals.

## What the lights measure

The [seasonal grid](TERRAIN-BUILD.md) uses [VIIRS night measurements](https://eogdata.mines.edu/products/vnl/) to estimate the brightness of a neighborhood. Those measurements cover hundreds of meters. They set ambient light and help scale the windows on the [additional buildings](OUTERHOMES.md). Terrain can stay dark next to a busy freeway.

The [city inventory](https://mapdata.lasvegasnevada.gov/clvgis/rest/services/Transportation/Streetlights/MapServer/0) gives much finer positions. Of 54,460 records reviewed, 7,468 matched the selected roads outside the earlier city. This includes 7,434 entries labeled CLV and 34 labeled CNTY. The renderer uses measured positions and models the glow. It does not infer a working bulb, its exact color, brightness or operating schedule from the record. Other municipalities are only partly covered. Missing records leave local lighting uncertain.

## Try it locally

After preparing the [base region](VALLEYWORK.md#download-prepared-data), use a new directory when staging a replacement. From the repository root run the command below to fetch all eight verified numeric files. Use an empty destination and keep the old one until you have checked the new view.

```sh
mkdir region-new
python3 -B tools/terrain/stage.py native region-new --supplements --homes
```

The browser streams the two small layers after the terrain and buildings. The extra files total 4,833,870 compressed bytes. A missing or damaged supplement leaves the base map available.

## Sources and inspection

Roads © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via [Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html). Derived databases are shared under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Positions from City of Las Vegas TEFO, [public streetlights layer](https://www.arcgis.com/home/item.html?id=e156fc0dcabc4bc990b9b85c74778b17). The December 28 retrieval date describes the snapshot. Fixture inspection dates are unknown. The city gives no guarantee of current status.

Demand uses [NDOT traffic information](https://www.dot.nv.gov/doing-business/about-ndot/ndot-divisions/operations/traffic-information), [station 0030011](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030011.pdf) for April 15–16, 2025, and the [2025 FHWA TMAS volume table](https://www.arcgis.com/home/item.html?id=5a9462b519854ec6a2334b3c0bdfc3c1). The directory year in that station link differs from the dates printed in the report.

[Route generator](../tools/outer_pack.py) · [Binary checks](../tools/check_outer_pack.py) · [Light positions](../tools/lamp_source.py) · [Lamp encoding](../tools/rim_lights.py) · [Source and transport hashes](../tools/terrain/export.py)

To find places that need another look, run the offline audit with NumPy. The CSV includes all 10,752 sections, their camera coordinates and counts of data records. A traffic window is a route intersecting a section. The light score can be affected by the next block or a commercial yard. Inspect the actual view and the source geometry before changing a surface.

```sh
python3 -B tools/terrain/audit_light.py region-new \
  --traffic region-new/mountain-traffic.bin \
  --lamps region-new/mountain-lamps.bin --csv inspection.csv
```

### Finding places to check at night

With the pinned `night.npy` produced by the [terrain build](TERRAIN-BUILD.md), add `--relative /path/to/night.npy` to the audit. The extra columns compare each section with at least eight others in the same development and land-cover bands. The comparison keeps the section itself out of its reference median. A positive score means greater measured brightness than the group, and a negative score means less. The score is the difference between the base-two logarithms of one plus each radiance value. It helps prioritize a visual check. It cannot establish a missing pole or an individual window.

The December expansion has roads in 1,888 sections fully outside the original city. Of these, 1,886 intersect a regional traffic window. [Sandy Valley Back Road](https://www.openstreetmap.org/way/14302693) accounts for the two remaining sections. The through route has a compacted surface and is outside the paved network. Section coverage does not guarantee traffic on every road.

The audit counts the part of each footprint on each side of a section edge. A negative pole count means the survey has no coverage there. Zero means the section falls inside the survey extent and contains no registered pole. Coverage can be incomplete even within the boundary. Traffic windows use the same sign convention. A negative development score means no coverage. Nearly empty terrain sections can lack a development reading.
