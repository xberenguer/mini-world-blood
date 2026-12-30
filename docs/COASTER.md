# The Big Apple Coaster at New York-New York

| [The first train of the day](https://xberenguer.github.io/mini-world-blood/#view=1786212056000,1009,795) | [The same climb at night](https://xberenguer.github.io/mini-world-blood/#view=1798603278272,1009,795) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1786212056000,1009,795"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/apple-coaster.webp?v=28a1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/apple-coaster.gif?v=28a1" alt="A yellow train drops down the left side of the hotel, runs across the bottom and climbs toward the red rooftop loop." width="360"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798603278272,1009,795"><img src="https://xberenguer.github.io/mini-world-blood/gallery/apple-coaster-night.webp?v=28a1" alt="Yellow taxi cars climb diagonally toward the roof against the dark casino at night." width="360"></a> |
| Saturday, August 8, 2026 · 11:00:56 AM PDT · 3× | Tuesday, December 29, 2026 · 8:01:18 PM PST |

[Full view](https://xberenguer.github.io/mini-world-blood/gallery/apple-coaster-view.webp?v=28a1) · From **South Strip**, move about one seventh of a screen left and one sixth up. The red track wraps around the towers just above and to the right of the [arena garage](ARENA.md). Look for three yellow taxi cars coupled together.

Watch the yellow cars crest the lift on the left. They dip over the driveway, turn and [drop along Tropicana](https://xberenguer.github.io/mini-world-blood/#view=1786212069000,1009,795). Follow them up to the right, through the [vertical loop](https://xberenguer.github.io/mini-world-blood/#view=1786212080800,1009,795) and into the [twist and dive](https://xberenguer.github.io/mini-world-blood/#view=1786212086000,1009,795) at the far end. Later, the cars [spiral down](https://xberenguer.github.io/mini-world-blood/#view=1786212117000,1009,795), brake and disappear inside. The red steel stays visible [before opening](https://xberenguer.github.io/mini-world-blood/#view=1786211999000,1009,795).

## Operating hours

The [resort listing](https://newyorknewyork.mgmresorts.com/en/entertainment/the-big-apple-coaster-and-arcade.html) and [MGM’s rider FAQ](https://www.mgmresorts.com/en/offers/all-inclusive-experience.html) both give daily hours of 11 AM to midnight, weather permitting. The Tuesday and Wednesday closure on the listing is for the ticket office. The [2026 fact sheet](https://newsroom.mgmresorts.com/download/New%2BYork-New%2BYork%2BFact%2BSheet%2B2026%2B%281%29.pdf#page=3) lists an earlier 11 PM close Monday through Thursday. The simulation follows the two current listings, checked December 29, 2026.

The [model](../src/applecoaster.blood) starts on August 1, 2022, the end of the survey. It alternates two trains. Each one slows to rest inside, waits and accelerates out of the station. On busy evenings the next train can start climbing while the previous one is still braking. [Watch both trains on December 26 at 8:45 PM](https://xberenguer.github.io/mini-world-blood/#view=1798346745280,1009,795). Steel and cars share the same height order, even during an overlap.

The [2017 operations account](https://blooloop.com/theme-park/in-depth/new-york-new-york/) predates the [replacement trains](https://rcdb.com/139.htm). A [2022 rider report](https://www.reddit.com/r/rollercoasters/comments/tdokxd) describes two trains and short peak intervals. These observations support an estimate. The current number of active trains, station layout, actual dispatch intervals, rider counts, maintenance and wind holds are unknown.

The [dispatch model](../src/appledispatch.blood) varies loading by departure, hour, day of week and holiday. It reserves the whole circuit before closing. Rain and storms fade the cars out. Replaying the full 2026 calendar with clear weather gives 19–35 departures per clock hour and an average of 24.3. The shortest modeled wait back at the station is 40.8 seconds. These figures describe the simulation. They assume continuous operations during the advertised hours.

<details>
<summary>Route, speed and checks</summary>

The [hotel](https://www.openstreetmap.org/way/115661793), [lift approach](https://www.openstreetmap.org/way/1035252213), [Tropicana run](https://www.openstreetmap.org/way/1035252211), [helix](https://www.openstreetmap.org/way/646113820) and [tunnel](https://www.openstreetmap.org/way/646113825) follow the December 26 Nevada extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [USDA aerial survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126219?f=pjson) shows the rooftop footprint. Height slices through the [USGS Clark County lidar](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf#page=3), unit NV_ClarkCo_2_B22, distinguish the rising and falling rails. Where the plan overlaps, the [route](../src/appleroute.blood) follows those returns and interpolates gaps. The indoor leg is approximate.

The measured profile agrees with the fact sheet’s 203-foot high point and 144-foot largest drop. The [Roller Coaster DataBase](https://rcdb.com/139.htm) gives 4,777 feet, 2 minutes 40 seconds, two inversions and three cars with three rows each. The [yellow taxi theme and red track](https://www.vegas4locals.com/coupons/las-vegas-tours-and-attractions/big-apple-roller-coaster/) carry into the display. Each car has its own front and rear position. The bodies are slightly widened to read at 5 × 7.

The 165 positions span about 1,468 meters in three dimensions. The ride clock scales that distance to 1,456 meters. A modeled 3.15 m/s chain pull gives way to a gravity run with losses and braking. Peak speed is about 29.85 m/s, close to MGM’s 67 mph. Higher rails cross in front of lower cars. In the original view the bottom of the bend leaves the screen. Pan down to see the rest on the southern map.

Run `blood test --release --guard -k "Big Apple"` for the [calendar, speed and camera checks](../src/appletests.blood). These commands reproduce the poster and clip with the [prepared maps](VALLEYWORK.md#download-prepared-data).

```sh
./projector --view-proof 1786212073250 1009 795
./projector --mountain-sequence 1786212056000 1009 795 157 250 1165 720 240 210
```

On one Mac, 147 camera and time choices each matched on repeat and fresh redraw. Another 60 frames replayed correctly with the southern extension disabled. The 157 clip frames were distinct. The poster changed 174 cells inside the ride area. At the twist and dive, nine cells changed just for the train. Changing any single one of 8,188 local registration samples disabled the overlay. In six paired runs, the median added frame time was 0.16 ms at the original center and 0.62 ms while panning. Host load varied between pairs.

</details>

Farther south, [Mandalay Bay Beach](MANDALAY.md) sends a summer wave toward the sand every 90 seconds.
