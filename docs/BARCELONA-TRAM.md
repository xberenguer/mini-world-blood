# Telefèric del Port

<a href="BARCELONA-METRO.md#bcn-tram"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/bcn-tram.webp"><img src="gallery/bcn-tram.gif" alt="Two red cabins approach the open steel tower above Port Vell"></picture></a>

Follow the two red cabins between Miramar and Barceloneta. At **14:05
CEST on 21 June 2026** they converge above the water beside Torre de
Jaume I. The cabins pass through the station without taking passengers.
At the eastern end, look through the crossed steel braces for the lift.
On a winter evening the tram has stopped, but the restaurant's upper
windows light up and the lift serves the dining floor.

<a href="BARCELONA-METRO.md#bcn-tram-closed"><img src="gallery/bcn-tram-closed.webp" alt="The same cables and tower without passing cars on Christmas Day"></a>

The same camera at **12:02:59 CET on 25 December** shows the empty
crossing. Both cars stay at the end stations for the Christmas closure.

## Watch the crossing

From a prepared Barcelona directory, make a native printable ASCII frame.

```sh
./projector --barcelona-view 1782043503200 922000 -1584000 16500
```

| View | UTC ms | East mm | North mm | Zoom × 1000 |
|---|---:|---:|---:|---:|
| Both spans at 1.88× | 1782043504000 | 850000 | -1650000 | 1880 |
| Miramar platform | 1782043200000 | 211000 | -1776000 | 32000 |
| Sant Sebastià lift rising | 1782043230000 | 1515000 | -1513000 | 24800 |
| Two cars at Jaume I | 1782043504000 | 914000 | -1580000 | 22500 |
| Same crossing on Christmas Day | 1798196579000 | 922000 | -1584000 | 16500 |
| Dinner service on 30 December | 1798659000000 | 1515000 | -1513000 | 24800 |

For four seconds of the approach, use the command's camera from
`1782043502000` in 100 ms increments for 40 frames. A 120 × 54 character
crop starts at (980, 643) and measures 600 × 378 pixels.

## What sets the motion

The [operator's timetable](https://www.telefericodebarcelona.com/es/horarios/)
sets the local opening and closing times. The cars remain at opposite
ends on 25 December. The shared clock handles CET and CEST.

| Dates | Barcelona time |
|---|---|
| 31 October – end of February | 11:00–17:30 |
| 1 March – 31 May and 12 September – 30 October | 10:30–19:00 |
| 1 June – 11 September | 10:30–20:00 |

The [operator's FAQ](https://www.telefericodebarcelona.com/en/faq/)
gives about eight minutes per ride and confirms lift access at Sant
Sebastià and no public stop at Jaume I. [Barcelona Tourism](https://www.barcelonaturisme.com/English/_3Ngb8YjSpL3dyMHMweZ-RX9ybLT8A1Dqv8Eua1t-0fJLWTR84z5OBwNiCdVrSLuAbzjNCFeAS7WhRNiCLveIv-rbaVrUR-f-ffYQlCBFKAhl5CRGDQfBjrsm0pqredBb)
lists ten-minute service and possible weather interruptions.
[Altamar](https://altamarbarcelona.com/en/about/) gives its position at
75 m and daily dinner hours of 19:00–23:00.

The [simulation](../src/bcntram.blood) allows 70 seconds for boarding,
480 seconds of travel and 50 seconds to exit. Both cabins accelerate and
brake over 16 seconds. The lift makes four round trips per cycle, including
an ascent before departure and a descent after arrival. This is a model
of the timetable published on 30 December 2026. It has no live dispatch,
actual lift records, weather shutdowns or historical service exceptions.

## Geometry and checks

[OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
supply the [carrier alignment](https://www.openstreetmap.org/way/935146158)
and outlines of [Jaume I](https://www.openstreetmap.org/way/646563774) and
[Sant Sebastià](https://www.openstreetmap.org/way/126760606), sampled at
2026-12-30 10:52:53 UTC. The two horizontal spans measure 645.75 and
653.25 m in the Barcelona grid. They agree within a metre with the
[operator's 1,300 m specification](https://www.telefericodebarcelona.com/historia-y-datos-tecnicos/).
The same source gives the station elevations of 57, 101 and 70 m, the
107 and 78.4 m towers, twin 19-person cabins and 4.8 m/s maximum speed.
A [port history](https://envisitadecortesia.com/2026/01/15/memories-del-port-el-transbordador-aeri-del-port/)
places Jaume I's two galleries at 45 and 85 m. The [cabins](https://www.bahnbilder.de/bild/spanien~seil-und-bergbahnen~hafenseilbahn-barcelona/1320294/der-torre-sant-sebasti224-markiert-die.html)
use twelve-sided red bodies. Car dimensions, transverse spacing, cable
sag, bracing sections and light levels are estimates. Only the generic
tower prisms 128303 and 131110 are replaced in both building passes.

Run `blood test --release --guard -k 'Barcelona aerial'` for the five
clock, route, lift, visibility and shadow checks. Native Mac trials matched
BCN2 and BCN3 on the three tower and crossing views, including all 40
approach crops. A seek out and back returned identical pixels. At Sant
Sebastià, average night luminance in the changed pixels fell from 86.9
to 38.0 on a 0–255 scale. Adjacent samples averaged 36.5. The former
office block had filled the open shaft with glowing windows. The
Sagrada Família control remained unchanged by day, dusk and night.

Farther up the coast, [El Rengle in Mataró](BARCELONA-RENGLE.md)
has separate hours for the market hall and the outdoor produce stalls.
