# A morning at El Rengle, Mataró

<a href="BARCELONA-METRO.md#bcn-rengle"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/bcn-rengle.webp"><img src="gallery/bcn-rengle.gif" alt="Shoppers move past the tiled market hall and the outdoor produce tables in Plaça Gran"></picture></a>

Watch the aisle beside the striped roof in Plaça Gran. A shopper steps out
of the through lane, waits at a fruit table, then walks away carrying a bag.
The outdoor produce tables fold away after lunch. From Tuesday to Friday
the hall opens again at 17:30, lighting the counter and the paving beneath it.

<a href="BARCELONA-METRO.md#bcn-rengle-evening"><img src="gallery/bcn-rengle-evening.webp" alt="The lit hall after sunset with the outdoor tables cleared away"></a>

Compare the same view at **10:30** and **18:20 CET on 30 December 2026**.
Both pictures link to replay positions in the [camera list](BARCELONA-METRO.md#in-the-viewer).

## Find the market

Use the [BCN3 metropolitan survey](BARCELONA-BUILDINGS.md) and the
Barcelona clock. At 12× the roof, three awnings and aisles are visible.
At 16.5–32× look for the pauses and changes of direction.

```sh
./projector --barcelona-view 1798623000000 23157000 17015000 16500
```

| Replace the first argument with | Local time in 2026 | What to look for |
|---|---|---|
| 1781944200000 | Sat 20 Jun 10:30 CEST | Both aisles, summer produce |
| 1798191000000 | Fri 25 Dec 10:30 CET | Closed holiday |
| 1798363800000 | Sun 27 Dec 10:30 CET | Quiet square |
| 1798524120000 | Tue 29 Dec 07:02 CET | Produce outside, shutters down |
| 1798547520000 | Tue 29 Dec 13:32 CET | Hall shut, produce still on sale |
| 1798549260000 | Tue 29 Dec 14:01 CET | Vendors packing, no buyers |
| 1798623000000 | Wed 30 Dec 10:30 CET | Both aisles, winter produce |
| 1798651200000 | Wed 30 Dec 18:20 CET | Hall alone |
| 1798661400000 | Wed 30 Dec 21:10 CET | Counter lights out |

## Evidence and limits

The [14 December 2026 municipal works notice][works] identifies the
1892–93 building, glazed tiles, cast columns, marble and **five** stalls.
This more recent description takes precedence over eight in the general
[hall listing][hall]. The city expected trading to continue during work
planned from early 2027. No exact work dates or scaffolding are assumed.
[Architectural photographs][photos] informed the arched roof and iron trim.
The Blood geometry and color bands are original approximations.

The 30 December 2026 10:52:53 UTC survey of [Plaça Gran][square] and
[El Rengle][osm] gives a 22.48 × 6.79 m market outline centered at
E 23156.967, N 17015.074 m. Its long axis points east and slightly north
(0.94933, 0.31427). The renderer centers the overhang on the smaller
21.37 × 4.95 m cadastral walls of BCN3 part 1008343. Only this part is
replaced. Eaves at 3.25 m and the 5.53 m crown are estimates. Ground
samples give roughly 4 cm rise per metre toward the northwest.
© [OpenStreetMap contributors][credit], ODbL.

The [hall][hall] opens Tuesday–Saturday 08:00–13:30 and Tuesday–Friday
17:30–20:00. The [outdoor listing][street] and [Article 7][rule] differ
on Mondays and Friday afternoons. The simulation uses the common
Tuesday–Saturday 07:00–14:00 period. January 1, July 27 and December 25
are excluded for street sales and treated as quiet days indoors too.
The 15-minute setup and 20-minute pack are illustrative. The city's
[proposal][plan] gives three outdoor tables as a maximum. Their positions,
[produce colors][produce], service lights and shopping cycles are modeled.
There is no live stall, visitor or weather feed. The next check is to match
[bus timetables][bus] and pedestrian approaches to surveyed stops before
linking passengers or [school days][school] to footfall.

## Native replay checks

Run `blood test --release --guard -k 'Mataro'` for the three timetable,
approach, depth and replay checks. Sampling both lanes every 20 ms for
41.4 s kept walkers inside the pedestrian square with at least 5.1 m
between buyers in a lane.
The sampled stall and hall corners were at least 5.0 m inside the edge and
7.7 m from other buildings. These distances describe this model.

At 22× the changed pixels averaged 116/44/38 luma by day, early evening and
night, against 120/35/32 before and 127/56/55 nearby. At 6× they averaged
117/45/40 against 121/37/35 before. The largest high-chroma share (RGB
spread above 110) was 0.88%. The Sagrada Família control stayed identical.
A 1.25–32× out-and-back and stationary holds passed the printable ASCII
check. Seeking back from night restored the frame. The 120 × 54 cell crop
from (980, 643) at 16.5× retained all 259,200 glyph masks across 40 unique
frames at 100 ms intervals from the Wednesday morning camera.

Before the [terrain optimization](BARCELONA-METRO.md#zoom-timings),
400 isolated draws in a local release build averaged 0.125 ms at
16.5× and 0.248 ms at 32×. Whole-scene moving frames averaged 162/101/99 ms
before and 168/104/103 ms after for those three times. Stationary frames
averaged 1.2–1.4 ms. These are renderer timings on one Mac. The full metro
zoom path still exceeds the 60 fps budget. Display timing, Linux and browser
checks belong to release integration.

[works]: https://www.mataro.cat/ca/actualitat/noticies/2026/nou-impuls-al-centre-amb-obres-al-mercat-de-la-placa-gran-i-l2019inici-dels-treballs-previs-a-transformar-can-cruzate
[hall]: https://www.mataro.cat/ca/temes/comerc-mercats-i-fires/mercats/mercats-fixos/placa-gran
[photos]: https://www.poblesdecatalunya.cat/element.php?e=2730
[square]: https://www.openstreetmap.org/way/35169285
[osm]: https://www.openstreetmap.org/way/111612458
[credit]: https://www.openstreetmap.org/copyright
[street]: https://www.mataro.cat/ca/temes/comerc-mercats-i-fires/mercats/mercats-setmanals/mercats-setmanals
[rule]: https://www.mataro.cat/ca/lajuntament/normativa/ordenances-municipals/ordenanca-municipal-reguladora-dels-mercats-de-marxants-2014/normativa-view/%2B%2Bwidget%2B%2Bform.widgets.file/%40%40download/mercats_marxants_2014.pdf#page=7
[plan]: https://www.mataro.cat/transparencia/normativa-plans-i-programes/memories-i-documents-dels-projectes-normatius-en-curs/mercats_no_sedentaris/aprovacio/2_proposta_ple_aprov_inicial_ordenanca_marxants_unio-signat.pdf#page=7
[produce]: https://www.mataro.cat/sites/collits-a-casa
[bus]: https://mataro.avanzagrupo.com/ca/inicio
[school]: https://www.mataro.cat/ca/temes/educacio/e-obligatoria-3-16-anys/calendari-escolar-2025-2026
