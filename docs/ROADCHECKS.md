# Road verification record

## South Strip and airport, January 1, 2027

The weekly valley run covered 171,095 lane paths, 214,044 modeled passages
and 5,993,232 schedule samples. It found zero missing samples, 42,948 direct
joins, one off-map excursion and zero broken joins. Follow the [Bass Pro
walk](BASSWALK.md), [parking edges](DISTRICTPARKING.md) and [terminal
approach](TERMINAL.md) at normal zoom. The pedestrian, shuttle and offline
airport movements are simulations. Lot markings add no vehicle trips.
Verify individual entrance restrictions, stall occupancy, turn pockets,
signal timing and directional counts separately before treating those
approaches as measured traffic.

## Daily trips on the final grid

[Replay the 1× scenes](DAYLIFE.md) and compare with a build without
these routines at the same location, UTC time and camera history.
On January 1, 2027 the integrated survey check compared 597 pairs,
including 144 full frames. It found no changed cells outside the selected
activity areas and no new tone warnings among 10,764 changed or adjacent
patch checks. At the Home camera, six 03:00 and six 21:00 control pairs
matched in full. These are fixed tests, not a promise of silence at those
times on every other day.

At the four Route 202 stops, 29 of 32 samples at 1× crossed a mean channel
change of 12. At twice that field width, 19 of 32 did. The Rio entrance
changed in all eight samples there but none crossed that threshold. Track
that weakness separately from bookings. A changed cell does not by itself
demonstrate travel. [The comparison tool](../tools/life/replay.py) checks
sequences for directed movement and can require quiet comparison sites.

## Choose the installed LA edition

When all four local LST1 files are absent, the release check identifies
and verifies the [public LA edition](la/PUBLIC-ROADS.md). Its 21 required
surveys and historical freeway, downtown and waterfront replays are all
checked. It makes no claim about the private local paths. Any LST1 file
requires the complete four-file set and the original neighborhood tests.
A broken file, partial copy or failed test is a release failure. Both
editions run the same Nevada and corridor checks.

## Inventory and movement

