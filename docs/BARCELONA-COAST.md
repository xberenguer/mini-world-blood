# Barcelona coast and terrain

<a href="BARCELONA-METRO.md#bcn-bogatell"><img src="gallery/bcn-bogatell.webp" alt="A line of white surf meets the shore at Bogatell beach"></a>

Nine beaches share seven stretches of open shore. At Bogatell, watch a wave
thin over wet sand, then move east to the stone and concrete arms at Mar Bella.
Inland ponds and port basins stay outside this surf pass. The guard shelters
follow mapped footprints. Their heights, the individual stones and the swash
are models. No live wave measurement, swimming flag or staffing status is shown.

## Replays

Use a prepared BCN1 survey in the current directory. The arguments after UTC
milliseconds are east and north in millimetres and zoom in thousandths. The
output is a 2560 by 1664 printable ASCII frame in `barcelona.ppm`.

```sh
./projector --barcelona-view 1783771200000 3118000 749000 12000
./projector --barcelona-view 1783771201700 3118000 749000 12000
```

| View | UTC ms | East | North | Zoom |
|---|---:|---:|---:|---:|
| Bogatell at dusk | 1798647600000 | 3118000 | 749000 | 12000 |
| Bogatell at night | 1798669200000 | 3118000 | 749000 | 12000 |
| Lifeguard shelter | 1783771200000 | 3073000 | 777000 | 32000 |
| Paired breakwaters | 1783771200000 | 2980000 | 436000 | 14000 |
| Mar Bella | 1783771200000 | 3448000 | 873000 | 10000 |

## Measurement and limits

* [Volta geographic export](https://github.com/jcllobet/volta/tree/d78d07af602aa2295417fef90162f32a3bea2702/public/data)
  supplies the ICGC-derived terrain, wooded sites and 593 ground cells. The
  [ICGC](https://www.icgc.cat/en) 5 m terrain and woodland measurements are
  credited under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  The export adjusts grades at roads, the coast and some landmarks.
* The [2024 ICGC land cover](https://www.icgc.cat/en/Geoinformation-and-Maps/Maps/Land-cover-map-Catalonia)
  differentiates the rest of the 8 m grid. Tree cover measures occupancy of
  5 m sites. Only mapped forest gaps use the mean of their observed class.
  The 1,953 by 2,209 grid starts at E −10,240 m, N +9,472 m from Plaça de
  Catalunya. Elevation is in 1/64 m units. Slopes use a 16 m baseline that
  shortens at water and the edge of coverage.
* Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The importer
  uses the cell polygons for ground support and the renderer uses simplified
  beach edges for the waterline. A second OSM survey at 2026-12-30 10:52:53 UTC
  identifies 18 onshore lifeguard towers and eight breakwater or groyne
  outlines. [The way IDs](../src/bcncoastlines.blood) separate towers from
  lifeguard bases and exclude submerged structures. Two untagged breakwater
  materials are inferred.
* [Barcelona City Council](https://www.barcelona.cat/en/what-to-do-in-bcn/bathing-and-beaches/bogatell-beach)
  locates the breakwaters at either end of Bogatell. A
  [2021 view of the Bogatell shelter](https://www.20minutos.es/noticia/5159355/0/los-socorristas-las-playas-barcelona-iniciaran-viernes-una-huelga-indefinida/)
  informed the white roof, orange panels and metal stair. All scene geometry
  and lighting are drawn in Blood.

## Rebuild checks

With NumPy and Pillow installed, put the numeric export in `DIR/public/data`.
Fetch the classified grid once. Subsequent tests work offline.

```sh
python3 tools/bcn_terrain.py --fetch-cover DIR/terrain/icgc-2024.png
BCN_DATA=DIR/public/data python3 tools/test_bcn_terrain.py -v
blood test -k 'Barcelona coast'
```

The 2026-12-30 native checks passed nine terrain tests and three coast guards.
At 8×, two frames 2.5 seconds apart showed movement at all nine beaches.
With only the coast pass enabled, matching port, inland sand and pond controls
were byte-identical to the prior renderer. Seven repeat renders at fixed UTC
were identical. At Bogatell 12×, 120 animated passes averaged 0.51 ms on the
test Mac. This measures the surf layer alone, excluding display presentation.
