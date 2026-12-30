# Sagrada Família at six

<a href="BARCELONA-METRO.md#bcn-sagrada"><img src="gallery/bcn-sagrada.webp" alt="The lit crossing of the Sagrada Família between two shaded parks"></a>

Watch the twelve-pointed star to the left of the crossing. In December
the façade lights come on at 18:00 Barcelona time. As the stone warms,
the four winged lanterns and central cross stand out against the park.
The cross spans both axes of the nave. At 32× the louvers in the nearer
bell towers and the glass at the end of the cross are individually visible.

## Replay

Use the public BCN1 map and the Barcelona clock on 31 December 2026.
The command accepts UTC milliseconds, east and north in local millimetres
and zoom in thousandths. For example, the full block after dark is

```sh
./projector --barcelona-view 1798740000000 411300 1891600 3050
```

| View | UTC ms | East (m) | North (m) | Zoom |
| --- | ---: | ---: | ---: | ---: |
| Both parks and the church | 1798711200000 | 411.30 | 1891.60 | 3.05× |
| Full height at dusk | 1798733400000 | 409.55 | 1889.80 | 12× |
| Six lanterns at switch-on | 1798736399500 | 461.30 | 1944.90 | 9.55× |
| Passion entrance | 1798740000000 | 351.00 | 1828.00 | 32× |
| Cross after lights out | 1798755300000 | 479.00 | 1960.50 | 32× |

The switch-on view fits a 120 × 60 cell crop at column 196, row 88.
Use 60 frames at 100 ms intervals. The first half-second and last
half-second are holds. The five-second exposure change is simulated.

## Measurements and limits

The [Volta survey revision](https://github.com/jcllobet/volta/tree/d78d07af602aa2295417fef90162f32a3bea2702)
locates the block on the Plaça de Catalunya metre grid. In cell
`0_-4`, cadastre identifiers 131186–131192 describe a 26 m mass and six
small fragments. Blood substitutes the landmark at that site in the
shadow and building passes. The crossing is E 363.80 m, N 1842.44 m.
The central [tower](https://www.openstreetmap.org/way/359084982),
[western bell tower](https://www.openstreetmap.org/way/1207779428)
and [apse](https://www.openstreetmap.org/way/1207779418) anchors use
[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL, queried 30 December 2026 at 10:36 UTC. ICGC terrain, CC BY 4.0,
and Dirección General del Catastro footprints come through the city map.

The [tower booklet](https://sagradafamilia.org/documents/20142/1693659/SF_Booklet_10_20260227_digital_AF.pdf/b2061581-3ab8-b179-44b6-7825004f4162)
and [nave dimensions](https://sagradafamilia.org/documents/20142/1693659/SF_Booklet_09_20260227_digital_AF.pdf/96d648e4-1172-58bd-fa7b-886ebb516b36)
set the 7.5 m module, 12 and 14 belfry ribs, the 85 m bridges and the
43 m western sacristy. The [Passion portico](https://sagradafamilia.org/documents/20142/1000561/Booklet_07.pdf/1d9c8f31-1c73-d9bd-4eee-024a935ecac4#page=3)
has six lower supports and eighteen in the upper gallery. The wing
outlines, colours, apertures and local shading are original approximations.
No replicas of the sculptures, projected shows, borrowed meshes or
textures are included. The four unbuilt Glory towers stay absent.

The [construction record](https://sagradafamilia.org/en/history-of-the-temple)
dates the 138 m Marian tower to 2021. Its [7.5 m star](https://sagradafamilia.org/en/-/l-estel-ja-corona-la-torre-de-la-mare-de-deu)
appears from late November. The 135 m Evangelists are grouped at the
completion of [Luke and Mark](https://sagradafamilia.org/en/-/culminades-les-torres-dels-evangelistes-lluc-i-marc)
in November 2022 and [Matthew and John](https://sagradafamilia.org/en/-/culminen-les-torres-dels-evangelistes-mateu-i-joan)
in September 2023. The central profile holds between [panel reports](https://sagradafamilia.org/en/-/la-torre-de-jesucrist-assoleix-els-135-metres-d-alcaria).
It reaches 142.5 m on 4 December 2024, 162.91 m on 27 October 2025,
shows all [four lateral arms](https://sagradafamilia.org/en/-/instal-lats-els-quatre-bracos-horitzontals-de-la-creu-de-la-torre-de-jesucrist)
from 14 January 2026 and the [full 172.5 m](https://sagradafamilia.org/en/-/una-creu-que-arriba-al-cel-de-barcelona)
from 20 February. Earlier replays show simplified construction stages.
The work-site machinery and individual lifts are omitted.

The [municipal façade hours](https://guia.barcelona.cat/en/detall/horari-d-il-luminacio-del-temple-expiatori-de-la-sagrada-familia_99043094435.html)
change monthly. Separate permit gaps apply to the [star](https://sagradafamilia.org/en/-/l-estel-de-la-torre-de-la-mare-de-deu-s-il-luminara-cada-dia)
and the [Evangelists](https://sagradafamilia.org/en/-/les-torres-dels-evangelistes-s-il-luminaran-cada-dia).
The lighting designer describes the [warm interior and illuminated star](https://www.lichtkunstlicht.com/projects/tower-of-the-virgin-mary-at-sagrada-familia/)
and the [3000 K stone lighting and visual hierarchy](https://www.lichtkunstlicht.com/projects/cross-of-the-jesus-tower-at-sagrada-familia/).
The [inaugural evening](https://sagradafamilia.org/en/-/benediccio-i-inauguracio-de-la-torre-de-jesucrist)
on 10 June 2026 has a separate simulated rise in intensity. Later nights
use the façade hours for the cross as an estimate. No independent
nightly switch log, calibrated lamp output or routine sky beams are assumed.

## Checks

`blood test --release --guard -k 'Barcelona Sagrada'` covers all monthly
switches, permit gaps, construction dates, depth, shadow direction,
printable ASCII and stable post-switch lighting. A Mac BCN1 capture
on 30 December 2026 passed 108 frames across cold views, reversals
and holds plus a 60-frame lamp sequence with 49 distinct frames.

At 12× the changed samples compared to the cadastre block had daytime
luma mean and deviation 145/48 → 142/53. At 19:00 they rose from 41/37
to 64/40 against 33/32 nearby. The difference comes from the scheduled
façades and crowns. The share with a channel spread above 85 was 4.09%
in daylight and 0.11% at night. After shutdown mean luma fell to 21.
The later light adjustment kept matched daylight, dusk and closed-hour
frames identical across nine cameras. In this test build moving 2.5×–32×
median render times before and after were 78/81 ms by day, 107/106 ms
at dusk and 77/78 ms at night. Cached holds took 1.0–1.8 ms. These
measure CPU rendering under load. Display timing requires a separate
platform check.
