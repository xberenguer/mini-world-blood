# Flamingo Road over I-15

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798402268054,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/ramp-pair.webp?v=29f1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/ramp-pair.gif?v=29f1" alt="Two westbound queues approach the same stop bar from the upper right, then take turns entering the crossing." width="640"></picture></a>

[December 27, 2026 at 12:11:08 pm](https://xberenguer.github.io/mini-world-blood/#view=1798402268054,0,0) in Las Vegas. Look below the center of the starting view. I-15 runs from upper left to lower right. Flamingo crosses it on the diagonal. At the east end of the deck the first few westbound cars can [queue side by side](../src/flamingopair.blood). Both tracks stop at the wider white bar. The through light turns green five simulated seconds into this clip.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798433329594,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/ramp-amber.webp?v=29f1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/ramp-amber.gif?v=29f1" alt="The two Flamingo lights turn amber and then red. I-15 traffic continues under the deck." width="640"></picture></a>

[At 8:48:49 pm](https://xberenguer.github.io/mini-world-blood/#view=1798433329594,0,0) both lamps are amber. They turn red at 8:48:51 pm and green at 8:49:13 pm. Watch how freeway traffic continues under the [bridge](../src/freewaydepth.blood) while cars on Flamingo stop. Both clips play faster than real time.

## Which lights are these?

[FRA's DesertXpress traffic study, Appendix E, table 7-22](https://railroads.dot.gov/sites/fra.dot.gov/files/fra_net/2643/Appendix_E_Traffic_Impact_Analysis.pdf#page=118) identifies the northbound ramp junction separately from Hotel Rio Drive. The historical study supplies the junction name. The December 26, 2026 Nevada map places the [eastbound signal](https://www.openstreetmap.org/node/259857186) on the [five-lane approach](https://www.openstreetmap.org/way/27831412) and the [westbound signal](https://www.openstreetmap.org/node/1690217833) on the [three-lane approach](https://www.openstreetmap.org/way/27831419).

The lamps represent the two through directions on Flamingo. The [ramp meter](https://www.openstreetmap.org/node/5851475572) and ramp movements have no displayed phases here. The [existing 74-second clock](../src/phases.blood) closes through traffic for 25.5 seconds. The [indicators](../src/junctions.blood) show amber during the first four seconds of that interval, then red. This timing, the curb positions, stop bar setbacks and stripe widths are estimates. The queues keep their existing reservations.

The [road markings](../src/flamingoramps.blood) follow five separately mapped zebra crossings. Traffic islands interrupt the paint between the [off-ramp](https://www.openstreetmap.org/way/1436311008), [eastbound](https://www.openstreetmap.org/way/1436311010) and [westbound](https://www.openstreetmap.org/way/1436311012) carriageways, the [right turn](https://www.openstreetmap.org/way/1436311013) and the [entrance ramp](https://www.openstreetmap.org/way/1436311015). Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.

In 22 sample cycles, all 303 sampled car fronts crossed their white bars during the through window. This check interpolated crossings from 39,411 vehicle positions in the rendering path at 200-millisecond intervals with a conservative 2.46-sample nose. Cars already inside the junction could still be clearing it when amber began.

## Repeat the checks

Use the [pinned Nevada extract and Python environment](MOUNTAINROADS.md). The [tests](../src/flamingorampstests.blood) check the amber boundaries, clearance for the longest stopped car on each track, gaps at the islands and separation from the four freeway streams below. Both [gallery recipes](../tools/site-shots.txt) use the same camera.

```sh
python3 tools/check_flamingo_ramps.py /path/to/nevada-latest.osm.pbf
blood test --release --guard -k "Flamingo ramp"
```
