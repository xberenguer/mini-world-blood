# Two buses at Sands

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798412115000,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/sands-coaches.webp?v=29s1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sands-coaches.gif?v=29s1" alt="Two buses wait on opposite sides of the junction. The bus at lower right pulls toward the upper left before the other bus starts." width="640"></picture></a>

[Sunday, December 27, 2026 at 2:55:15 pm](https://xberenguer.github.io/mini-world-blood/#view=1798412115000,0,0) in Las Vegas. Look just above the center of the starting view, between Treasure Island and Palazzo. Two Deuce buses are waiting in the curb lanes. Follow the white bar from a bus across to the car stop. The northbound light turns green 4.5 seconds into this replay. Southbound follows 5.5 seconds later.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798436672500,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/sands-avenue.webp?v=29s1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sands-avenue.gif?v=29s1" alt="At night the Strip queues stay red while cross traffic starts from Spring Mountain and then from Sands Avenue." width="640"></picture></a>

[Later that night](https://xberenguer.github.io/mini-world-blood/#view=1798436672500,0,0), the cross street takes its turn. Watch the approach from the lower left. Spring Mountain gets green 3.5 seconds into this clip. Traffic coming from Sands gets green another 9.3 seconds later. Both clips compress time. The intervals here are in simulated seconds.

## What fits on the road

The [December 26 Nevada survey](MOUNTAINROADS.md) places a separate forward-facing signal on each incoming carriageway. The lane counts describe those mapped approaches. The picture has one through stream per direction, plus the bus lanes on the boulevard.

| Approach | Signal | Mapped lanes | Markings on the illustration |
| --- | --- | ---: | --- |
| [Las Vegas Boulevard south](https://www.openstreetmap.org/way/1030272602) | [13060955054](https://www.openstreetmap.org/node/13060955054) | 6 | White bar and a short solid divider near the turn pocket |
| [Las Vegas Boulevard north](https://www.openstreetmap.org/way/1197093736) | [13060955053](https://www.openstreetmap.org/node/13060955053) | 4 | White bar and broken white divider |
| [Spring Mountain east](https://www.openstreetmap.org/way/674621857) | [13060955055](https://www.openstreetmap.org/node/13060955055) | 5 | White bar and yellow median edge |
| [Sands west](https://www.openstreetmap.org/way/1101647967) | [13060955056](https://www.openstreetmap.org/node/13060955056) | 7 | White bar and yellow median edge |

[Clark County Public Works, bridge map 5](https://www.clarkcountynv.gov/adobe/assets/urn%3Aaaid%3Aaem%3A04723e54-e22d-4a80-9e36-547aa0037d8c/original/as/pedestrian-bridge-maps-7-21-26.pdf#page=5) shows the three elevated crossings over Spring Mountain, the boulevard and Sands. Paint stops at the covered portions of the road. The public survey view keeps its existing lane lines and adds the four bars.

The [FHWA marking conventions](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part3.pdf) guide color and line style. Widths, stripe lengths and setbacks are visual estimates fitted to the simulated vehicles. At this scale the individual turn lanes cannot be resolved. The [light cycle](../src/phases.blood) and [side-street windows](../src/sands.blood) use representative RTC FAST observations for signal 2192. The [schedule and traffic sources](../DATA.md#local-simulation) do not give the actual queue, bus positions or light colors at either replay time.

## Reproduce the check

Use the [pinned Nevada extract and Python environment](MOUNTAINROADS.md). Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.

```sh
python3 tools/check_sands.py /path/to/nevada-latest.osm.pbf
blood test --release --guard -k Sands
```

The [clearance tests](../src/sandspavementtests.blood) walk the actual approach paths back from the junction and check the longest car and both coach noses. The [paint pass](../src/sandspavement.blood) runs once when loading a matching map. It leaves signal timing, admissions and vehicle paths unchanged. Both camera crops and frame steps are in [the site gallery list](../tools/site-shots.txt).

The release build changed 84 source samples on the illustration and 29 on the survey. The paint pass took about 42 and 14 microseconds respectively on the test Mac, measured as the median of eight batches of 160 calls with the original pixels restored outside the timer. In the full daylight, dusk and night checks, every changed character lay inside columns 226–241 and rows 53–67 of the starting view.
