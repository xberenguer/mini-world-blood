# Topgolf behind MGM Grand

| [Afternoon on the range](https://xberenguer.github.io/mini-world-blood/#view=1798408830000,1240,284) | [After dark](https://xberenguer.github.io/mini-world-blood/#view=1798426830000,1240,284) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798408830000,1240,284"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/topgolf.webp?v=29g1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/topgolf.gif?v=29g1" alt="A pickup cart sweeps the west side of the range as white strokes cross the grass." width="360"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798426830000,1240,284"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/topgolf-night.webp?v=29g1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/topgolf-night.gif?v=29g1" alt="White traces fly from the curved roof toward a fan of bright targets. A ring flickers when a shot drops in." width="360"></picture></a> |
| December 27, 2026 · 2:00:30 PM PST · 1.5× | Same evening · 7:00:30 PM PST · 1.5× |

From **South Strip**, pan north to [1240, 284](https://xberenguer.github.io/mini-world-blood/#view=1798426833125,1240,284). Look just above the center of the [full view](https://xberenguer.github.io/mini-world-blood/gallery/topgolf-view.webp?v=29g1). The white strokes start at the curved building on the lower right. Follow one to a colored ring. The slower yellow and cream speck passing the blue target is the ball collector. You can also see the field at the right edge of [Home](https://xberenguer.github.io/mini-world-blood/#view=1798426836750,0,0).

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798383600000,1240,284"><img src="https://xberenguer.github.io/mini-world-blood/gallery/topgolf-quiet.webp?v=29g1" alt="The same field at seven in the morning, before the targets light up." width="360"></a>

[At 7 AM](https://xberenguer.github.io/mini-world-blood/#view=1798383600000,1240,284) the range is quiet. [Topgolf Las Vegas](https://topgolf.com/us/las-vegas/) and [MGM Grand](https://mgmgrand.mgmresorts.com/en/amenities/topgolf.html) list a 10 AM opening and midnight closing, extended to 1 AM on Friday and Saturday nights. The [venue FAQ](https://topgolf.com/us/las-vegas/faq/) describes covered bays and year-round play even in rain.

The simulation applies that schedule from August 1, 2022, the end of the terrain survey. It reads the two special dates posted in December 2026 as [New Year's Eve through 1 AM](https://xberenguer.github.io/mini-world-blood/#view=1798792200000,1240,284) and January 4, 2027 with a break from [4:30 PM](https://xberenguer.github.io/mini-world-blood/#view=1799109000000,1240,284) to [10 PM](https://xberenguer.github.io/mini-world-blood/#view=1799128830000,1240,284). Those exceptions apply once. Recheck the venue before extending them. Simulated thunderstorms dim the range.

## How the shots land

[McCarthy](https://www.mccarthy.com/projects/topgolf-las-vegas) describes four levels and a 215-yard outfield. The [Las Vegas Sun](https://lasvegassun.com/news/2016/may/24/with-topgolf-las-vegas-open-for-business-how-to-pl/) counts eleven targets. The [published sport rules, page 4](https://www.sone.org/file_download/7df5ddee-11e7-4c2c-bb4f-4098d9c215a8#page=4) give the colors and far trench. [BizBash](https://www.bizbash.com/meetings/breaking-convention-extraordinary-meeting-venues-within-mgm-resorts-in-las-vegas) mentions the collection cart.

The [model](../src/golfrange.blood) samples 17 central positions across the venue's 120 bays. Each shot starts behind the canopy, follows a gravity arc and bends slightly with the wind. The cart takes two passes through the western gap every five minutes while its shadow follows the sun. The tee positions, weekend cadence, cart route, [brief ring flashes and shot paths](../src/golfrangeink.blood) are estimates. There is no live attendance or scoring feed.

At the closest standard view a [42.67 mm ball](https://www.usga.org/equipment-standards/equipment-rules-2019/equipment-rules/part-4-rule-4.html) spans roughly 0.03 screen pixels. A single faint glint follows the ball, shared among at most four display pixels. It fades during the last 180 milliseconds. Only the target registers the hit. The cart and rings have their own lighting.

The ten rings keep their different colors. Their strongest strokes
blend with the underlying grass at up to 112/256 after dark and
105/256 in full sun. The recess keeps less color than the rim.
The center fades with the score. The far trench uses the same night
ceiling. A [view from above the Las Vegas range](https://images.squarespace-cdn.com/content/v1/684e121dd3ef4156ea68934b/e3237c7e-69ac-4118-8130-d4b214648b88/33-web-or-mls-FJ7A8609.jpg)
shows the colored targets after dark. The mix and scoring pulse are
visual estimates. Neither determines the hours, flying balls or cart.

<details>
<summary>Survey and replay checks</summary>

The December 26 Nevada extract supplies the [grounds](https://www.openstreetmap.org/way/1023100980), [bay curve](https://www.openstreetmap.org/way/1023100979) and [field](https://www.openstreetmap.org/way/435339578), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The [USGS Clark County B22 survey](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf#page=3) provides [lidar points](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json). Relative to 36.106° N, 115.16477° W, use 90,000 m per degree east and 111,000 m per degree north. Of 196,276 returns in the field, 21,543 fall between 635 m and 638 m plus 0.0095 times northing. A 0.5 m grid with two closing iterations reveals ten round depressions. Exclude a narrow strip along the west edge. Centers are means of occupied cells and radii approximate their 98.5th percentile distances. One yellow center falls about 2 m east of the [mapped target](https://www.openstreetmap.org/way/687836606). The receiving trench is estimated at 198.5 m north.

```sh
blood test --release --guard -k 'Topgolf Las Vegas'
./projector --view-proof 1798426833125 1240 284
./projector --mountain-sequence 1798408830000 1240 284 151 125 1145 678 260 182
./projector --mountain-sequence 1798426830000 1240 284 151 125 1145 678 260 182
```

The [checks](../src/golfrangetests.blood) include the rings at five stages of a score in three light levels, both solstices and the two 2026 clock changes. On one Mac all 147 regional and 42 central selections matched repeated and fresh redraws. Matching day and night crops at Home and South were identical. Each clip had 151 distinct frames. All four native stills matched the gallery above the credit rows. Changing any of 4,158 local daylight samples suppressed the scene. Seven runs gave a median of 51 µs per active draw before ASCII fitting, 50 µs while panning and under 0.1 µs closed or off screen.

</details>

Nearby, watch a pair of guests meet at the [MGM Grand lazy river](LAZYRIVER.md).