Start with the [county register](VEHICLES.md). Count by key at one time.
The [I-15 release and following checks](I15FLOW.md#arrival-patterns)
count passages separately. A person going out and returning produces
two crossings. A single car can also cross several counters.
Neither road coverage nor a scheduled departure guarantees a readable
pair of lights at a particular zoom.

## Las Vegas I-15 at the survey boundaries

Compare the [four mainline cuts](I15FLOW.md#what-a-traffic-counter-sees)
with the [county registration replay](VEHICLES.md). Use the Dec 26, 2026
mapped roads, registered VFI1 and VFO1 directions and common Pacific
clock. All assignments between two time series are modeled. NDOT
observations are aggregate counts. They never identify a vehicle.

* At the northern contact y = −1664, match southbound slots 0 and 1 of
  regional route 14512 to city streams 4 and 2, and northbound slot 0
  of 22609 to city stream 7. Those three position errors are under
  2 cm. Leave slot 1 of 22609 independent. Its center misses by 3.65 m.
  For Dec 13–19 Pacific, 74,764 matched crossings represent 39,517
  recurring IDs, 42,120 southbound and 32,644 northbound passages.
  There are 255,503 regional and 655,654 city candidates at this cut.
  Unmatched schedules, including the misaligned lane, remain separate.
  Test the center of driver 176255 at 1797148832823 and pan −2629,−4160,
  then repeat one pixel away and across the 128 to 129 zoom transition.
* At Sloan use the rounded city boundary y = 3199.5, slot 1 on regional
  routes 30939 and 28775 and only the compatible middle streams. OSM ways
  610426295 and 619101590 are the local axes. The center errors are under
  11 cm. Hold the other four alignments with errors over 2 m. The same
  week gives 18,341 southbound and 17,874 northbound crossings in 70,032
  and 72,302 regional candidates respectively. Replay 1797148809070
  at pan 6967,5567 and 1797149776776 at 6983,5567. Compare held,
  moving, half-pixel and wide views.
* Require a single active owner and body through each admitted match.
  Preserve the agency totals at their own reference points, the actual
  predecessor and the original masks. These contacts are open mainline.
  Introduce no turn, signal, change to right of way or fixed lamp at a
  boundary. Check both with no matching car. Road lighting is unchanged.
  Do not extend the claim to Jean, the state line or a complete commute.

## Las Vegas neighborhood round trips

The optional desktop VNH1 layer owns the local portion of a round trip. It
uses the December 26, 2026 OpenStreetMap snapshot, Census housing weights,
the November address review and the [local routing audit](../tools/neighborhood/README.md).
Trips, yields, dwell times and speeds are modeled. No counter was used
to assign a car count to a particular driveway.

* Of 60,376 candidate local blocks, 50,216 originate a returnable path and
  1,018 more carry a path in at least one direction. Of 54,533 blocks with
  positive housing weights, 50,702 appear in a path. These counts describe
  graph coverage. A car may start or stop partway along a block.
* The 9,142 blocks without a path include 4,539 with no frontage estimate,
  3,413 lacking paired access, 1,061 held for signal review, 90 on the
  dedicated central map, 24 short links, 14 pending circulation review and
  one at an unresolved public handoff.
  Keep the signal holds in the separate city layer independent.
* Run `--road-check` with the pinned pack. At 17:59:47.928 Pacific on
  December 29 the sample inside the wide camera at (350, 2449), field 777,
  has 179 cars leaving and 245 returning. At 02:15 on December 29 it
  has 4 leaving and 44 returning. Rewind and require the same totals.
  These are vehicles within the sample before building masks and character
  conversion. For a visible comparison, use the same program, place, time
  and zoom with and without the optional pack.
* The admission rules in [home_graph](../tools/neighborhood/home_graph.py)
  keep signed prohibitions, access conflicts, unresolved crossings and
  existing route ownership separate. The first source block, on way
  14278330, stays outside the released pairs. The second, on 14278332,
  carries a two-way trip. An unresolved turn on red stays closed.
* Confirm that headlights follow the car, respect covered ground and leave
  no stationary light after departure. The schedule creates no streetlamps.
  Verify `--neighborhood-check` for the full week, quiet routes over a
  calendar year, the independent booking scan and continuity at clock jumps.

The current edition adds 274 checkpoint trips. Recheck the original
49,942 route pairs and their identities at four fixed times. Only two
outbound and two returning cars are new in the first camera above. The
weekly sample includes 50,100 active origins. Another 116 make a booking
elsewhere in the 2026 calendar. A booked trip can be mostly outside the
view. The [home roster](../tools/neighborhood/PLACES.md) counts 866,563
vehicle IDs in the sample, including vehicles at home. Use the housing
weights when estimating totals. These IDs do not represent the full fleet.

At 17:59:47.928 Pacific on December 29, the full sample has 722,409
IDs at home, 494 leaving, 719 returning and 142,941 outside local paths.
The last category still lacks a linked destination or connecting vehicle
on the main roads. At the US 95 camera (−5433, −1469), field 128,
the local layer alone puts 8 vehicles inside the camera at 21:33:17.540
and 32 at 17:33:17.540. Rewind to 21:33 to check the same 8 IDs.
These are counts before clipping and character conversion.

## Local VFO1 directions inside the Vegas survey

The December 26, 2026 OSM edition now exposes 96 existing VFO1 directions
on 59 additional blocks (25 south, 24 west, eight east and two north).
That is 4.388 km of road, 57 residential blocks and two unclassified.
The 973 previous spans remain intact. The 1,069 spans cover 1,062 distinct
directions. VNH1 reaches 51,234 blocks. The original regional spans
add 101 distinct blocks and this change adds 59 more. Together they
reach 51,394 of 60,376, leaving 8,982 outside this combined check.

The [offline proof](../tools/neighborhood/rim_local.py) matches complete
source chains. It requires open access, exact direction, reciprocal paths
or both contacts on a one-way, no held grade, barrier or stop/signal
and no conflicting owner. The parallel screens use 8 m for traffic
packs and 4 m for VNH1, with overlap thresholds of 1 cm and 70 cm.
A connected feeder grants no new movement. Unmarked crossings remain
unsignalized in this packet. No new lighting, turn or demand is assigned.
The existing profiles estimate 18,410 weekday and 7,070 weekend passages
per week across these directions. Actual vehicle counts remain unknown.

Use the reviewed census, owner ledger, VNH1 review directory containing
both TSVs, prepared data directory and a fresh private output path.

```sh
python -m tools.neighborhood.rim_local --database "$OUTPUT" --owners "$OWNERS" \
    --build "$REVIEW" --scene "$DATA" --output "$REPLAY"
DISTRICT_RUN="$REPLAY" python -m unittest tools.neighborhood.test_rim_local \
    tools.neighborhood.test_district_links
cmp "$REPLAY/district.bin" "$DATA/district-traffic.bin"
```

Require byte-identical VUD1 (1,059 directions, CRC32C 3a9b64d2).
Run the Blood tests and `--road-check` to seek the first Sunday noon
ticket on each added direction.
Inspect final ASCII at street and district zoom, including moving and
still views. Check Creekside 1792 near (4849, 986) at 1798402071953 ms
and 1798488230850 ms, and Harris Spring 25893 at (4892, -1282) near
1798402579340 ms. Rewind across the cut and check night lamps for double
exposure. Keep held direction 27375 absent and verify no fixed glow.

## Additional Vegas through streets and freeways

The optional VUD1 file supplies 1,059 more directions on named through
streets. It shares the city drawing, stops, lights and weekly schedule
format. Compare the signed approaches against VNH1, VUC1 and regional
owners. Exclude the duplicate Fort Apache northbound section between
Alexander and Craig. Replay both the city and district data at once.
The estimates describe one movement per direction, with no new fixed
lighting and no claim of verified lane counts or turn permissions.
See [the district procedure](../tools/neighborhood/README.md#district-directions).

Check the [interior freeway file](../tools/neighborhood/FREEWAY_INTERIOR.md)
with the regional file. Keep the two western construction gaps closed to
the added schedules until both detours have evidence. The interior US 95
pair uses one through clock each way across the center. The four outer
schedule changes still need matching traffic, including on and off ramps.
The release check covers 14 contacts and the two holds. This is a partial
join. Confirm the camera centered on the eastern neighborhood at night,
then rewind at peak times. Inspect lamps on both decks.

## LA lower roads

Run the [deck check](../tools/terrain/LA_GRADES.md) beside the matching
road overlay. Check both I-710 directions at the I-405 deck, zoom out
and return to the same instant. Inspect the headlight, body and tail
separately. The higher stream stays visible. Record a missing overlay
as untested and keep ordinary same-level junctions in the turn review.

To include the optional bridge check in the staged LA browser test,
pass the local overlay as the second argument after the page path.
The check adds a valid overlay, attempts an invalid replacement,
rewinds and removes it. Recheck the original image after removal.

## LA harbor approaches

Run the [I-710 check](../src/laportcheck.blood) at 1798609063340 UTC ms.
It follows the visible clock on each of paths 18 and 19 and checks the
same passes at four camera heights from 3,008 through 6,016 m. Measure
spacing along the road and speed over one second. Above that range lamps
can share a cell and the sample thins by stable ID. Check the final glyphs
while moving and held. Unverified additional lanes stay off. Neither a
stored car ID nor the reference-line schedule proves a lamp was readable.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798594166884,13568,5824"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-anthem-signal.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-anthem-signal.gif?v=28r2" alt="Red tail lamps line up on Bicentennial Parkway and clear in stages." width="500"></picture></a>

The Anthem signal shows the difference between a queue and a daily count.

Review date 29 December 2026. The target is one real road system at every scale. This record covers the desktop renderer, from the original Las Vegas streets through the Mojave to Greater Los Angeles. Apply it to every extension. The guided drive, web previews and packaged desktop have separate rendering paths. Repeat the checks on each before claiming parity.

A count describes a place, direction and time interval. A scheduled movement is the model assigning a vehicle to a path. One vehicle may occupy multiple links. A crossing is a passage at a reference line. A drawing is a visible sample after occlusion and zoom filters. Report each separately. No live traffic feed drives these replays.

## South Bay beach crossings

[Hermosa and Manhattan Beach](la/SOUTHBAY.md) use the
[2026 Census and July 2024 Caltrans lines](../tools/terrain/LA_REGIONAL_ROADS.md),
May 6, 2024 NAIP, local street information and OpenStreetMap at
01:50:36 UTC on December 30, 2026. Among the 58 Hermosa and 41
Manhattan Beach regional links in the two windows, none has a freeway
traffic trace. Two junctions have local demonstrations on the public
survey for dates from 2024. A loaded local trip graph owns the junctions
instead. This avoids drawing two independent signals and queues.

* **Hermosa Avenue at 11th** has one modeled stream each way.
  The city study used August 2015 counts adjusted to 2016. Only the
  peak direction informed the model. Each 84-second round admits up to
  16 through trips per direction and at most one exit from Lot A. Track
  the southbound turn after the stop. A crossing group goes first.
* **Manhattan Avenue at the Boulevard** holds all four approaches
  for the two diagonal crossings. A 100-second round allows at most
  ten trips each way on the Boulevard and eight each way on the avenue.
  No movement turns on red. These bounds describe the simulation.
  Current phase plans, turning counts, signed speeds and occupancy
  remain unknown. Treat signal head positions as estimates.
* **The Strand and its approaches** exclude parallel cars on 48
  specific records, including five in Manhattan Beach. Check the
  perpendicular crossing, all four Hermosa access lanes and the
  Manhattan pier parking entrance. The filter affects visible bodies
  and vehicle lights only. Compare the 18,784 public route samples and
  the generated local trip fixture in both directions. A drive with
  the optional local pack still needs verification.
* **Fixed lighting** remains separate. LRS1 has no pole inventory.
  No road lamp was added along either avenue. Inspect the stopped
  cars, signals and the dark hold with vehicles absent. The
  [pier lights](la/HERMOSA.md) belong to the pier. They do not
  establish road lighting or a measured light level.

## Long Beach Passport at the Queen Mary

[Stop 2514](la/PASSPORT.md) sits on a one-way approach. The only
regional road link here is 123277, with zero of 4,954 LRT1 assignments.
The scheduled scene yields to a loaded street graph. The August 23,
2026 through February 6, 2027 timetable gives 2,190 modeled outbound
starts after two published diversions. Of those, 672 Friday trips serve
the stop and 1,518 other trips pass it. Christmas and New Year's Day
have no scheduled service. Check the guide for the dates, crossings
and brake lights. The seven-second dwell and passenger movements are
illustrative. This count excludes other routes and unscheduled service.

## Release procedure

1. Identify the source revision, survey edition, time zone, clock, camera, lane direction, visible area and coverage denominator. For each new region add its owner, evidence, exclusions and unresolved defects below. Keep the earlier cases.
2. Run `blood test --release --guard`, including the control, lane, closure, speed, rendering and rewind cases. Investigate unexpected exclusions. Run the exact candidate with `./projector --road-check` inside the prepared map directory. Require exit zero and the final line `Road release checks passed`. A missing or incompatible required survey fails this step. Run `./projector --ascii-check` separately. Retain the manifest, test totals, output and screen checks with the revision.
3. Compare a weekday peak, overnight, a weekend, a clock change and a date seek. Use the same place at street and district scales, dragging, holding and returning to rest. Inspect both directions, changes of width, approaches and transitions between maps. Recheck at least one denied movement or unlit control per affected system. Compare cold and retained views. Preserve the previous working release.
4. Investigate differences before changing an expected number. A corrected source needs a dated explanation and independent control. Never fill a deficit by doubling an existing stream, restarting a vehicle at a tile edge, lighting an unverified curb or sending unverified through traffic across an intersection. Add any uncovered streets to the [area checklist](ROADNETWORK.md).
5. Pan across the Las Vegas survey boundary at equivalent altitudes of 54, 72 and 83 km in both directions. Keep the traffic, signs and moving shadows in phase. Test the transition back into the local renderer and check the first stationary frame. Compare the [valley overlay tests](../src/planetoverlaytests.blood) against the original interpolation and record frame gaps as well as average presentation rates on the target desktop. The atlas composes the lit ground before converting the final frame to ASCII. Include a drag through 115.04292° W in both directions. Keep the road grid registered to the same survey mesh across that longitude. In the boundary views the 200 m Mojave surface uses the same sampling as the rest of the corridor. Compare geometry and the brightness of thin features separately from background color differences.
6. At [Jean on I-15](world/JEAN.md), verify all six running lanes through the last Vegas row and first corridor rows. Require continuous painted positions on both scales in the release command. Compare early daylight, overnight and summer, including the two runways and the Kingston fork. Repeat this boundary check at every new survey join.

The offline check uses the shipped files. Its week and year loops never run in the frame path. The totals below are regression controls for these editions. They do not certify every metre, signal program or turn.

## Coverage by system

| Area and owner | What the desktop uses | Next check or limit |
|---|---|---|
| Central Strip and side plates | The linked driver roster, additional through traffic on the Strip and [three connecting roads](ARTERIALS.md) and separate coaches use common stops. Check the station replay below, the Sands widening, Bellagio merge, Koval approach, north edge and Fashion Show exits. | Verify each merge, auxiliary lane, driveway count, sign and protected turn. Preserve the pedestrian bridges. Keep the station target local. |
| South, downtown, north, west and Summerlin | Separate corridor models serve the airport, Russell, Hacienda, Washington, Rancho, Durango, the beltways and Alexander. The southern Strip and Aria check a projected entry at the modeled New Year reopening. | Check district handoffs, north and south signal aspects, actual stop lines and individual walk phases. Clock estimates and synthetic queues are still in use. |
| [City I-15](I15FLOW.md) | Two original streams and a middle stream in each direction. Other lane tags can affect spacing. | Verify ramps, managed access, extra ranks and every merge separately. No extra demand follows from a wider segment. |
| [Original-city gaps](CITYTRAFFIC.md) | VUC1 has 110 through directions and 951 control records. The replay assigns 3,125,658 weekly entries. | One occupied position per direction in these paths. Turns and additional lanes remain open work. Keep the six school segments below in review. |
| [Outer valley](REGIONALTRAFFIC.md) | VFO1 has 41,663 directions, 42,169 streams, 3,746 controls and 90,763,606 weekly entries after replacing both Anthem directions (90,795,106 before). Two directions have per-lane observations, 170 have paired evidence and 41,491 use estimates. | Ten access holds. Recheck the 124 reduced branches and the 236 multi-stream directions that share positions somewhere. Investigate unsupported missing trips by populated block, including before and after grade separation. |
| [Jean](world/JEAN.md) | Two aligned 14.60 m sections. Three modeled lanes each way. Require 1,932 paint and position checks across the boundary. | The count series transfer 1.8–2.4 km farther south. Individual long-distance trip identities and taxiway lights remain unresolved. |
| [Mojave](world/I15PROFILE.md) | I-15 mainlines and opposing pavement, separated passenger and truck clocks, Jean and Primm quotas and speed transitions. | Check the [Devore split and fallback](world/DEVORE.md), unmodeled secondary streets, changing shoulders and all town handoffs. A guided vehicle is separate from general traffic. |
| [LA streets](la/LOCALTRIPS.md) | LST1 geometry with LAD1 timing. 177,836 full directions and [seven partial schedules](la/LOCALTRIPS.md#partial-street-schedules) have budgets out of 178,399 paths. 15,167 have count support. Broadway, central corridors and US 101 have separate owners. | Check the 556 fully withheld paths and seven excluded ends individually. Regional class filters and grade masks can hide scheduled cars. Preserve the separation of the 2nd Street underpass. |
| [Terminal Island and Pier 400](../tools/terrain/PORTDRAY.md) | December 30, 2026. Shared port model, five directions on 59 of 752 highway ways. Check the scheduled southbound truck and exclude the visitor route from the gate. Two directions have 899,080 starts each in the 2026 simulation. | The model uses six signal approaches at five nodes. Check passive pavement with the vehicle lamps off. Confirm counts, signs, phases, lamp locations and regional access before extending service. |
| LA regional freeways | LRT1 has 30 directional paths and 4,954 links. Retain measured station coverage where it fits the pavement, including Wilcox and Willow below. | Where evidence or geometry fails, only the first stream is drawn. Track these intervals separately. Audit tunnels, short ramps and the remaining gaps on SR 110 and I-710. |

A normal Sunday-through-Saturday Pacific week starting 4 January 2026 checks for missing weekday and weekend demand on eligible Vegas directions. The LA replay sums each lane, then each hour, and requires seven times each positive daily budget. This gives 958,119,015 **directional path entries**, including estimates, before exceptional closures. A nonzero budget cannot prove arrival or visibility. Use the published route and street replays as well.

## Short streets at district zoom

Repeat the view at pan `350 2449`, UTC milliseconds `1798595987928`,
field `777`. The December 26 VFO1 includes local directions outside
the original city. A former distance test dropped 35,104 of 38,214
eligible rank-one directions across the valley at this scale before
looking for a car. A loop could fail because its ends were close.

[Check the complete time window](../src/roadlocalcheck.blood) for each
visible local direction against a replay with the gap cache bypassed.
Eight camera and time samples cover 38,795 direction windows including
repeats. At the reference time 78 previously excluded directions
contribute samples to the traffic pass before the separate roof masks
and final character fitting. A passing lamp can be too small to change
a character. No fixed fixture, admission, lane or private access changed.
Keep the five held pairs, the Knight Ranch trip and all counted profiles.

The December 26 Nevada source includes 51,578 residential ways with
positive mapped length and at least one potential car direction.
15,450 of these have private access. A way may be part of a street.
The inventory includes one-way, dead-end and gated streets. Neither
an access tag nor a drawn surface establishes a trip. Audit the inner
city, resident access and public through routes separately. In LA,
retain the local trip index and check its visibility at the same ground
scale. The VFO1 cache applies to the Vegas schedule only.

## Counter and branch checks

**Las Vegas Boulevard.** The [saved NDOT 0030270 profile](../src/counters.blood) covers 6–13 May 2025, about 545 feet north of Flamingo. All 144 directional bins match the [original NDOT report](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030270.pdf) using complete local dates, Monday through Thursday, Friday and weekend means with ties rounded to even. The model uses grouped historical hours. The old 384 starts per direction per hour describe the linked roster alone. Additional vehicles fill the remaining station budget after subtracting cars bound for the line. Coaches keep their separate paths. At the line, verify four distinct southbound positions and three northbound positions including the linked stream. Check lane tapers on both sides. Keep turn pockets out of through counts.

| Pacific replay | Saved south / north | Model south / north |
|---|---:|---:|
| Friday 18 December 2026, 5 PM | 1,496 / 1,840 | 1,499 / 1,838 |
| Monday 28 December 2026, 5 PM | 1,382 / 1,566 | 1,383 / 1,562 |
| Monday 28 December 2026, 4 AM | 215 / 270 | 215 / 278 |

These are modeled crossings near the midpoint of section 25. Linked cars use booked queues before fine speed and following adjustments. Through cars use their motion clock. Count arrivals already underway at the hour boundary. Allow the larger of 12 vehicles or 2% for queue carry. Separately require exact admission accounting. The Monday southbound cohort has 5,181 linked starts, 18 earlier Fashion Show exits and 15,766 additional entries, leaving 20,929 at the station. The Wynn exits are downstream northbound. A closure must not be refilled.

**Spring Mountain and Sands.** [NDOT 0030068](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030068.pdf) covers Spring Mountain west of the boulevard. The previous Monday 5 PM replay left 1,000 eastbound and 1,979 westbound passages unmatched there. The [paired check](../src/crosscheck.blood) still counts 246 east and 296 west on Spring Mountain, then 246 and 295 at Sands. [NDOT 0032225](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2022/0032225.pdf) contains July 2017 measurements. Exclude the eight Wednesday hours from 10 AM through 5 PM with zero eastbound volumes. Different survey years and missing turns prevent assigning that discrepancy to through traffic. Compare the two sites independently until same-hour turns and driveway counts are available. Sending the entire residual through the junction overshot the available Sands daily check. The eastbound widening starts only at its mapped change. The signal split is a timing estimate.

**Sloan and Knight Ranch.** For VFO1 paths 28775 and 30939, verify three lanes each way with weekly slot totals 54,866 / 72,302 / 38,242 north and 59,424 / 70,032 / 36,609 south. At [Knight Ranch](https://www.openstreetmap.org/node/137146536) a [gate](https://www.openstreetmap.org/node/3303032720) and the missing paved continuation make a through stream inappropriate. No local turning count was found. The estimated visit rate and quiet hours are in [regional traffic](REGIONALTRAFFIC.md). Preserve the four upstream delays, opposing clearance and original driver identity. The 8,760-hour replay replaces the former 208,060 default branch movements with 388 visits and 388 returns, leaving 139 days empty and 839,500 parent slots unchanged. Sixty visits needed a different arrival slot. The shortest checked opposing time gap was 2,617 ms. No counter verified those visit rates.

**Shared stops.** Five VFO1 groups have four single-stream approaches at the same mapped point and the same first STOP control. The [reservation table](../src/rimstop.blood) uses stopped arrival order, deterministic ties and a modeled 4.5-second release separation. Match every approach and compare rolling and cold queues across hour and daylight-saving boundaries. At pan `16213 -3199`, time `1798771075717`, paths 355 and 31447 must stay separated at fields 128 and 256. Keep the other 28 candidate groupings separate until earlier controls, multiple lanes and clearance paths are verified.

**Greenwood Springs.** In both [East Desert Inn lanes](REGIONALTRAFFIC.md#east-desert-inn-road-at-hollywood-boulevard),
check the ticket on both sides of the imported route end, at the stop
and on rewind. Compare normal scale to at least two wider views.
A separate turn drawing must preserve the incoming timing and paint.

## Turns, signs and crossings

Each figure counts directional approaches. A gate means a vehicle will encounter a control. The same physical intersection can have many gates. The replay checks the route time, phase axis and approach speed for every active record, including those downstream of a revised speed.

| Active survey | Signals | STOP | Yield |
|---|---:|---:|---:|
| VUC1, original Vegas through streets | 899 | 20 | 32 |
| VFO1, regional Vegas | 2,617 | 937 | 192 |
| LAD1, LA paths with scheduled traffic | 48,807 | 70,243 | 475 |

The LA raw inventory also contains 200 signal, 107 stop and 13 yield approaches on withheld paths. Signal offsets, discharge, dwell and turn gaps are modeled. A point can attest to a physical signal without telling us its indication, plan or timing. On retained pages between fields 129 and 255, sample the same clock as traffic before filtering. Test a warmed sequence at field 161, pan (0, −750), starting at UTC ms 1798444835727 with 17 ms steps. The north boulevard signal must turn green on frame 17 counting from zero, even if the page remains resident. Check a pan, a rewind and a held dial. A sequence of fresh cuts cannot test that cache.

**Red movements.** See [Nevada NRS 484B.307](https://www.leg.state.nv.us/nrs/NRS-484B.html#NRS484BSec307), the [Nevada driver handbook, p. 30](https://dmv.nv.gov/pdfforms/dlbook.pdf#page=30) and [California VC 21453](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=VEH&sectionNum=21453.). Check the receiving street, correct lane, signal face, dated prohibitions, stop position, pedestrian and bicycle conflicts, yielding and exit clearance for the whole maneuver. A steady circular red can allow a right or a one-way to one-way left after a complete stop. An applicable ban or red arrow blocks the movement. Model a protected green arrow separately. Recheck [Nevada](https://www.leg.state.nv.us/nrs/NRS-484B.html#NRS484BSec283) and [California](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=VEH&sectionNum=21456.) pedestrian rules and current orders before enabling a new path.

The [admission check](../src/roadred.blood) holds Washington eastbound to Valley southbound and the Fashion Show southbound drive for green. Neither has a complete dated lane, face, sign and conflict review. The available evidence leaves those specific movements unresolved. A Deuce detour alone cannot grant permission. No left-on-red path is registered. Tests of legal clearance and reservations with synthetic permissions do not open a real turn.

**Maryland Parkway.** The six ways from Saint Louis to Oakey in VUC1 directions 38 and 88 carry a 30 mph base and 15 mph when flashing. See [northbound](https://www.openstreetmap.org/way/1036533733) and [southbound](https://www.openstreetmap.org/way/14323192). The simulation stays near 15 mph throughout because activation is unknown. The release check retains both limits, six clock intervals, four separate signal approaches and eight crossing point registrations. Do not infer beacon operation from a school calendar. Verify beacon equipment, activation, stripe extents and stop lines before painting or retiming the paired carriageways.

**Mountain Pass.** On the southbound I-15 inspection arm keep [35 mph](https://www.openstreetmap.org/way/971201265/history/5) from 73,162.13 to 73,528.81 m. The subsequent [55 mph section](https://www.openstreetmap.org/way/807701921/history/8) runs from 74,523.18 to 75,627.18 m. The [next way](https://www.openstreetmap.org/way/702632875/history/11) resumes 70. Probe the inverse travel clock through both ends and the intervening positions. These are mapped general limits. The selected booth remains masked. Confirm current orders, truck classes and any active field signs separately.

**Monterey Park.** Sources are the city's [speed lines](https://services9.arcgis.com/ivAMP6vRMPA12GAA/arcgis/rest/services/Speed_Limits/FeatureServer/0), [sign inventory](https://services9.arcgis.com/ivAMP6vRMPA12GAA/arcgis/rest/services/City_of_Monterey_Park_Street_Signs/FeatureServer/0), [traffic signals](https://services9.arcgis.com/ivAMP6vRMPA12GAA/arcgis/rest/services/traffic_signals/FeatureServer/0) and the December 28 [Southern California extract](https://download.geofabrik.de/north-america/us/california/socal.html) by [OpenStreetMap contributors, ODbL](https://www.openstreetmap.org/copyright). Re-register all paths, vertices and pavement records on a new edition.

* [Wilcox, Markland, Riggin and Fulton](../src/montereyspeed.blood) use lines 17, 48, 19, 32, 20 and 33, witnessed by signs 6123, 6113, 6201, 6341/6348/6351, 6206/6211 and 6223. Only complete matched intervals missing a speed were changed. The 189 directed segments total 6,763.85 m on eight paths. The running clock uses 87% of the posted speed as a nominal pace. All 44 affected downstream gate times move with it, including 21 changes to the approach speed. Gate identity, volume, lane count and the raw LAD1 file stay unchanged. The input and revised memory checksums are 73456565 and 6f6c5297. Resolve conflicting Pomona and west Riggin records, the gap at Riggin on Wilcox and the mixed Fulton transitions separately.
* The [approach check](../src/roadsurvey.blood) matches 25 directional controls. Wilcox SB at Pomona (SIG250, [sign 6106](https://services9.arcgis.com/ivAMP6vRMPA12GAA/arcgis/rest/services/City_of_Monterey_Park_Street_Signs/FeatureServer/0/query?objectIds=6106&outFields=*&outSR=4326&f=pjson)) has no left and no turn on red. Garfield has no right NB at Pomona (156), no left SB at Pomona (157) and no left NB at Via Campo (159). The four checked paths proceed straight under their signals. Preserve these through movements and control keys. Recheck the restrictions before adding any turns. The underpass does not join the two frontage intersections.
* Of 58 route matches to 33 crossing nodes, 30 sites are distinct on LRS1. [Paint](../src/montereywalk.blood) ten pairs of transverse lines and ten ladders once each, at ground level before bridge decks, shadows and cars. At [Lupine and Arlight](https://www.openstreetmap.org/node/13535753599), check the north ladder against the unmarked south leg. Keep the four unmarked Riggin/Wilcox legs, two unmarked Wilcox legs at Markland and the two surface treatments at Markland free of stripes. Hold the [Garfield refuge](https://www.openstreetmap.org/node/13457152921) until its edges and width are known. Its two approaches remain separate. Marking dimensions and reflectance are illustrative. A marking supplies no pedestrian phase or permission to turn.

## Fixed lighting

Require a registered fixture and supported road assignment. Keep signals, vehicles, building signs, area radiance, water and reflected colors separate. Compare a daytime render with the same registered point at night, then remove vehicle and signal contributions for the static check. At a boundary repeat in the original crop, neighboring crop, transition and prepared overview. A bright survey pixel alone cannot add a lamp. Lack of a record is not proof of darkness on site.

* The Strip and district roads no longer generate regular curb pulses. A tightly matched pavement treatment removes 930 open-road edge hits across three original crops while preserving measured neighborhood color. The overlay is registration-specific. Recheck the source colors, roof occlusion and crop borders before extending or changing it.
* The valley checks 7,468 VLP1 points and 300 VXD1 details. At Exit 27 use 16 distinct [mapped median fixtures](https://www.openstreetmap.org/node/13463512966), with OSM node IDs 13463512943, 13463512950, 13463512962–13463512964 and 13463512966–13463512976. Check for duplicates and excluded ramps. Other nearby points have unresolved road assignments. Verify the day/night overview pair, all 16 lit samples, five dark controls and the Knight Ranch view with zero fixed lamp contributions. The exact optics, intensity and operating schedules are unknown.
* In LA, keep registered city fixtures from [the detailed districts](../tools/terrain/LA_ROADS.md) separate from LRS1. Regional road class, pavement and spacing supply no lamp evidence. Keep unverified roads free of repeated light pools. Recheck the less detailed freeway and Mojave overviews after any lighting change.

## Freeways and dated access

**LA freeways.** Run the [direction and seam checks](../src/roadfreewaycheck.blood) over all 30 LRT1 paths and 4,954 links. The 179 multi-lane spans cover 400.00459 of 1,044.53829 directional km. Twenty-eight paths have some coverage. There are 46 two-lane, 105 three-lane and 28 four-lane spans. Recheck all 296 tile transitions and the 85 seams carrying fully revealed extra streams. The modeled peak has 221,400 booked movements across all paths. Lanes divide the budget. Outside established spans, the renderer shows a single representative axis and may omit other booked streams. This is still a substantial visibility gap.

On I-710 near Willow, check SB links 3332–3336 and NB links 3441–3447 against [way 52739666](https://www.openstreetmap.org/way/52739666), [864125675](https://www.openstreetmap.org/way/864125675), [860618407](https://www.openstreetmap.org/way/860618407) and Caltrans ML stations 774389/774411. Farther south, test SB 3341–3349 against [864135845](https://www.openstreetmap.org/way/864135845), [185741148](https://www.openstreetmap.org/way/185741148) and 777263/777254. Each direction's modeled peak 5,650 splits 1,884 / 1,883 / 1,883 in the full interior. Extra ranks fade before unregistered ramp and bridge crossings. Preserve the gap at Pacific Coast Highway and the NB destination-only lane. Confirm the remaining grade masks and the origin of the driver counts before expansion. See the [freeway source notes](../tools/terrain/LA_REGIONAL_TRAFFIC.md).

**Holiday replays.** Civil time selects an order. Motion time advances the vehicle. Test one millisecond before, at and after a boundary both by continuous replay and seeking with a different motion phase. A reopening can admit new vehicles but cannot put a previously barred car halfway along a street. Keep eligible upstream vehicles, confirmed detours and unaffected crossing roads intact. Verify the south Strip, Aria, downtown and the Deuce separately. For the downtown Fremont routes, test both whole and half-step pans near (−1540, −3212) and UTC ms 1798804800000. Vehicles committed to a diversion before the release must not jump to the straight road when the barriers fade. Repeat while holding the dial and walking backward through the turn. At Russell keep the eligible approach cars visible through the eight-second fade. The Vegas reopening times are assumptions for replay until actual road clearance is confirmed. Do not claim live dispatch, speed observations or a controller feed.

For the 2026–27 [Music Center orders](https://www.musiccenter.org/visit-explore/visit-explore/parking-directions/) and [Grand Park exceptions](https://grandparkla.org/nyela), use Pacific time and exclude the end instant. Spring from Temple to First uses Dec 28 at 6 AM to the expected Jan 1 at 10 PM. The additional order runs Dec 30 at 5 PM through Jan 1 at 6 AM. It covers Broadway and Hill from Temple to 2nd, First from Grand to Main, and Spring and Olive from First to 2nd. Narrow Conrad access does not permit ordinary traffic on those links. Preserve the open arms and distinguish the street order from the party hours. Check 10 Spring edges, 136 additional local edges and 30 Broadway edges. At First/Broadway compare the same movement tick in all states, then rewind. Verify actual release times, detour counts and authorized access before extending the schedule.

## Downtown I-15

Run `projector --road-check` with the local VFI1 survey available and look
for **Downtown I-15 | six continued lanes**. A missing file leaves the
ordinary map usable. A failed attachment cannot supply a passing continuity
review. See [the offline build](../tools/neighborhood/README.md#downtown-i-15).

Previously the outer routes stopped at the old city boundary, while the
interior street survey left motorways to the illustrated Strip. That kept
the freeway dark through Charleston and the Spaghetti Bowl. The six through
lanes now carry the Strip ticket, vehicle paint and clock across row 0.
The first bend keeps the original elapsed times and lines up the pavement,
the car centers and the lamp headings. At a diagonal compare the lanes at
the same road row. At grade separations sample the upper deck footprint
before drawing the lower car or its lights.

For a repeatable check, use `--zoom-views 1798603704330 -1562 -2467 128
1798603709330 -1562 -2467 128`. Compare both directions on both sides
of the crossing after ASCII conversion. Repeat by day and at wider views.
The extension adds neither a fixed pool of light nor a cast shadow.

The original departure rates remain modeled. Two useful independent
checks are NDOT [0030092](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030092.pdf)
between Charleston and downtown (a partial week in 2023) and
[0031210](https://gis.dot.nv.gov/TrafficInformation/ATR/ANN%20HOURLY%20TRINA/2023/0031210.pdf)
north of Sahara (annual 2025). They cover different cuts and years.
A vehicle counted at both should count once in a fleet. Ramp movements,
through bookings beyond the north survey limit and exact lane volumes
remain unresolved. The northern end still fades at row −1664.
