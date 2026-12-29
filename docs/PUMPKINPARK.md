# From the beds to the wash station

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798304545000,15156,-3758"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-pumpkin.webp?v=28g1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-pumpkin.gif?v=28g1" alt="A worker in blue brings a yellow tub from the pale circular plaza toward the rows. A visitor in pink follows. A flash of pale blue marks the rinse on the way back." width="660"></picture></a>

[Join the pick-your-own market](https://xberenguer.github.io/mini-world-blood/#view=1798304545000,15156,-3758) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-pumpkin-view.webp?v=28g1) · 10× speed · Dec 26, 2026 · 9:02 AM PST

From **Mountains & Lake Mead → Warm Springs & Racetrack**, move down about two fifths of a screen and slightly right. Find the pale ring near the center. A worker in blue takes a yellow tub to the beds and makes two trips down the rows. The customer in pink leaves with a bunch of greens. Look for a [flash of water](https://xberenguer.github.io/mini-world-blood/#view=1798304655000,15156,-3758) at the rinse stop.

* [Volunteer morning](https://xberenguer.github.io/mini-world-blood/#view=1797700117000,15156,-3758) · The person in orange stays to help fill the tub.
* [Summer shift](https://xberenguer.github.io/mini-world-blood/#view=1782135376000,15156,-3758) · One worker starts a round at 6:36 AM PDT on June 22.
* [Sunday at the garden](https://xberenguer.github.io/mini-world-blood/#view=1798391002000,15156,-3758) · The beds remain visible when the garden closes.

## Two gardens on Drake Street

[Henderson](https://www.cityofhenderson.com/Home/Components/FacilityDirectory/FacilityDirectory/365/752) lists separate public and reservable gardens at 405 Drake Street. The city gives Monday through Saturday hours of 7 AM to 2 PM from September through May and 6 AM to noon in summer, with ten holiday closures. The [Garden Farms opening notice](https://gardenfarms.net/event-calendar/pumpkin-park-grand-opening) dates the opening to October 26, 2023 at 3 PM and describes raised beds and a vegetable wash station.

[Garden Farms](https://gardenfarms.net/event-calendar) scheduled 8 to 11 AM volunteer sessions on [December 5](https://gardenfarms.net/event-calendar/ynepe855mczhwbs-jdwkx-5r3sl-58l7g-yy9t7-76f67-px5sn-7szc8) and [December 19](https://gardenfarms.net/event-calendar/ynepe855mczhwbs-jdwkx-5r3sl-58l7g-yy9t7-76f67-dtlcj-m6zrx-krcpn). The December 12 and [December 26](https://gardenfarms.net/event-calendar/pumpkinparkpiy-4ph5c-2nh4m-pr8nn-swghl-b896e-9phrc-f4pa7-nn5ss-a7fbs-ctyac-6c42y-r5rg4-rh2w3-299ff-9pakw-pb5tt-79fk6-j3l7r-crz5a-7cxzf-3ttb2-af2dr-fa7lb-nm9a4-rsmh9-47rzs-rbjd9-3mlwd-r5n8c-gyblz) market listings give the same time. The December 12 summary also mentions 10 AM to 2 PM. The scene uses the individual listings and applies all four dates only in 2026.

<details>
<summary>Placement, timing and replay checks</summary>

The December map still shows [old playing fields](https://www.openstreetmap.org/way/484638199), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The [city boundary](https://maps.cityofhenderson.com/arcgis/rest/services/public/ParksTrails/MapServer/5) for Pumpkin Park, object 2768, and the [park plan](https://www.cityofhenderson.com/home/showpublisheddocument/3098/637406245886400000) place the gardens in the western half. The [May 19, 2024 USDA survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126400?f=pjson) shows arcs of beds beside the plaza. The [model](../src/valleypumpkin.blood) groups them into 28 visible rows. It leaves the eastern half alone.

The model estimates the walk, wash point, crops and workers. The leaf colors follow a cool-season cycle informed by [Nevada Extension](https://extension.unr.edu/publication.aspx?PubID=3017). A 150-second round can start once per quarter hour. Mornings are busier, and rain or storms fade out the people. Before weather, the 2026 model has 1,384 solo rounds, 21 rounds with volunteers and 17 with visitors. These are simulated opportunities to spot the activity. Recheck the December 28, 2026 sources when the park expands or the operator publishes a new schedule.

With a [prepared map](VALLEYWORK.md#download-prepared-data), capture the visit or the first stop 57 seconds in.

```sh
./projector --mountain-sequence 1798304545000 15156 -3758 151 1000 1160 755 220 154
./projector --mountain-proof 1798304602000 15156 -3758
```

The [tests](../src/valleypumpkintests.blood) check the calendar, walking pace, stops, wet weather, crops and rewind. On one Mac 63 views matched on repeat and fresh redraw. All 90 changes to registered terrain records suppressed the scene. At the first stop the garden changed 59 cells. Comparing the same garden without people isolated seven cells of activity.

</details>
