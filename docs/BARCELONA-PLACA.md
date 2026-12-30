# Plaça de Catalunya

<a href="BARCELONA-METRO.md#bcn-placa"><img src="gallery/bcn-placa.webp" alt="A pair of blue basins at the end of the square after dark"></a>

At midday, look for two people walking towards the wind rose from the south. The pigeons beside their path lift in two groups, settle on either side and drift back. After dusk in December, the twin fountains light up on the opposite side of the square.

## Replay

Use `--barcelona-view` with the four arguments below and the local `barcelona.bin`. These are UTC milliseconds, east and north in millimetres and zoom in thousandths. Each row is a direct camera position. In a replay, let the first two run for six seconds.

| View | Arguments |
|---|---|
| Flock and approaching pair at 13:48:20 CET on 31 December 2026 | `1798721300000 8320 -20700 32000` |
| Holiday lighting just before 17:30 that day | `1798734599500 -46520 31690 26000` |
| Whole square, both basins lit | `1798740000000 3000 0 5500` |
| Fountain maintenance on 30 April 2026 | `1777551300000 -29950 44800 15400` |
| Both pumps off after New Year’s Eve | `1798765200000 -29950 44800 15400` |

## Survey and interpretation

Positions use the [Volta](https://github.com/jcllobet/volta/tree/d78d07af602aa2295417fef90162f32a3bea2702) origin at 41.387° N, 2.17° E and the same linear metre grid as the Barcelona pack. Each edge and foot samples the local terrain. The compact geometry is derived from [© OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright), Overpass base 30 December 2026 at 11:04 UTC. To check it, query ways in `41.3855,2.1682,41.3883,2.1719`, subtract the origin and multiply longitude by 83,641 and latitude by 111,061.

* [West basin](https://www.openstreetmap.org/way/305707371) and [east basin](https://www.openstreetmap.org/way/305707372) have fitted centres at (−46.52, 31.69) and (−14.42, 56.86) m. Least-squares ellipse fits give outer radii near 9.9 m. The 0.5 m rims enclose smaller rings 128230180 and 128230181. The jets share one schedule, with separate ground heights.
* The centre and its enclosing walk follow [532893860](https://www.openstreetmap.org/way/532893860) and [882021142](https://www.openstreetmap.org/way/882021142). The fitted major axes measure 61.1 and 66.7 m. [Betevé](https://beteve.cat/basics/arxiu-barcelona-coloms-rigat-corte-ingles-29-escultures-placa-catalunya/) describes the wind rose and pigeons. The radial paving uses an original geometric interpretation. Colours, slab sizes and border widths are approximate.
* Walking bounds follow 882021151, 882021153, 882021158 and 1419962245. Garden paths follow 1170468802–805, with the southern approach on 1170417189. Beds use simplified outlines around 128230179, 128229498, 1023360407–411 and 1130740478. The three east pools and rear apron use 128346421–423 and 128346439. The separate [Macià reflecting pool](https://www.openstreetmap.org/way/128230183) remains still. No sculptures or image assets are reproduced.

## When to look

The [City Council timetable](https://guia.barcelona.cat/en/detall/horari-de-les-fonts-bessones-de-placa-catalunya_99400384020.html) gives daily operation from noon until 22:00 in April–October and 21:00 in winter. For the [2026–27 light festival](https://www.barcelona.cat/nadal/ca/barcelona-sillumina-nadal/llum-i-aigua), 26 November through 6 January, lamps come on at 17:30. Pumps and lights run to 01:00, extended to 02:00 on Friday and Saturday nights and on 24, 25 and 31 December and 5 January. The previous evening determines the midnight carry. Future festivals need new dates.

[3Cat](https://www.3cat.cat/3catinfo/barcelona-reobre-les-primeres-fonts-ornamentals-aturades-des-del-2022-per-la-sequera/noticia/3347257/) dates the return after drought to 9 April 2025. The reported shutdown month was November 2022. The model conservatively uses its first day. The second dry interval runs from the [30 April 2026 works announcement](https://www.barcelona.cat/bcasa/ca/noticies/renovacio-de-les-fonts-bessones-de-placa-de-catalunya-1628960) to the [3 July reopening report](https://www.barcelona.cat/infobarcelona/en/twin-fountains-in-placa-catalunya-operational-again_1652868.html). Those are publication boundaries. Other replays apply the ordinary timetable without assuming a live pump feed.

[ARA’s account of the hydraulic upgrade](https://www.ara.cat/societat/fonts-bessones-placa-catalunya-espectacle_1_2847328.html) describes four central jets within a ring of forty oscillating nozzles. Each basin uses that arrangement. Spray height, pressure changes and fades are simulated. The cool blue and violet palette draws on [holiday views of the square](https://www.elperiodico.com/es/fotos/barcelona/barcelona-estrena-luces-navidad-12899401). No recorded lighting sequence is used. The eastern cascade shows its stepped basins only because independent operating hours remain unverified.

The daylight flock uses [Cornell’s rock pigeon dimensions](https://www.allaboutbirds.org/guide/Rock_pigeon/id). The size of the group, its flight and the visitor paths are deterministic examples. The ordinary crossing and flock are held back throughout the [19–30 December 2026 festival](https://ajuntament.barcelona.cat/dretsidiversitat/ca/detail/la-placa-de-nadal-2026_99400661706). Festival stages, crowd totals and unscheduled closures remain outside this scene.

## Checks

Run `blood test --release --guard -k 'Barcelona Plaça'`. Five guards cover winter midnight carry, summer and closure dates, clear flight paths, occlusion, printable ASCII and time reversal. The 93-second position sweep sampled every 50 ms kept the flock at least 2.1 m inside the mapped central oval. The ten pedestrian paths clear the recorded garden and water polygons by at least 1.48 m. Modeled behaviour uses Barcelona civil time and sunlight. Rain and live occupancy inputs are unavailable here.
