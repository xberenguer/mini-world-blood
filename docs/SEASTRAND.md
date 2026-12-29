# One more tree at Seastrand Park

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798490810000,-8719,-7264"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-seastrand.webp?v=28s1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-seastrand.gif?v=28s1" alt="A gold pickup turns into the lot. Two neighbors in pink and blue unload a green tree, carry it toward the lower left and return empty-handed." width="660"></picture></a>

[Watch the fourth drop-off](https://xberenguer.github.io/mini-world-blood/#view=1798490810000,-8719,-7264) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-seastrand-view.webp?v=28s1) · 10× speed · Dec 28, 2026 · 12:46:50 PM PST

From **Mountains & Lake Mead → Highlands Gardens Park**, move half a screen right and about four fifths of a screen up. Look for the gold pickup in the paved lot below the blue courts. Two people in pink and blue [carry their tree](https://xberenguer.github.io/mini-world-blood/#view=1798490863000,-8719,-7264) down and left. [After they leave](https://xberenguer.github.io/mini-world-blood/#view=1798490952000,-8719,-7264), the tree stays on the pile. To see the first tree go down, [jump back to Saturday morning](https://xberenguer.github.io/mini-world-blood/#view=1798303998000,-8719,-7264).

[Springs Preserve](https://www.springspreserve.org/education-conservation/christmas-tree-recycling-sites.html?lang=en) lists the park at 6330 Camino Eldorado. North Las Vegas scheduled drop-offs of undecorated, natural trees for mulch from [December 23, 2026 to January 20, 2027](https://www.fox5vegas.com/2026/12/21/where-recycle-christmas-trees-henderson-north-las-vegas/), [daily from 6 AM to 11 PM](https://www.ktnv.com/neighborhoods/north-las-vegas/north-las-vegas-opens-christmas-tree-recycling-drop-off-sites-turning-real-trees-into-free-mulch). The city dates extend beyond the regional schedule. For the next stop, [follow the spring ducklings](OUTERHOMES.md#a-line-of-ducklings-at-aliante) at nearby Aliante.

<details>
<summary>Modeled trips and placement checks</summary>

The [city survey](https://www.cityofnorthlasvegas.com/home/showpublisheddocument/5948/638245970909570000#page=212) describes two parking areas. The announcements name the park. The [model](../src/valleyseastrand.blood) chooses the [eastern lot](https://www.openstreetmap.org/way/1017983415), the bay, the pile and the two people. The pickup enters along the [north aisle](https://www.openstreetmap.org/way/556615024) and leaves on the [center aisle](https://www.openstreetmap.org/way/556615022). All four corners stayed inside the lot at 100 ms intervals in the December 26 map, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.

The model shows 109 simulated visits between 8 AM and 4 PM over the 29 days. December 26 through January 5 carries the most traffic. Each trip takes 142 seconds. Rain dims the scene. The model shows the pile in daylight and starts fresh every morning. Recheck the December 28 sources before adding another winter.

With a [prepared map](VALLEYWORK.md#download-prepared-data), capture the trip or its 53-second mark.

```sh
./projector --mountain-sequence 1798490810000 -8719 -7264 143 1000 1160 755 220 154
./projector --mountain-proof 1798490863000 -8719 -7264
```

The [tests](../src/valleyseastrandtests.blood) check the calendar, earlier arrivals, both turns, unloading, the return walk, signed crop edges and rewind. In one Mac replay, the pile changed six cells. The pickup and people carrying their tree changed eight more at 53 seconds. All 63 views matched on repeat and fresh redraw. Changing any of the 16 local map records suppressed the scene. The full frames at night and on December 22 matched the previous build.

</details>
