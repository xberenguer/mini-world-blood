# Christmas morning in Port Vell

<a href="BARCELONA-METRO.md#bcn-copa"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/bcn-copa.webp"><img src="gallery/bcn-copa.gif" alt="Swimmers turn around the red buoy in Port Vell"></picture></a>

On 25 December 2026, watch the last heat of the Copa Nadal leave the
Drassanes steps. Follow the swimmers out to the orange buoy. The fastest
are already on their way back to the ladders while others are still heading
out. Look for the alternating arms, short wakes and ripples around the turn.

## Find the swim

With a BCN2 or BCN3 `barcelona.bin`, run this from the prepared map
directory. It renders a native 2560 × 1664 ASCII frame in `barcelona.ppm`.

```sh
./projector --barcelona-view 1798196579000 838000 -1343000 32000
```

| Scene | UTC ms | East mm | North mm | Zoom × 1000 |
|---|---:|---:|---:|---:|
| Open heat near the buoy | 1798195575000 | 839000 | -1342000 | 32000 |
| Noon starts at the blue float | 1798196411800 | 753000 | -1308000 | 32000 |
| Both sides of the course | 1798196502000 | 793000 | -1328000 | 15000 |
| Swim, bridge and launch | 1798196527000 | 880000 | -1330000 | 7000 |
| Popular heat at the turn | 1798196579000 | 838000 | -1343000 | 32000 |

For a four-second loop, use the last camera from `1798196578000` in
100 ms steps for 40 frames. The 120 × 46 character window starts at
pixel (980, 671) and spans 600 × 322 pixels. The event fades out before
12:15 CET and runs only on the date above.

## What was reported

[Club Natació Barcelona](https://www.cnb.cat/copa-nadal/) and the
[city sports office](https://ajuntament.barcelona.cat/oficinaesport/es/noticias/la-copa-nadal-regresa-al-port-de-barcelona-con-su-117-a-edicion-43991)
place the 117th swim at Portal de la Pau beside Rambla de Mar. The
[programme](https://calendarioaguasabiertas.com/travesia/copa-nadal-barcelona-2026)
lists five starts at 15-minute intervals from 11:00 through noon.
[Race-day coverage](https://www.lavanguardia.com/deportes/natacion/20261225/11717012/guillem-pujol-suda-revalidar-titulo-laura-rodriguez-arrasa-copa-nadal.amp.html)
reported 414 participants and 277 popular entries. The
[reported open winning time](https://www.europapress.es/deportes/noticia-guillem-pujol-laura-rodriguez-alargan-dominio-117-copa-nadal-natacion-20261225140510.html)
sets the fastest open swim at 137 seconds.

The [replay](../src/bcncopa.blood) uses 277 modeled swimmers in the last
heat. It divides the remaining 137 in proportion to the first four entry
counts in the club's 24 December programme (28, 50, 45 and 41). This gives
23, 42, 38 and 34 simulated starts. Entries and actual starters can differ.
All timings within heats, paths, strokes, colors, onlookers and temporary
platforms are illustrative. The model uses no individual results or tracks.

## From the steps to the turn

[Local coverage of the course](https://beteve.cat/esports/copa-nadal-2018/)
describes a 100 m swim from the steps, leaving the buoy on the left,
then returning. The nominal race distance is 200 m. The
[harbor survey](BARCELONA-HARBOR.md#measured-geometry) and the
[quay outline](https://www.openstreetmap.org/way/1552128914)
from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
anchor the 37.13 m straight reach at E 745.44, N −1303.48 m. The model
puts the buoy at E 842.19, N −1343.27 m, about 100 m from the middle of
the start float. The exact 2026 buoy and float positions are estimates.
Ten paths fan around the marker and return to a separate float. Wider
turns and steering stretch their modeled lengths to 203–230 m.

## Checks

Run `blood test --release --guard -k 'Barcelona Copa'` for
[time, route and occlusion checks](../src/bcncopatests.blood). Run the
same command with `Barcelona harbor` for the bridge, boats and passengers.

* The camera checks found water at all 30,010 path samples on both
  editions. The closest nominal paths passed 3.33 m from occupied hulls,
  9.88 m from existing pontoons and 29.46 m from the fixed bridge.
  The animated center can drift sideways by up to 0.14 m.
* The 40 native turn crops matched across BCN2 and BCN3. Returning
  from the end of the event reproduced the first full frame exactly.
* December 24 and 26, the last millisecond before the start, 12:15 CET,
  the distant 0.75× view and the Plaça de Catalunya camera matched a
  build without this scene. The dock, turn, course and bridge frames
  changed during the swim.
