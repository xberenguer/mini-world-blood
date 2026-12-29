# A second pair of hands in Blue Diamond

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798313017000,-7331,10936"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-bluediamond.webp?v=28b1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-bluediamond.gif?v=28b1" alt="A blue figure walks along the road below the green ball field. A neighbor in red follows and the two carry a yellow parcel back together." width="660"></picture></a>

[Pick up the parcel](https://xberenguer.github.io/mini-world-blood/#view=1798313017000,-7331,10936) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-bluediamond-view.webp?v=28b1) · 8× speed · Dec 26, 2026 · 11:23 AM PST

Look just below the green ball field. A customer in blue walks right to the post office and disappears inside. A neighbor in red catches up outside. When the customer reappears, the neighbor takes one end of a yellow box and they walk back together.

The closest mountain stop is **Potosi Mountain**. Move up about four screens and a little left, or use the links to land at `-7331 10936`. Compare [a solo visit on Monday](https://xberenguer.github.io/mini-world-blood/#view=1798483144000,-7331,10936) with [the lunch break](https://xberenguer.github.io/mini-world-blood/#view=1798489290000,-7331,10936) and [Saturday after closing](https://xberenguer.github.io/mini-world-blood/#view=1798313520000,-7331,10936).

## At the counter

[USPS](https://tools.usps.com/locations/home.htm?location=1355233) lists the Blue Diamond Post Office at 2 Diamond Street. Customers can collect held mail and items with a pickup notice from 9:30 AM to noon and 12:30 to 4 PM on weekdays, and from 8 to 11:30 AM on Saturdays. The listing gives an 11 AM box delivery Monday through Saturday. [Box access](https://www.postallocations.com/nv/blue-diamond/blue-diamond) has separate hours. This scene follows counter service.

The [simulation](../src/valleyblue.blood) invents the customers, parcel sizes and times. A visit can start in each open quarter hour. Visits favor the hour after box delivery and thin out on hot-season afternoons. Up to one bulky pickup can occur each day, with a greater chance in December. The model gives the customer 29 to 59 seconds inside. Rain and storms fade the walkers. Before weather, the 2026 model has 1,567 visits including 77 shared lifts.

<details>
<summary>Calendar, placement and replay checks</summary>

The [USPS calendar](https://about.usps.com/newsroom/events/) keeps the Friday before a Saturday holiday open and moves Sunday observances to Monday. The model also accounts for [June 19, 2021](https://about.usps.com/newsroom/statements/061721-usps-operating-status-for-june-18-and-19.htm) and [January 9, 2025](https://about.usps.com/newsroom/statements/010725-usps-operating-status-for-national-day-of-mourning-jan-9-2025.htm). We checked the hours and 2026–27 calendars on December 28, 2026. Other years use the same weekly schedule and holiday rules. Recheck when USPS posts new hours or closures.

The route runs about 32 meters between [Diamond Street](https://www.openstreetmap.org/way/14315082) and the [post office](https://www.openstreetmap.org/way/1417652876) in the December 26 map, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The approach is illustrative. A fade covers the last steps to the door. The coats, parcel and spacing are enlarged to make them legible. Both the street and building surveys must match.

With a [prepared map](VALLEYWORK.md#download-prepared-data), capture the 112-second visit or the return trip 88 seconds in.

```sh
./projector --mountain-sequence 1798313017000 -7331 10936 141 800 1160 762 220 140
./projector --mountain-proof 1798313105000 -7331 10936
```

The [tests](../src/valleybluetests.blood) check hours, holidays, the lift, shadows, weather and crops. On one Mac all 63 views matched on repeat and fresh redraw, including one-pixel pans. All 48 changes to terrain or street records suppressed the scene. The return trip changed six cells at 11:25:05 AM. At 11:32 AM the entire frame matched the previous build.

</details>
