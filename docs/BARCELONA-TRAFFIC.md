# Barcelona street traffic

<a href="BARCELONA-METRO.md#bcn-traffic"><img src="gallery/bcn-traffic.webp" alt="Traffic in the light at the junction on Passeig de Joan de Borbó"></a>

Watch the right-hand lanes of Passeig de Joan de Borbó in Barceloneta. A
motorcycle and a car meet near Carrer de Pepe Rubianes at midday. By night,
look for a black-and-yellow taxi with a pale roof sign and two headlamps.
[Barcelona City Council](https://www.barcelona.cat/mobilitat/en/means-of-transport/taxi)
and the [Metropolitan Taxi Institute](https://opendata.amb.cat/documents-compartits/taxi/avisos/Formacio_picmi_taxistes.pdf)
document the taxi colors. The city also describes the local use of
[motorcycles and mopeds](https://www.barcelona.cat/mobilitat/en/means-of-transport/motorcycle).

## Replay on 30 December 2026

| Camera | East, north in metres | Zoom | UTC milliseconds |
| --- | --- | ---: | ---: |
| Plaça de Catalunya near Pelai, taxi | +8.78, −138.44 | 32× | 1798628516000 |
| Joan de Borbó, motorcycle | +1515.20, −1003.50 | 32× | 1798628516000 |
| Same crossing at dusk | +1515.20, −1003.50 | 32× | 1798646216000 |
| Same crossing at night | +1515.20, −1003.50 | 32× | 1798653476000 |
| Night pass, 40 frames 150 ms apart | +1515.20, −1003.50 | 17× | 1798653474150 |

## What drives the vehicles

The [pinned Volta survey](https://github.com/jcllobet/volta/tree/d78d07af602aa2295417fef90162f32a3bea2702/public/data)
supplies street vertices, shared junctions, direction, speeds, layer and
signal positions. It also supplies the building rings, curb lines and point
obstacles. See the [map notes](https://github.com/jcllobet/volta/blob/d78d07af602aa2295417fef90162f32a3bea2702/docs/MAP.md)
and [OpenStreetMap contributor credit](https://www.openstreetmap.org/copyright).

The packer follows connections between exact graph nodes, preferring a
similar heading, street rank and name. It reserves a corridor for
[bus 24](BARCELONA-TRANSIT.md), screens the vehicle envelope against
obstructions, and rejects sharp turns, single-link remnants, pedestrian
streets, underpasses and bridges. Of the original 28,144 links, only
suitable stretches carry this traffic. A trip can pass many intersections
without changing position or identity at a tile boundary.

The resulting **1,301 directed routes** cover 766.44 km, including 36.52 km
on selected waterfront corridors. Opposite directions count separately.
The longest continuous trip is 5.13 km. The lane offsets, paths through
junctions, vehicle mix, demand and waits are estimates. There is no live
detector feed, observed signal cycle, or assertion that the entire city is
drivable.

* A one-minute repeating departure plan separates conflicting movements.
  Each route has up to five departure slots. The Barcelona hour determines
  the probability of dispatch at the start of a trip. Colors and vehicle
  class vary per departure. Local streets use a modeled 12% taxi and 20%
  motorcycle share. The rank-zero through routes use cars.
* Acceleration, braking, held brake lamps and departure are driven by the
  same time profile. The planner sets 1,420 holds of 6–14 seconds on
  sampled signal approaches. All vehicles on a route share its profile.
  The phase assignments do not represent city traffic-light programming.
* The simulation fades only the first and last 2.75 seconds of each trip.
  Reversing time evaluates the same path directly. Far lights distribute
  coverage across four samples and blend into the resolved vehicle. All
  layers share the terrain, depth test and final printable ASCII pass.

## Build and validation

The offline `tools/bcn_traffic.py` entry point `traffic(data_dir)` reads
the checked local `public/data` survey. NumPy handles motion profiles and
Pillow provides temporary half-metre binary clearance masks. Neither masks
nor map files are checked in. The packer checks the street SHA-256 and
requires the exact output digest. The BCT1 section occupies 380,364 bytes
between the offsets at BCN1 header bytes 44 and 48. It contains 42,990
timed knots. A repeated build matched with NumPy 2.3.5 and Pillow 13.0.0.

On 30 December 2026 the release guard passed all three vehicle tests,
including a synthetic stop, a turn, reverse seeking, truncated input,
occlusion, lamps and ASCII projection from 0.25× to 32×. Run
`blood test --release --guard -k "Barcelona vehicles"` to repeat those
checks without external data. Additional offline checks used the packed
survey and an independent spatial index. To check all scheduled vehicle
poses on a local city pack, run
`python3 tools/bcn_traffic_check.py /path/to/barcelona.bin --step-ms 50`.
It uses NumPy, takes a few seconds and reads only the header and traffic
section. An extracted BCT1 section works as well.

* The final center paths cleared the mapped building polygons at vehicle
  height by at least 1.91 m, curb lines by 1.54 m and the bus axis by
  4.60 m. The one-way direction agreed with the headings of all 5,179
  one-way signal records on street ranks zero through five.
* A 50 ms sweep enabled every departure over the full 60-second repeat.
  No pair of 4.5 × 1.88 m oriented envelopes intersected in 6,651,448
  sampled poses. This is a sampled regression check.
* The 40-frame crossing replay passed the native glyph check on all
  612,480 decoded cells. Returning to the same view reproduced identical
  bytes. At Joan de Borbó, compare 860 × 630 crops with and without these
  vehicles. The daytime, dusk and night changes in mean luma on a 0–255
  scale were +0.10, −0.07 and +0.04 at 32× and all under 0.01 at 2×.
  The largest standard deviation change was 0.17. The largest increase
  in pixels with channel spread over 128 was 0.20 percentage points.
* Around Plaça Catalunya, 120-step averages for traffic alone ranged from
  0.048 to 1.158 ms on the test Mac over eight zooms, day and night. At
  0.25× the night pass evaluated about 4,819 on-screen vehicles. These
  timings exclude terrain, ASCII fitting and desktop presentation.
