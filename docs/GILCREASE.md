# Wagon rides at Gilcrease Orchard

<a href="https://xberenguer.github.io/mini-world-blood/#view=1791047102000,-14532,-5510"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-gilcrease-autumn.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-gilcrease-autumn.gif?v=28r2" alt="The wagon travels past pumpkins between the rows at Gilcrease Orchard." width="510"></picture></a>

[Ride past the pumpkins](https://xberenguer.github.io/mini-world-blood/#view=1791047102000,-14532,-5510) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-gilcrease-autumn-view.webp?v=28r2) · 6.72× speed · Oct 3, 2026 · 10:05 AM PDT

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797732422000,-14532,-5510"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-gilcrease.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-gilcrease.gif?v=28r2" alt="A wagon headlamp passes three strings of lights at Gilcrease Orchard." width="510"></picture></a>

[Follow the headlamp](https://xberenguer.github.io/mini-world-blood/#view=1797732422000,-14532,-5510) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-gilcrease-view.webp?v=28r2) · 6.72× speed · Dec 19, 2026 · 6:07 PM PST

A little wagon passes rows of pumpkins in October. Return in December
and follow its headlamp through three strings of orchard lights.

Choose **Gilcrease Orchard** under **Mountains & Lake Mead**. For the seasonal lights, open the dated December link above. Regular navigation keeps the current clock.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797300450000,-14532,-5510"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-orchard-closed.webp?v=28r2" alt="The same rows after dark on a Monday without a scheduled ride." width="680"></a>

[Visit on a closed night](https://xberenguer.github.io/mini-world-blood/#view=1797300450000,-14532,-5510) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-orchard-closed.webp?v=28r2) · Dec 14, 2026 · 6:07 PM PST

## Offline regional replay

Use pan `-14532 -5510` on the prepared regional survey. The wagon
travels up and slightly left of centre, beside the trees.

```sh
./projector --mountain-proof 1797732450000 -14532 -5510
```

That command writes one native ASCII frame to `view-proof.ppm`. For
a moving view use whole-cell crop `231 108 51 22`, 96 frames at
560 ms intervals. Start at `1797732422000` for the lights or at
`1791047102000` for harvest.

| Pacific time in 2026 | UTC milliseconds | Look for |
| --- | --- | --- |
| October 3 at 10:05:30 am | `1791047130000` | Wagon passing the pumpkins |
| October 3 at 10:09:30 am | `1791047370000` | Pumpkins between rides |
| October 31 at 2 pm | `1793480400000` | Harvest closes |
| December 14 at 6:07:30 pm | `1797300450000` | Dark orchard on a Monday between events |
| December 19 at 6:07:30 pm | `1797732450000` | Headlamp alongside the lights |
| December 19 at 6:11:30 pm | `1797732690000` | Lights between rides |
| December 19 at 8:30 pm | `1797741000000` | Lights out |

## What the orchard advertised

[Fall Harvest](https://thegilcreaseorchard.org/fall-harvest/) includes
pumpkin picking and wagon rides. [Family Fun Vegas](https://familyfun.vegas/event/fall-harvest-2026-at-gilcrease-orchard/2026-10-27/)
lists September 26 through October 31, 2026 on Tuesdays, Thursdays,
Saturdays and Sundays from 7 am to 2 pm. [FOX5](https://www.fox5vegas.com/2026/09/09/gilcrease-orchard-tickets-sale-soon-fall-harvest/)
reported the same hours.
[Vegas Family Events](https://vegasfamilyevents.com/gilcrease-orchard-pumpkin-patch/)
adds Friday, October 30 and reports five to ten minutes between wagons.
The model assumes the same hours for that extra Friday.

The [Christmas rides](https://thegilcreaseorchard.org/christmas-wagon-rides/)
go through illuminated displays. The [orchard foundation's ticket calendar](https://www.tickettailor.com/events/gilcreaseorchardfoundation/2452999)
lists December 4–6, 10–13 and 17–22, 2026 from 4:30 to 8:30 pm.

Ticket times cover entry to the event and activities can change.
The [scene](../src/valleyorchard.blood) uses those event windows in
Las Vegas time. Both seasons use a simulated eight-minute cycle.
The wagon enters this stretch after 50 seconds and takes 80 seconds
to pass. Its route, speed, shape and lights, the pumpkin clusters
and the timing and placement of the decorations are illustrative.
No dates repeat automatically in 2027.

## How the lane was chosen

The entire scene falls inside [the mapped orchard](https://www.openstreetmap.org/way/27631409).
Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The [USGS 3DEP Clark County survey](https://portal.opentopography.org/usgsDataset?dsid=NV_ClarkCo_2_B22)
was flown in July and August 2022. Ground returns with low reflected
intensity trace a roughly four-metre-wide band beside parallel rows
of taller vegetation. The model uses about 139 metres from
36.302478° N, 115.247220° W to 36.303511° N, 115.246350° W. In a
2.9 m strip along that section, none of 4,011 sampled returns rose
more than 1.2 m above the median of the five nearest ground points.
Taller returns cluster about 5.6, 10.8 and 20 m to the west. These
three rows guide the strings of lights. The line stays over 100 m
from the nearest mapped road, [Whispering Sands Drive](https://www.openstreetmap.org/way/14310873).
These measurements support an open corridor in 2022. The actual
2026 ride path is unconfirmed.

Four short checks of the local terrain in `ridge.bin` guard placement.
A missing or changed sample strip suppresses the scene. Each frame
starts from the ordinary terrain, adds the scene in source coordinates
and passes through the shared printable ASCII fit. The [tests](../src/valleyorchardtests.blood)
cover every minute of 2026, the year boundary, clipping on all four
sides and absent survey data.
