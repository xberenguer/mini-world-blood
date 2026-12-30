# Traffic and streetlights in the expanded valley

[Whole-map road checks and unresolved access gaps](ROADNETWORK.md) · [Desktop release checks](ROADCHECKS.md)

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798418773000,11837,14084"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-sloan-dusk.webp?v=28c1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-sloan-dusk.gif?v=28c1" alt="White headlights and red tail lamps on the separate I-15 carriageways. South Las Vegas Boulevard follows a different line at right." width="640"></picture></a>

[Visit the southern corridor at dusk](https://xberenguer.github.io/mini-world-blood/#view=1798418773000,11837,14084) · [Full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-sloan-dusk-view.webp?v=28c1) · [Same camera at 10 pm](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,11837,14084) · [Sloan bend in daylight](https://xberenguer.github.io/mini-world-blood/#view=1798479000000,11244,11580)

At this camera the two freeway carriageways each have three mapped lanes. South Las Vegas Boulevard has one each way. The 2025 Nevada counts near Sloan put the freeway at 47,500 vehicles a day and the boulevard at 2,300. These are two-way annual daily averages. The ratio changes by time and direction. You may go several seconds without seeing a car on the boulevard.

## How the cars get there

* The map follows the [registered pavement](MOUNTAINROADS.md) using the same oblique projection and December 26 Nevada survey. The expansion adds 41,663 directional routes on top of the existing city fleets. The 42,169 streams are schedules for generating traffic. They do not describe the number of cars visible at once.
* In the VFO1 baseline, both directions near Sloan use measured hourly lane patterns. Another 170 directions use a short count or matched hourly profile. The other 41,491 use estimates, some constrained by annual counts.
* The [Henderson replay](#a-signal-near-aventura-park) replaces two of those estimates with directional counts on the existing routes. That leaves 41,489 estimated directions with the override. The number of routes stays the same. Quiet roads, ramps and freeways have different demand. There is no live vehicle feed.
* Every driver has a departure slot, lane, speed and lamp settings. A car keeps its identity as it crosses a section boundary. Short changes in lane alignment ease through successive bends. Where mapped, traffic passes behind a bridge deck and reappears on the other side. A queue releases progressively. Typical signal timing here is simulated. The model does not know every turn restriction, phase plan or driveway.
* The original city owns its existing roads. Some rural tracks, access-controlled roads and incomplete junctions are held out. A road drawn in the background need not carry traffic. A quiet view may also be between arrivals.

### Desktop verification

Run `./projector --road-check` with the packaged files. The
[desktop check](ROADCHECKS.md#coverage-by-system) covers 3,746 controls,
ten directional access holds and 124 reduced directions. The original
schedule has 90,795,106 weekly entries. Both directions at Anthem used
the same 53,200 weekly entries in profile 124. The [release check](../src/roadcheck.blood)
compares all 168 hours of each replacement with the [Anthem allocation](../src/anthemtests.blood).
Replacing those two schedules with 28,128 westbound and 46,772 eastbound
gives **90,763,606** weekly entries. The check also reconstructs the original
total to catch an unrelated change elsewhere. A single trip
can cross several links. In 236 directions, multiple streams share a
position along part of the route.

For the adjoining [Jean survey boundary](world/JEAN.md#release-checks),
check all six lanes at both scales. Inside the city, use the
[arterial counters](ARTERIALS.md) and keep the
[Spring Mountain and Sands shortfall](ROADCHECKS.md#counter-and-branch-checks)
separate from outer-valley demand.

## Where a road leads

The [local demand review](../tools/quiet_roads.py) changes 62 pairs of
unmetered directions in the registered regional inventory. It considers
legal network connections, barriers, length, service and driveway contacts
and nearby development. A crossing on another level provides no access.
Counted roads, plausible through routes and ambiguous map cuts keep their
profiles. A fractional daily carry lets an hour have no car. These are
estimates, including where the model has only indirect evidence.

A [directed access check](../src/rimaccess.blood) also holds modeled
through trips on five disconnected pieces. Viento Puntero Drive
(240203826) and Los Feliz Street (438650324) have a barrier and only
construction links beyond the isolated piece. South Kiel Street
(1186358527) has a proposed connection. Edwards Bay Court (1472499740)
and Dean Harbor Court (1472499741) depend on a construction approach.
These are OpenStreetMap way numbers in the December 26 snapshot.
Check access again with each survey. Private activity remains unknown.

At camera `11947 16460` the [Knight Ranch Road turn](https://www.openstreetmap.org/node/137146536)
leads away from South Las Vegas Boulevard. The mapped branch reaches
a [gate](https://www.openstreetmap.org/node/3303032720). Tracks continue,
but we found no corresponding [NDOT count](https://gis.dot.nv.gov/trina/)
or paved through route. The default class profile gave it 570 movements
per day. The [visit model](../src/rimvisit.blood) replaces that profile.
One existing southbound driver can turn, wait at the far end and rejoin
an existing northbound slot. The approach includes four upstream signals.
The 2025 count stations 0030011 and 0035360 are near Sloan, well north
of this turn. Neither measures turning traffic here.

The estimate uses one visit per thousand eligible southbound slots on
weekdays and three per thousand at weekends, from 8 AM until 4 PM local
time, at most one departure per hour. These are scenario choices. The
2026 replay has 388 round trips, 139 days without a visit and the same
839,500 boulevard slots. At `1798485708512` a vehicle turns off, returning
at `1798489790454`. The second trip that day leaves at `1798501265844` and
rejoins at `1798505278867`. At `1798518101000` the branch is empty.
The [full-year check](../src/roadvisits.blood) preserves the ticket through
both turns, compares the queued arrival and checks opposing clearance.
The 2.5-second selection margin is an estimate. Sixty visits used a
different eligible booking to keep the turn clear.

## A flood closure at Alexander and Puebla

[Watch cars stop at the three approaches](PUEBLA.md) during a September 2023 Clark County closure report. The replay follows the minute of the bulletin and tracks each delayed car as traffic resumes.

## A signal near Aventura Park

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798594212884,13568,5824"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-anthem-signal.webp?v=29a"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-anthem-signal.gif?v=29a" alt="Red tail lamps line up on Bicentennial. The queue clears in stages as the signal changes." width="750"></picture></a>

One simulated signal cycle at 10× speed. Open the image to watch the queue in real time.

[Watch the queue form](https://xberenguer.github.io/mini-world-blood/#view=1798594166884,13568,5824) · [See the red light](https://xberenguer.github.io/mini-world-blood/#view=1798594212884,13568,5824) · [Watch the green](https://xberenguer.github.io/mini-world-blood/#view=1798594218884,13568,5824) · [Check again after 38 seconds](https://xberenguer.github.io/mini-world-blood/#view=1798594256884,13568,5824) · [Compare 2 AM](https://xberenguer.github.io/mini-world-blood/#view=1798538400000,13568,5824)

Just left of center, follow the red tail lamps up the diagonal on Bicentennial Parkway. At 5:30:12 PM PST on Tuesday, December 29, 2026, 19 modeled eastbound vehicles and four westbound vehicles wait at Anthem Highlands Drive. The two directions get green together six seconds later. Watch the line shorten from the front. Several vehicles can share a character at this scale.

[NDOT station 0031546](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0/query?where=Name%3D%270031546%27&outFields=Name%2CROUTE_NAME%2CSTREET_FRO%2CSTREET_TO%2CLAT_DECIMAL%2CLON_DECIMAL%2CAADT_2025&returnGeometry=false&f=json) lies about 118 m northeast of the junction, toward Sun City Anthem Drive. Its [March 11–18, 2025 report](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0031546.pdf) records 30,279 westbound and 50,340 eastbound passages over 168 hours. We join Tuesday at 11 AM and use the annual directional split of 4,036 to 6,711. Scaling to the station's rounded 10,700 daily average gives 28,128 westbound and 46,772 eastbound reservations per ordinary week. The [model](../src/anthem.blood) rounds cumulative shares within each direction. Delays can shift a crossing into another hour.

The December 26 [road survey](MOUNTAINROADS.md) maps signals on the [eastbound](https://www.openstreetmap.org/node/13464809367), [westbound](https://www.openstreetmap.org/node/13464809368) and [northbound](https://www.openstreetmap.org/node/13464809366) approaches and the [north driveway](https://www.openstreetmap.org/node/13464809369). Southbound vehicles wait offscreen until the driveway can release them. The four curb lights and the 95-second cycle are illustrative. Each axis has 42 seconds of green, four of amber and 1.5 of clearance. Each approach shares one through slot at the crossing. The 1.9-second release spacing follows an [FHWA reference](https://ops.fhwa.dot.gov/publications/fhwahop09008/chapter3.htm). Cross-street demand, lane assignments and stops are estimates. Turning counts, pedestrian and bus conflicts, and the local phase plan still need field checks.

<details>
<summary>Repeat the checks</summary>

Use the current traffic supplement and the two-page hourly report above. The [offline check](../tools/check_anthem.py) needs Python and pypdf (tested with 6.21.4). It checks the input digests, unique route keys, gate positions and the two hourly profiles used by the [Blood tests](../src/anthemtests.blood). Keep both files outside the checkout. Run the last two commands in a separate prepared city directory.

```sh
python3 -B tools/check_anthem.py "$city/mountain-traffic.bin" "$hourly_pdf"
blood test --release --guard -k Anthem
./projector --ascii-check
./projector --mountain-sequence 1798594166884 13568 5824 96 1000 940 643 470 357
```

The macOS release passed the 430-frame ASCII survey and the 96-frame cycle. A cold render matched the crop at frame 46 byte for byte. Repeating the original camera and clock after other views restored the full frame. Complete cells in the overlap agreed after a 10 by 14 pixel pan.

A separate release probe sampled the four route clocks every 100 ms for one hour starting at the sequence time. It counted a crossing from the upstream hold line to the far carriageway centerline, or from the first mapped point on the driveway exit. Both axes occupied those intervals in 4,469 of 36,000 samples at `e83ae53` and zero after the change. These observations describe simulated overlap only. Across five paired runs, the median process CPU time for those four route calculations rose from 26 to 48 µs per sample on one Mac. This excludes drawing, display and the rest of the city.

</details>

## Cheyenne Avenue at Commerce Street

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798592430000,-4304,-5300"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-commerce.webp?v=29b"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-commerce.gif?v=29b" alt="Cheyenne traffic clears in several lanes before cars on Commerce cross the intersection." width="705"></picture></a>

[Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-commerce-view.webp?v=29b) · One modeled cycle at 12× speed. Select the clip to replay at normal speed.

[Wait on Commerce](https://xberenguer.github.io/mini-world-blood/#view=1798592420000,-4304,-5300) · [Cross Cheyenne](https://xberenguer.github.io/mini-world-blood/#view=1798592430000,-4304,-5300) · [Watch Cheyenne flow again](https://xberenguer.github.io/mini-world-blood/#view=1798592485000,-4304,-5300)

At 5:00:20 PM PST on Tuesday, December 29, 2026, look at the center of this North Las Vegas crossing. Seven modeled cars wait southbound and three northbound. Ten seconds later, three cars from each direction are crossing. At 5:01:25, Cheyenne has the green. Its three lanes in each direction can leave together. If a lane runs out of green, later arrivals in neighboring lanes wait too. Otherwise those cars could stop inside the intersection while waiting for their turn at the next merge.

The [NTSB investigation HWY22FH004](https://www.ntsb.gov/investigations/Pages/HWY22FH004.aspx) documents the intersection in 2022. The [Technical Reconstruction Factual Report, docket item 021, pages 4–7](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=021+North+Las+Vegas+Technical+Reconstruction+Factual+Report+%28Final%29-Rel.pdf&ID=14947760#page=5) records three through lanes each way on Cheyenne and separate signal heads. Table 1 gives 4.7 s of amber for Cheyenne and 3.6 s for Commerce. The model keeps those intervals. The [December map](https://www.openstreetmap.org/#map=19/36.21797/-115.14309) supplies the four separate approach signals. Each direction has one approximate far-side indicator in the scene.

The [simulated 95 s cycle](../src/commerce.blood) gives Cheyenne 45 s of green, then opens Commerce at 59.2 s for 20.6 s. The gaps allow for clearance and turns. The model keeps the existing through traffic estimates and uses a 1.9 s queue headway. [NDOT's 2025 counts on Commerce](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0/query?where=Name%20IN%20%28%270036308%27%2C%270030497%27%29&outFields=Name%2CROUTE_NAME%2CLOCATION_D%2CAADT_2025&returnGeometry=false&f=json) differ by location. The daily average of 7,650 near Princess Avenue matches the route budget. The station north of Cheyenne counted 12,300. Actual turns, current controller sequencing, bus and pedestrian conflicts and queue lengths need separate observations before applying that higher count here.

<details>
<summary>Check the four approaches</summary>

The [offline check](../tools/check_commerce.py) uses the current traffic supplement. It confirms both crossing points and the lane counts, then tries all 95 whole-second offsets. The 78 s offset minimizes estimated unqueued wait for upstream arrivals weighted by weekly traffic. Run the last two commands in a separate prepared city directory.

```sh
python3 -B tools/check_commerce.py "$city/mountain-traffic.bin"
blood test --release --guard -k Commerce -k Anthem
./projector --ascii-check
./projector --mountain-sequence 1798592400000 -4304 -5300 96 1000 1040 650 470 357
```

An isolated release probe sampled the four route clocks every 100 ms from 5 to 6 PM. It counted an occupied approach from its hold line to the far Cheyenne centerline on Commerce, or about 12 m past the Commerce centerline on Cheyenne. Both axes occupied those intervals in 10,081 of 36,000 samples at `a6043b7` and zero afterward. Within 12 s of free travel before the hold lines, peak stopped counts fell from 41 to 19 westbound and 36 to 7 eastbound. A second sweep sampled the Friday schedule every 17.003 s from midnight PST on January 1, 2027. All 5,081 samples stayed clear of simultaneous crossings and the local counts held when the probe included 30 more minutes of traffic history.

The macOS release passed the 430-frame ASCII survey. All 460,224 complete cells in the sequence matched printable glyphs with at most two colors each. Frame 85 matched a cold render. The full frame repeated exactly after a time jump, and complete cells agreed across a 10 by 14 pixel pan. Across five paired runs on one Mac, median process CPU per frame including startup and capture was 44.09 ms before and 44.62 ms after. Run-to-run variation exceeded that difference. The isolated four-route probe took 0.568 and 0.600 ms per sample respectively.

</details>

## Russell Road at Grand Canyon Drive

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798593452000,-4566,5948"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-russell-grand.webp?v=29a1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-russell-grand.gif?v=29a1" alt="A red queue forms below and left of center. Cars move along Russell Road together before the light changes for Grand Canyon Drive." width="640"></picture></a>

[See the queue](https://xberenguer.github.io/mini-world-blood/#view=1798593487000,-4566,5948) · [Full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-russell-grand-view.webp?v=29a1) · [Cross on Grand Canyon](https://xberenguer.github.io/mini-world-blood/#view=1798593537000,-4566,5948) · [Quiet hour](https://xberenguer.github.io/mini-world-blood/#view=1798887600000,-4566,5948)

At 5:18:07 PM PST on Tuesday, December 29, 2026, the light on Russell has just turned green. Six eastbound cars wait on the lower-left diagonal and three face them. Five seconds later, two from each direction are crossing. Fifty seconds after the first green, watch the other diagonal move.

The [RTC project report, page 65](https://assets.rtcsnv.com/wp-content/uploads/sites/4/2021/12/08083747/Project-Status-Report-Combined.pdf#page=65) lists this signal project as complete in February 2020. The [December road map](https://www.openstreetmap.org/#map=19/36.08513/-115.30666) gives four signal locations. The two through directions on each street share a modeled 40 s green followed by 4 s of amber and 3.5 s with both axes red. The [simulation](../src/rimpaired.blood) releases waiting drivers 1.9 s apart. It uses one stream per approach and places a representative indicator near each far corner.

The 2025 two-way average at [NDOT station 0031556](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0/query?where=Name%3D%270031556%27&outFields=Name%2CROUTE_NAME%2CLOCATION_D%2CAADT_2025&returnGeometry=false&f=json), 310 feet north of Russell, was 8,550 vehicles a day. The existing Grand Canyon through routes average 2,800. Turning volumes, individual lane use, pedestrian and bus conflicts, and current controller timing need field checks. Raising both through counts to the nearby total would also change traffic outside this intersection.

<details>
<summary>Check the crossing and the next lights</summary>

The [offline check](../tools/check_rim_pairs.py) verifies the pinned map, signal IDs and marker positions, lamp offsets, crossing knots and reservations. Use Python 3.10 or newer. Run the last two commands in a prepared city directory outside Git.

```sh
python3 -B tools/check_rim_pairs.py "$city/mountain-traffic.bin"
blood test --release --guard -k Russell
./projector --ascii-check
./projector --mountain-sequence 1798593452000 -4566 5948 96 1000 1100 706 360 252
```

A release probe compared the four approaches with `ed411ba`. It sampled every second for one hour and counted a car from its hold line to the farther shared road knot. At 1 PM on Sunday, December 27, simultaneous occupancy on both axes fell from 343 of 3,600 samples to zero. The same 1,060 tickets were issued. At the next two signal lines, 849 crossings fell inside that hour, up from 847. A delay can shift a crossing into another hour. The Saturday 11 AM and 3 AM tests on January 2 also cleared all 338 and four overlapping samples respectively.

Across 6,624 samples 91.301 s apart starting at midnight PST on December 27, overlapping samples at Russell and Fort Apache fell from 708 to 552. At Russell and Hualapai they fell from 1,136 to 936. Seven paired CPU runs of 18,000 four-approach samples each took a median 13.30 microseconds per sample before and 12.74 after, excluding drawing. The macOS release passed 430 ASCII frames. All 248,832 cells in the clip matched printable glyphs. Frame 40 matched a cold render and a pan preserved the overlapping complete cells.

A second timing check at Hualapai counted a narrower crossing interval, from 550 ms before the near knot to 550 ms after the far knot. Simultaneous samples there rose from 297 to 331 of 6,624. That tradeoff remains open. Compare both intervals when refining the offset and keep the same ticket schedule.

</details>

## Warm Springs Road at Cimarron Road

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798421464000,-988,6004"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-cimarron-warm.webp?v=29a1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-cimarron-warm.gif?v=29a1" alt="The white line of westbound headlights moves across Cimarron while red tail lamps climb the opposite side of Warm Springs Road." width="640"></picture></a>

[Both sides waiting](https://xberenguer.github.io/mini-world-blood/#view=1798421499000,-988,6004) · [Full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-cimarron-warm-view.webp?v=29a1) · [Cimarron moves](https://xberenguer.github.io/mini-world-blood/#view=1798421549000,-988,6004) · [Sunday at midday](https://xberenguer.github.io/mini-world-blood/#view=1798406869000,-988,6004)

At 5:31:39 PM PST on Sunday, December 27, 2026, eight modeled eastbound cars and four westbound cars wait on Warm Springs. Watch the red tail lamps below the center. Five seconds later, two cars from each side are crossing. By 5:32:29, both directions on Cimarron have the green.

[Clark County approved the signal and widening project in 2022](https://clark.legistar.com/LegislationDetail.aspx?GUID=08CDDD36-0C68-4E51-9DFA-5F1DCA0E38EA&ID=5568566). [The county recorded the switch-on](https://content.govdelivery.com/accounts/NVCLARK/bulletins/36c653f) on August 3, 2023. At that time [local reporting](https://www.ktnv.com/traffic/warm-springs-cimarron-gets-new-traffic-signal-thanks-to-sierra-vista-high-school-students) put daily traffic at about 17,000 on Warm Springs and 3,500 on Cimarron. Through traffic in the scene averages 6,800 and 2,800 respectively. The model follows [four mapped approaches](https://www.openstreetmap.org/#map=19/36.05555/-115.27017) with one scheduled stream each. Current lane-by-lane counts, turning traffic, pedestrian calls and school travel remain open questions.

The [simulated signal](../src/rimpaired.blood) runs one second earlier than the previous eastbound cycle. The two directions share a 40 s green and release a queued car every 1.9 s. A check across 95 candidate offsets considered the queues east at Buffalo and west at Durango as well as the four stop lines here.

<details>
<summary>Repeat the Warm Springs checks</summary>

Use Python 3.10 or newer. Run the final two commands in a prepared city directory outside Git.

```sh
python3 -B tools/check_rim_pairs.py "$city/mountain-traffic.bin"
blood test --release --guard -k Cimarron -k Russell
./projector --ascii-check
./projector --mountain-sequence 1798421464000 -988 6004 96 1000 1100 706 360 252
```

The same [crossing test](#russell-road-at-grand-canyon-drive) compared this clock with `c84b95e` and preserved all 4,476 reservations across eight sampled hours. Sunday at 1 PM retained 732 tickets and reduced simultaneous occupancy from 20 of 3,600 samples to zero. Saturday at 11 AM went from 15 to zero and 3 AM stayed clear.

In the weekly sweep the two axes occupied the crossing together in 31 of 6,624 samples before and zero after. Stopped-car observations fell from 21,183 to 16,202 here and from 21,048 to 9,246 at the next two signals. None of those six queues grew longer at its peak. The neighboring crossings also had fewer overlapping samples, from 855 to 669 at Durango and from 367 to 248 at Buffalo.

Seven paired CPU runs of 18,000 samples took a median 17.47 microseconds per four-route sample before and 17.20 after. These timings exclude drawing. The macOS release passed 430 ASCII frames, matched all 248,832 printable cells in the clip and reproduced frame 40 from a cold start. The pan overlap and the earlier Russell frame matched exactly.

</details>

## Carey Avenue at North Las Vegas Boulevard

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798421246000,-2184,-5492"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-carey.webp?v=29a1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-carey.gif?v=29a1" alt="Eastbound tail lights climb diagonally across Carey. After the last car clears, headlights and tail lights move along the boulevard." width="640"></picture></a>

[Carey moves](https://xberenguer.github.io/mini-world-blood/#view=1798421254000,-2184,-5492) · [Boulevard moves](https://xberenguer.github.io/mini-world-blood/#view=1798421266000,-2184,-5492) · [Full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-carey-view.webp?v=29a1)

At 5:27:26 PM PST on Sunday, December 27, 2026, six eastbound cars wait on Carey. Eight seconds later five are crossing, and twelve seconds after that cars on the boulevard move through in both directions.

The [mapped intersection](https://www.openstreetmap.org/#map=20/36.20314/-115.11818) has four approach signals and four [signalized pedestrian crossings](https://wiki.openstreetmap.org/wiki/Key:crossing:signals). Each exit crosswalk connects to the opposite approach and lies 61 to 73 m along the road from the entry signal. The [pack builder](../tools/outer_pack.py) groups signals less than 52 m apart. Here it assigned a second red to the departing cars, backing them into cross traffic.

The [vehicle scheduler](../src/rimclock.blood) now honors the entry red once, preserving the crosswalks and all other controls. This follows the near-side stop line convention in [FHWA section 3B.19](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part3.pdf#page=37). These skew roads have the same axis code in the pack. Their four simulated approach clocks still run independently, so the streets can move at the same time. There are no signal lamps drawn here. The scene omits temporary lane shifts from the [city's 2026 construction project](https://www.cityofnorthlasvegas.com/Home/Components/News/News/550/).

Each direction keeps one estimated through stream. The [northeast](https://www.openstreetmap.org/way/1034421666) and [southwest](https://www.openstreetmap.org/way/1069201486) boulevard approaches each map four lanes, including turn lanes. Neither Carey approach gives a lane count in the December extract. The queues are simulated. Local turning volumes, pedestrian phases and bus conflicts remain unverified.

<details>
<summary>Check the Carey geometry, timing and replay</summary>

Use Python 3.10 or newer. The optional second check uses osmium 4.4.0 and the December 26 Nevada extract. Run the final two commands in a prepared city directory outside Git.

```sh
python3 -B tools/check_rim_crossings.py "$city/mountain-traffic.bin"
python3 -B tools/check_rim_crossings.py "$city/mountain-traffic.bin" --pbf "$nevada"
blood test --release --guard -k Carey
./projector --ascii-check
./projector --mountain-sequence 1798421246000 -2184 -5492 96 250 1100 706 360 252
```

The checker reproduces all eight original marks at Carey. The [regression test](../src/rimcrossingtests.blood) compares each route against the same entry and next independent signal with the intermediate wait omitted. It samples every second of the 95 s cycle and checks that other signal keys still work.

A release probe compared the scheduler with `d6b7539` across eight one-hour windows, sampling every second. It preserved the 12,163 reservations and their ticket ID sums. Samples with a fully stopped car between the hold line and the last shared road node fell from 24,938 of 28,800 to zero. Samples with car centers on different roads within 3 m fell from 6,325 to 290. This proximity check uses lane positions near the junction and does not test vehicle outlines.

In the 6,624-sample weekly sweep starting at midnight PST on December 27, 91.301 s apart, the 3 m count fell from 976 to 32 here. Across four other junctions sharing these routes it rose from 307 to 325. Stopped-car observations at the next four distinct controls fell from 85,210 to 30,317 in total, including an increase from 9,228 to 10,482 on westbound Carey at Civic Center Drive.

Seven alternating CPU runs of 6,000 four-route samples took a median 109.43 microseconds per sample before and 100.79 after, excluding drawing. The macOS release passed all 430 ASCII frames. The 96-frame clip used 248,832 printable cells and matched a cold render of frame 80, a rewind and the overlapping pixels after a pan.

</details>

## Deer Springs Way at Decatur Boulevard

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798420729000,-11388,-6026"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-deer-springs.webp?v=29a1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-deer-springs.gif?v=29a1" alt="Two eastbound cars cross Decatur before the line of red tail lamps at lower right starts to move." width="640"></picture></a>

[Two cars crossing](https://xberenguer.github.io/mini-world-blood/#view=1798420739000,-11388,-6026) · [Decatur moves](https://xberenguer.github.io/mini-world-blood/#view=1798420749000,-11388,-6026) · [Full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-deer-springs-view.webp?v=29a1)

Watch the two cars heading east at 5:18:59 PM PST on Sunday, December 27, 2026. Ten seconds later both are clear and three cars are crossing northbound on Decatur. The [city's May 2024 signal inventory](https://services1.arcgis.com/F1v0ufATbBQScMtY/ArcGIS/rest/services/Traffic_Signals/FeatureServer/292/query?f=json&objectIds=527&outFields=EW%2CNS%2CINTNUM%2CENTITY&returnGeometry=false) lists this as North Las Vegas intersection 4068. The [far crosswalk](https://www.openstreetmap.org/way/1457430693) is 53.15 m from the approach signal. Its extra wait used to hold eastbound cars just 2.63 m beyond the northbound road centerline.

## Water Street at Boulder Highway

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798419956000,13646,-3002"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-water-street.webp?v=29a1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-water-street.gif?v=29a1" alt="Northbound traffic passes up Water Street. A line of headlights then travels across the screen on Boulder Highway." width="640"></picture></a>

[Water Street moves](https://xberenguer.github.io/mini-world-blood/#view=1798419956000,13646,-3002) · [Boulder Highway moves](https://xberenguer.github.io/mini-world-blood/#view=1798419977000,13646,-3002) · [Full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-water-street-view.webp?v=29a1)

At 5:05:56 PM PST that Sunday, three cars are crossing northbound on Water Street. By 5:06:17 they have cleared the [zebra crossing](https://www.openstreetmap.org/way/1471872772) and four cars are crossing on Boulder Highway. The [RTC's May 2021 report, case 26555](https://assets.rtcsnv.com/wp-content/uploads/sites/3/2021/05/11114324/2021-05-18-OPS-Agenda.pdf#page=57) records a driver's observation of this light. [Henderson's corridor project](https://reimagineboulderhighway.com/) includes timing changes and temporary bus stops. The scene keeps the December road geometry and omits construction detours.

Both clips use independent simulated approach clocks. Each changed route keeps one through stream, its entry red and its original weekly demand. The [same crossing check used at Carey](#carey-avenue-at-north-las-vegas-boulevard) applies only to the final mark on these two routes. Neither has a later signal. The other six approaches are unchanged. Bus conflicts, pedestrian phases and turn counts remain unverified.

<details>
<summary>Check the two exit crosswalks</summary>

The [geometry checker](../tools/check_rim_crossings.py) verifies both directions of the crossing road. Add the optional Nevada extract as above to trace the pedestrian paths to the opposite approach. Run the executable in a prepared city directory.

```sh
python3 -B tools/check_rim_crossings.py "$city/mountain-traffic.bin"
blood test --release --guard -k 'Deer Springs' -k Carey
./projector --ascii-check
./projector --mountain-sequence 1798420729000 -11388 -6026 96 250 1100 706 360 252
./projector --mountain-sequence 1798419956000 13646 -3002 96 250 1100 706 360 252
```

The weekly sweep sampled each junction 6,624 times. In `ac4ea21`, cars stopped inside the intersection in 1,104 samples at Deer Springs and 1,793 at Water. Both counts fell to zero. Samples with car centers on different roads less than 3 m apart fell from 225 to 22 and 158 to 8, respectively. The eight one-hour checks preserved 13,782 and 17,041 admissions and their ticket ID sums.

Five alternating CPU runs of 4,800 four-route samples took a median 235.83 microseconds before and 236.24 after, excluding drawing. The macOS release passed 430 ASCII frames. Each clip used 248,832 printable cells.

</details>

## East Desert Inn Road at Hollywood Boulevard

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798591349082,6516,-5224"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-desert-inn.webp?v=29d1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-desert-inn.gif?v=29d1" alt="Two lines of brake lights on Desert Inn. The cars wait for Hollywood Boulevard traffic, then head north and south." width="640"></picture></a>

[Watch the two lines form](https://xberenguer.github.io/mini-world-blood/#view=1798591339082,6516,-5224) · [See two cars turn](https://xberenguer.github.io/mini-world-blood/#view=1798591349082,6516,-5224) · [Daylight](https://xberenguer.github.io/mini-world-blood/#view=1798568533796,6516,-5224) · [2 AM](https://xberenguer.github.io/mini-world-blood/#view=1798538400000,6516,-5224) · [Full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-desert-inn-view.webp?v=29d1)

Follow the cars climbing toward the upper right at 4:42 PM PST on Tuesday, December 29, 2026. At Hollywood Boulevard, left turns head toward the upper left. Right turns head down and right. Watch the right lane empty while the left lane waits for a gap in both directions.

The [project contractor](https://williamcharlesconstruction.com/project?slug=Desert-Inn-Road) describes the four-lane approach. On the December 26 survey, the [first](https://www.openstreetmap.org/way/1417647967) and [last](https://www.openstreetmap.org/way/1182180285) eastbound sections beyond Greenwood Springs Drive both have a left lane and a right lane at 35 mph. With no through lane the regional route used to end 342.53 m short. The same drivers now stop before the [sign](https://www.openstreetmap.org/node/11666693176) and pass an [uncontrolled crossing](https://www.openstreetmap.org/node/10978328531) 8.70 m farther on. Cars turn onto Hollywood and fade over the last 1.52 seconds of each trip. No extra drivers enter the regional schedule.

The [turn model](../src/desertinn.blood) splits arrivals almost evenly. It estimates the paths, stop duration and acceptable gaps. It has no local pedestrian or bus observations. The existing hourly schedules can differ substantially from nearby traffic counts. From 5 to 6 PM on Wednesday, October 1, 2025, NDOT recorded [593 eastbound vehicles near Nellis](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030935.pdf#page=1), 3.08 km west, and [718 vehicles in both directions on Hollywood](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0031293.pdf#page=1), about 454 m north. The model books 340 and 1,186 respectively in that Wednesday hour across the longer routes. Neither counter measures these turns.

<details>
<summary>Trace the stop and replay the turns</summary>

Run the checker on the regional traffic file. With Python 3.10 or newer and pyosmium, the optional Nevada extract also verifies the two turn-only ways, the stop and the crossing. Run the projector from the prepared city directory.

```sh
python3 -B tools/check_desert_inn.py "$city/mountain-traffic.bin" --pbf "$survey"
blood test --release --guard -k 'Desert Inn'
./projector --mountain-sequence 1798591339082 6516 -5224 96 250 1155 720 260 203
```

Keep the eastbound vehicle when the imported road ends at Greenwood
Springs. Both camera scales now use the same ticket and queue for the
last 343 metres. The [release check](../src/rimlinkproof.blood)
samples the millisecond before and after the handoff in each lane,
then follows the brakes at Hollywood. No new trips are generated there.

At pan `6516 -5224`, compare fields 128, 160, 256 and 384. The
left-lane handoff is at `1798538671940` UTC milliseconds and the
right at `1798538990069`. Advance 4 and 12 seconds, then stop at
`1798538695135` or `1798539013274` respectively. Look for a single
pair of lights travelling up and right. Wind back to the handoff
at the same field. The paused image should match.

A four-second replay from December 28 through January 3, plus clearance time, found one turn for each of 38,850 eastbound bookings. Of these, 19,427 turned left and 19,423 turned right. The longest queues were seven and five cars. Extending the booking history by four minutes gave the same departures. For 118,510 through drivers including the adjacent hours, the model predicted passage at Hollywood within 0.4 seconds of the existing queue calculation. Checks every 100 ms in 69 three-minute windows found no backward travel and at least 6.4 m of spacing along each lane. These figures describe the simulation.

The isolated extension took a median 54 microseconds at dusk and 6 microseconds at 2 AM on the test Mac, including vehicle drawing. The 96-frame clip passed 144,768 printable-cell checks. Its poster matched a cold frame. The native and gallery captures matched outside the two credit rows. The Carey and Sloan control views stayed identical.

</details>

## Crossing the sides of the Strip

West Desert Inn and Spring Mountain/Sands continue past the west
edge of the original plate. Flamingo and Paradise cross its east
edge. These sections already have trips in both directions. At a
wider field, the [same reservations](../src/wingtraffic.blood) now
supply their positions after the background has been drawn. A held
image must contain no moving cars. Reusing positions requires the same
time, traffic clock and side coverage. Every pan and zoom projects the
positions again. This change adds no cars or streets to the counts.

Use `blood test --release --guard -k 'Live Strip wings'` to replay
driver 190464 on west Desert Inn at pan `-1280 -4`. The eastbound trip
crosses at `1798506021517` UTC milliseconds and the westbound trip at
`1798507903589`. Step three seconds either way. At pan `1280 -432`,
check both directions of Paradise at `1798506074082` and `1798506079958`.
Check fields 128, 129, 170, 224, 255, 256, 257 and 320. The center
owns its original pixels, even if a pair of lamps straddles the join.
Repeat with just one side visible and return to the same frame.

## What the lights measure

The [regional night pass](../src/valleyroadnight.blood) reconstructs
diffuse pavement, shoulders and affected open ground from daytime
materials before drawing mapped fixtures and vehicles. It removes bright
edges and repeated lamp marks in the old night palette. Compare I-15,
South Las Vegas Boulevard and Knight Ranch Road with Exit 27. There
are no verified fixtures reaching the Knight Ranch view in this edition.
Actual lighting is unknown there.

The [seasonal grid](TERRAIN-BUILD.md) uses [VIIRS night measurements](https://eogdata.mines.edu/products/vnl/) to estimate the brightness of a neighborhood. Those measurements cover hundreds of meters. They set ambient light and help scale the windows on the [additional buildings](OUTERHOMES.md). Terrain can stay dark next to a busy freeway.

The [city inventory](https://mapdata.lasvegasnevada.gov/clvgis/rest/services/Transportation/Streetlights/MapServer/0) gives much finer positions. Of 54,460 records reviewed, 7,468 matched the selected roads outside the earlier city. This includes 7,434 entries labeled CLV and 34 labeled CNTY. The renderer uses measured positions and models the glow. It does not infer a working bulb, its exact color, brightness or operating schedule from the record. Other municipalities are only partly covered. Missing records leave local lighting uncertain.

### Freeway lighting and pavement

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437600000,-6400,-9930"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-north-mast.webp?v=28e1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-north-mast.gif?v=28e1" alt="Moving traffic passes under the lights on the freeway and its ramps at night." width="785"></picture></a>

[Full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-north-mast-view.webp?v=28e1) · [Look down the northern freeway at 10 PM](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,-6400,-9930) · [Follow I-15](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,-3180,-10570) · [Compare the rural stretch near Sloan](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,11837,14084) · [Inspect a raised crossing by day](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,12420,-1064)

The [road detail layer](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-outer-details-20261228) puts another 300 mapped lights outside the original city. The two packed inventories contain 7,768 positions. A separate [supplement](../src/exitlights.blood) places 16 additional mapped I-15 median fixtures at Exit 27 for this exact edition, bringing the registered total to 7,784. The [release check](ROADCHECKS.md#fixed-lighting) guards against duplicate light contributions. Of 6,490 tagged candidates, 213 passed with an explicit high mast tag and 87 use the smaller pool. These include three lighting towers with unknown mounting height. The [selection tests](../tools/outer_lights.py) check distance to surveyed roads, nearby structures, conflicting tags and existing illumination. A lamp record can be missing even where the road has lights.

The median distance from a selected high mast to the nearest additional light is about 80 m. A small bright core sits at the recorded point. We model dimmer illumination on nearby ground-level pavement out to 60 m, tapering to zero. We use the road coverage before fitting the roofs to the scene. The intensity, color and falloff are estimates. Separate satellite measurements supply the broader neighborhood glow.

The same file connects 67 pairs of pavement strokes across 64 map sections. The [geometry check](../tools/check_outer_joins.py) only combines segments that share a mapped node on the same road. It leaves junctions, turn lanes and changes in road markings alone. The filter removes excess ink at the ends of overlapping strokes without moving a road or adding any new connections. Raised crossings get their own edge treatment in daylight.

To reproduce the file, start with the matching December 26 Nevada extract, the eight decoded regional files with the expanded outlines and the December 28 municipal snapshot verified by [the source checks](../tools/lamp_source.py). Keep the map and all generated files outside Git. The generator needs Python with PyOsmium. Use a new output path. Add `--check` to the second command to compare an existing file.

```sh
python3 -B tools/outer_survey.py "$nevada" "$survey"
python3 -B tools/outer_details.py "$nevada" "$region" "$survey" "$city" "$output"
python3 -B tools/check_outer_joins.py "$region" "$survey"
python3 -B tools/test_outer_details.py
python3 -B tools/terrain/test_details.py
```

The VXD1 file is a derived database © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The compressed archive takes 1,887 bytes. The decoded file takes 23,180 bytes. Both sizes and digests are [checked before staging](../tools/terrain/stage.py).

## Try it locally

After preparing the [base region](VALLEYWORK.md#download-prepared-data), use a new directory when staging a replacement. From the repository root run the command below to fetch the nine files for this traffic comparison. Use an empty destination and keep the old one until you have checked the new view.

```sh
mkdir region-new
python3 -B tools/terrain/stage.py native region-new --supplements --homes --details
```

The browser streams the three optional layers after the terrain and buildings. The extra files total 4,835,757 compressed bytes. Omit `--details` for the eight-file edition. A missing or damaged supplement leaves the base map available.

## Sources and inspection

Roads © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via [Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html). Derived databases are shared under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Positions from City of Las Vegas TEFO, [public streetlights layer](https://www.arcgis.com/home/item.html?id=e156fc0dcabc4bc990b9b85c74778b17). The December 28 retrieval date describes the snapshot. Fixture inspection dates are unknown. The city gives no guarantee of current status.

Demand uses [NDOT traffic information](https://www.dot.nv.gov/doing-business/about-ndot/ndot-divisions/operations/traffic-information), [station 0030011](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030011.pdf) for April 15–16, 2025, and the [2025 FHWA TMAS volume table](https://www.arcgis.com/home/item.html?id=5a9462b519854ec6a2334b3c0bdfc3c1). The directory year in that station link differs from the dates printed in the report.

[Route generator](../tools/outer_pack.py) · [Binary checks](../tools/check_outer_pack.py) · [Light positions](../tools/lamp_source.py) · [Lamp encoding](../tools/rim_lights.py) · [Source and transport hashes](../tools/terrain/export.py)

To find places that need another look, run the offline audit with NumPy. The CSV includes all 10,752 sections, their camera coordinates and counts of data records. A traffic window is a route intersecting a section. The light score can be affected by the next block or a commercial yard. Inspect the actual view and the source geometry before changing a surface.

```sh
python3 -B tools/terrain/audit_light.py region-new \
  --traffic region-new/mountain-traffic.bin \
  --lamps region-new/mountain-lamps.bin \
  --details region-new/mountain-details.bin --csv inspection.csv
```

The optional `--details` columns count added lights, high masts and road joins separately. Each high mast also counts as a light. A zero in the new columns only describes this edition. It says nothing about illumination in the field. Leave out this flag when auditing the earlier data.

### Finding places to check at night

With the pinned `night.npy` produced by the [terrain build](TERRAIN-BUILD.md), add `--relative /path/to/night.npy` to the audit. The extra columns compare each section with at least eight others in the same development and land-cover bands. The comparison keeps the section itself out of its reference median. A positive score means greater measured brightness than the group, and a negative score means less. The score is the difference between the base-two logarithms of one plus each radiance value. It helps prioritize a visual check. It cannot establish a missing pole or an individual window.

The December expansion has roads in 1,888 sections fully outside the original city. Of these, 1,886 intersect a regional traffic window. [Sandy Valley Back Road](https://www.openstreetmap.org/way/14302693) accounts for the two remaining sections. The through route has a compacted surface and is outside the paved network. Section coverage does not guarantee traffic on every road.

The audit counts the part of each footprint on each side of a section edge. A negative pole count means the survey has no coverage there. Zero means the section falls inside the survey extent and contains no registered pole. Coverage can be incomplete even within the boundary. Traffic windows use the same sign convention. A negative development score means no coverage. Nearly empty terrain sections can lack a development reading.
