# East Flamingo at Howard Hughes Parkway

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798405032072,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/howard-day.webp?v=29h1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/howard-day.gif?v=29h1" alt="Three eastbound cars queue below the white stripes and pull away toward the upper right." width="640"></picture></a>

[Sunday, December 27, 2026 at 12:57:12 pm](https://xberenguer.github.io/mini-world-blood/#view=1798405032072,0,0) in Las Vegas. Look near the right edge of the starting view, east of Koval Lane. East Flamingo runs from lower left to upper right. Follow the first three cars over the white stop bar and across the striped walks toward Paradise Road.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798431820072,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/howard-night.webp?v=29h1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/howard-night.gif?v=29h1" alt="At night the red tail lights line up behind the walk and then move away one pair at a time." width="640"></picture></a>

[At 8:23:40 pm](https://xberenguer.github.io/mini-world-blood/#view=1798431820072,0,0), the brake lights make the queue easier to pick out. Both clips begin 5.5 simulated seconds before green and play faster than real time. The [model clock](../src/phases.blood) uses a 74-second cycle with 25.5 seconds of red. The cycle and trips are simulated.

## Road evidence

[Clark County's April 2024 Flamingo/Koval Bridge Study, Figure 14](https://www.clarkcountynv.gov/assets/documents/government/departments/public_works_department/240430-flamingo-koval-bridge-final-study.pdf#page=40) estimates 1,419 morning and 1,751 evening peak-hour through trips eastbound here and 1,206 and 1,647 westbound. These estimates give context for the two streams. The scene uses one stream per direction, with no separate Tuscany turns, cross traffic or pedestrian phases at this junction.

| Approach | Mapped lanes | Signalized zebra crossing |
| --- | ---: | --- |
| [Flamingo east](https://www.openstreetmap.org/way/1021902194) | 6 | [West walk](https://www.openstreetmap.org/way/1433970527) |
| [Flamingo west](https://www.openstreetmap.org/way/1022205721) | 5 | [East walk](https://www.openstreetmap.org/way/1433970524) |
| [Howard Hughes Parkway](https://www.openstreetmap.org/way/1055647322) | 4 | [North walk](https://www.openstreetmap.org/way/1433970522) |
| [Tuscany Casino Drive](https://www.openstreetmap.org/way/272840855) | 4 | [South walk](https://www.openstreetmap.org/way/1433970526) |

The four junction nodes average (1167.48, 279.55) in source samples. Previously a westbound car stopped at the modeled line could have its nose beyond the center of the walk. The [approach curves](../src/howard.blood) now place the junction at (1167.5, 279.5), easing back to the existing route on both sides. The longest stopped car clears each walk's centerline by more than four samples. The two Flamingo bars and the stripes use [FHWA marking conventions](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part3.pdf) with widths and setbacks estimated at character scale.

## Repeat the checks

Use the [pinned December 26, 2026 Nevada extract and Python environment](MOUNTAINROADS.md). Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.

```sh
python3 tools/check_howard.py /path/to/nevada-latest.osm.pbf
blood test --release --guard -k "Howard Hughes"
```

The [tests](../src/howardtests.blood) check both lead cars, spacing, lamp positions and the first Sunday booking through Paradise, including a rewind. Across eight one-hour checks covering weekday peaks, a quiet night and the weekend, 4,944 trips kept their original 29,664 junction bookings. Loading the markings changed 79 source samples on the illustration and 61 on the public survey. Both [camera recipes](../tools/site-shots.txt) cover the same 50 × 28 character rectangle.
