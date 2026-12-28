# Washington Avenue and Rancho Drive

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798605116000,-6190,-2764"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/rancho-green.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rancho-green.gif?v=vegas1" alt="Three rows of brake lights gather at the signal on Rancho Drive and move off in succession." width="760"></picture></a>

[Watch the queue on Rancho](https://xberenguer.github.io/mini-world-blood/#view=1798605116000,-6190,-2764) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/rancho-green-view.webp?v=vegas1) · Dec 29, 2026 · 8:31:56 PM

At Smoke Ranch Road and Carey Avenue, both directions on Rancho get a green light four seconds into the replay. [Watch Washington at Valley View](https://xberenguer.github.io/mini-world-blood/#view=1798605019000,-4578,-2046) on the same evening.

With the [west survey](WEST.md) installed, look along the north edge of Springs Preserve or the east side of North Las Vegas Airport. Both streets use the shared Blood arterial queues, fleet, signals, headlights and brake lights. The traffic is simulated from public counts. There are no vehicle tracks or live signal feeds.

## How busy are the roads?

[NDOT Traffic Information](https://www.dot.nv.gov/doing-business/about-ndot/ndot-divisions/operations/traffic-information) publishes hourly counts and [TRINA station data](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0). Match `Name` to the station number and use the two-way `AADT_2025` field for annual average daily traffic.

| Station and hourly report | Count dates | Vehicles observed over seven days | 2025 daily average |
| --- | --- | ---: | ---: |
| [0037191](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0037191.pdf), Washington 0.2 mi east of Decatur | July 10–17, 2023 | 46,095 west + 40,989 east | 12,000 |
| [0030617](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030617.pdf), Rancho 350 ft north of Carey | Aug 19–26, 2025 | 121,766 south + 121,242 north | 35,000 |

Use the dates printed on each report. Both files are in the same 2023 directory. Join the partial first and last days, keeping all 168 hours from Sunday midnight in each direction. Both directions sum to the published road count in all 336 hours and reproduce each daily total. Washington peaks westbound at 833 on Thursday at 17:00. Rancho reaches 1,826 southbound on Tuesday at 07:00 and 1,788 northbound on Wednesday at 17:00.

Scale each hour by seven times the daily average divided by the observed two-way week. Divide evenly between through lanes and interpolate between local half-hour anchors on the motion clock. Admission uses each vehicle's entry time. Real elapsed hours preserve the order of the skipped and repeated Pacific hours.

The shared queues accept at most 24 slots per lane per 144-second cycle. Washington uses an 8.6-second slot and Rancho uses 6 seconds. Two scaled Rancho peaks exceed 1,800 vehicles per direction per hour. The cap removes about 44 expected entries in a week. A local replay of all ticket decisions from December 27, 2026 through January 2, 2027 admitted 84,358 vehicles on Washington and 245,701 on Rancho. These measure simulated entries, with traffic at one counter standing in for the entire corridor. Turning counts and lane preferences are future work.

## Where the cars drive

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), from the December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html). The model simplifies the centerlines to 0.35 m tolerance before rounding distances to metres and ground coordinates to decimetres. It offsets lanes on the ground before projecting the view.

* [Washington](https://www.openstreetmap.org/way/848264377) runs 3,024 m with two through lanes per direction. Lane centers sit 3.4 and 6.8 m from the shared center, leaving the turn lane clear. Short divided sections use a midpoint. Free speeds of 13.1–13.9 m/s stay below the mapped 35 mph.
* [Southbound](https://www.openstreetmap.org/way/1053626126) and [northbound](https://www.openstreetmap.org/way/1055066119) Rancho follow separate 1,500 m carriageways with three through lanes each, spaced 3.4 m apart. Free speeds of 14.1–18.9 m/s stay below the mapped 45 mph. Turn pockets are unused.

The signals follow mapped approaches at Decatur, Valley View and Rancho on Washington, then Airport Drive, Smoke Ranch / Carey and Lake Mead on Rancho. At [Smoke Ranch](https://www.openstreetmap.org/node/5711205372) and [Carey](https://www.openstreetmap.org/node/137427974) the mapped nodes sit inside the intersection, so the model sets the gates back 9 m. Signal timing and curb lamps are estimates. Opposing through lanes share 61 seconds of green and 4 seconds of yellow in the illustrative 144-second plan. Pedestrian calls and emergency preemption are outside this model.

## Registration and checks

<details>
<summary>Survey alignment and repeatability</summary>

`scheduled_west` checks the west header, survey time and six 2 × 2 daylight patches per road. Each corridor can fail independently. The road shader checks the west solar ground bits under every contributing sample, including half-step pans. Recheck the patches and road clearance after changing the extract, projection or baker.

The incoming pass reuses booking slots 0–9. These views end west of the southern routes. Distinct stream keys invalidate stale queues on a jump, and Downtown uses separate slots when both are visible. The outgoing clock blend rebuilds the older queues without touching current bookings.

Run `blood test --engine native --release --guard -k 'West traffic'` for the counts, geometry, signal stops, following gaps, light response, mask taps, rewind and booking checks. With a local survey, compare cold and cached draws at (−4700, −1932), (−6620, −3224), (−4980, −2120) and (−2714, −2474), adding one display pixel to either axis and then both.

A local quarter-metre sweep placed all 84,384 lane samples within the projected road widths. Foreground cover hid 28 samples. At four alignments and seven motion times per camera, all 112 paired renders matched in pixels and damage marks. The mixed-view check used the surveyed west masks and an open test mask for Downtown. On the combined arterial view, the noon and 20:30 passes changed 178 and 370 ASCII cells respectively on December 29, 2026.

</details>
