# A wave at Mandalay Bay Beach

<a href="https://xberenguer.github.io/mini-world-blood/#view=1786217413000,1664,1364"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/mandalay-surf.webp?v=28m1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/mandalay-surf.gif?v=28m1" alt="A white wave travels up the narrow turquoise pool, fans out under bright swim caps and breaks along the pale beach below the red shades." width="720"></picture></a>

[Watch the next wave](https://xberenguer.github.io/mini-world-blood/#view=1786217413000,1664,1364) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/mandalay-surf-view.webp?v=28m1) · 3× speed · Saturday, August 8, 2026 · 12:30:13 PM PDT

From **South Strip**, move about one eighth of a screen right and one fifth down. Find the turquoise pool that opens like a fan toward a row of red shades. A white line forms at the bottom two seconds into the replay. Follow it past the [deep end](https://xberenguer.github.io/mini-world-blood/#view=1786217424000,1664,1364). The swimmers [rise with the crest](https://xberenguer.github.io/mini-world-blood/#view=1786217432000,1664,1364) and drift back. Watch the quieter water on the right for the last curl. Compare the [winter pool](https://xberenguer.github.io/mini-world-blood/#view=1798489831000,1664,1364).

For the [towers and convention center](SOUTH-DISTRICT.md), use camera
`1610 1230`. Follow the crease in the W, then the gold tower's three arms
and [roof steps](BAY-DETAILS.md) past the beach. The local edition keeps
the registered wave and swimmer timing of the earlier gallery.

## What sets the rhythm

[MGM Resorts](https://www.mgmresorts.com/en/faq.html) gives a 90-second interval, a 3½-foot wave and four feet of average depth. MGM featured the wave pool in its [August 2026 guide](https://www.mgmresorts.com/en/blog/august-2026.html). [Hotel Tip Las Vegas](https://hoteltiplasvegas.com/mandalay-bay-vs-park-mgm/) recorded 9 AM to 6 PM daily hours on October 5. On December 28 the [resort](https://mandalaybay.mgmresorts.com/en/amenities/beach.html) listed a seasonal closure and noted that weather and events can affect hours.

The [simulation](../src/mandalay.blood) applies those daily hours from April through October, starting with the May 16, 2024 survey. The exact season, first wave at 9:00:15 AM and number of swimmers are estimates. The pool fills with more swimmers on summer weekends and holidays. The scene fades out in rain and storms. Check the hours again when the resort announces its spring opening.

<details>
<summary>Waterline, movement and checks</summary>

The [pool](https://www.openstreetmap.org/way/116660356) and [sand](https://www.openstreetmap.org/way/399554397) follow the December 26 map, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The [USDA survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126219?f=pjson) informed the depth colors and groups of red shades. The water mask contains 389 visible samples and excludes the deck that projects into the right side. A weaker wave rounds that corner.

Following the [shallow-water approximation](https://tidesandcurrents.noaa.gov/publications/Understanding_Tides_by_Steacy_finalFINAL11_30.pdf#page=37), the model slows the wave from 4.25 to 2.45 meters per second as it approaches the beach. The main crossing takes about 24 seconds. The depth profile, foam and cap motions are illustrative.

Capture a frame with the [prepared survey](VALLEYWORK.md#download-prepared-data). The sequence command also needs the regional maps.

```sh
./projector --view-proof 1786217424000 1664 1364
./projector --mountain-sequence 1786217413000 1664 1364 157 250 1160 755 240 154
```

The [tests](../src/mandalaytests.blood) cover 360 launches in a summer day, storms, daylight, swimmer motion, water boundaries and the final 5 × 7 characters. On one Mac, the deep-end frame changed 81 cells, including 26 for the wave and swimmers. All 105 views matched on repeat and fresh redraw. Changes to any one of 1,408 local map samples suppressed the scene. The whole screen matched the previous build before opening, at closing and in December.

</details>

After dark, look up at the [gold lights on the tower](desertpanels.md). Follow the [tram to Luxor and Excalibur](TRAM.md) along the east side of the resorts.

Across Tropicana, follow the [lazy river at MGM Grand](LAZYRIVER.md) from one footbridge to the next.
