# Barcelona beyond the municipal boundary

Open [Barcelona.html](https://github.com/xberenguer/mini-world-blood/releases/download/barcelona-daylight-20261231/Barcelona.html)
for a place menu or [Earth.html](https://github.com/xberenguer/mini-world-blood/releases/download/barcelona-daylight-20261231/Earth.html)
for a continuous zoom into the city. Each download works on its own in
a desktop browser. Drag to move and scroll to zoom. Try the B-23 beyond
Camp Nou, then follow the coast northeast to Mataró.

For the offline link, save `Earth.html` beside `Barcelona.html`. Choose
**Info → Open this view in Earth.html (same folder)** to carry the camera
and time to the globe. Earth rounds altitude to whole metres. Earlier
downloads with **See this location on Earth** open the public website.

<a href="BARCELONA-METRO.md#bcn-diagonal"><img src="gallery/bcn-diagonal.webp" alt="Ramps next to housing and a wooded hillside at the western end of Diagonal"></a>

The [metropolitan survey](#metropolitan-rectangle) spans 53.248 × 46.080 km.
Its rectangle reaches parts of 99 municipalities. It includes 1,434,127
building parts, 169,782 street records and 603,860 tree and lamp positions.
The wider [Catalonia survey](BARCELONA-REGION.md) carries the hills and
coastline beyond the urban grid.

## In the viewer

Each row is a camera. Append its fragment to the local Barcelona.html
address, reload and press Play. The pictures use the same printable
characters as the viewer, cropped on whole cells.

The cable cars and El Rengle need a viewer built with those scenes.
The original BCN3 survey works unchanged. An older viewer opens the
same locations without the new activity.

| Place | Camera |
| --- | --- |
| <a name="bcn-city-full"></a>City overview | `#view=1782036000000,-2200000,540000,295` |
| <a name="bcn-diagonal"></a>West Diagonal | `#view=1782036000000,-6030000,-270000,1500` |
| <a name="bcn-esplugues"></a>[Esplugues](BARCELONA-WEST.md) | `#view=1782036000000,-7000000,-430000,1950` |
| <a name="bcn-mataro"></a>[Mataró](BARCELONA-BUILDINGS.md) | `#view=1782053700000,22671000,17202000,2200` |
| <a name="bcn-rengle"></a>[El Rengle in the morning](BARCELONA-RENGLE.md) | `#view=1798623000000,23157000,17015000,16500` |
| <a name="bcn-rengle-evening"></a>[El Rengle after sunset](BARCELONA-RENGLE.md) | `#view=1798651200000,23157000,17015000,16500` |
| <a name="bcn-range"></a>[Collserola foothills](BARCELONA-REGION.md) | `#view=1782036000000,-3500000,6050000,250` |
| <a name="bcn-motorway"></a>[C-58 traffic](BARCELONA-ARTERIALS.md) | `#view=1798716316639,-5929000,14306000,9600` |
| <a name="bcn-traffic"></a>[Barceloneta after dark](BARCELONA-TRAFFIC.md) | `#view=1798653474150,1515200,-1003500,17000` |
| <a name="bcn-transit"></a>[TMB 24](BARCELONA-TRANSIT.md) | `#view=1798628516000,-96280,60720,32000` |
| <a name="bcn-el-prat"></a>[El Prat T1](BARCELONA-AIRPORT.md) | `#view=1782036000000,-7180000,-10600000,1520` |
| <a name="bcn-sagrada"></a>[Sagrada Família](BARCELONA-SAGRADA.md) | `#view=1798740000000,411300,1891600,3050` |
| <a name="bcn-placa"></a>[Plaça de Catalunya](BARCELONA-PLACA.md) | `#view=1798740000000,3000,0,5500` |
| <a name="bcn-bogatell"></a>[Bogatell beach](BARCELONA-COAST.md) | `#view=1783771200000,3118000,749000,12000` |
| <a name="bcn-rambla"></a>[Rambla de Mar](BARCELONA-HARBOR.md) | `#view=1783771217500,921000,-1327000,10000` |
| <a name="bcn-tram"></a>[Port Vell cable cars](BARCELONA-TRAM.md) | `#view=1782043502000,922000,-1584000,16500` |
| <a name="bcn-tram-closed"></a>[Christmas closure](BARCELONA-TRAM.md) | `#view=1798196579000,922000,-1584000,16500` |
| <a name="bcn-moll"></a>[Moll Sud](BARCELONA-PORT.md) | `#view=1782036000000,-163356,-4204181,9600` |
| <a name="bcn-adossat"></a>[Moll Adossat](BARCELONA-PORT.md) | `#view=1782036000000,348000,-3855000,1450` |
| <a name="bcn-copa"></a>[Copa Nadal](BARCELONA-COPA.md) | `#view=1798196578000,838000,-1343000,32000` |

## Earlier editions

The [western blocks](BARCELONA-WEST.md), [Port Vell](BARCELONA-HARBOR.md)
and [street traffic](BARCELONA-TRAFFIC.md) share the original metre grid.
At the western end of Diagonal, E −6,030 and N −270, the first release
runs out of streets at the B-23 interchange. The second edition carries
the ramps and adjoining blocks through Esplugues. Its terrain uses the
original 8 m observations. The entire rectangle measures 15.616 × 17.664 km.

## Rebuild BCN2

Work outside the checkout in a folder named DIR. Create barcelona.bin
with the original converter, follow the western blocks instructions, and
prepare the numeric port and bus files with tools/bcn_fetch.py. The street
extract is the 29 December 2026 Geofabrik [Catalonia
survey](https://download.geofabrik.de/europe/spain/cataluna/cataluna-261229.osm.pbf).
Save the named file under DIR/metro. Keep [OpenStreetMap attribution](https://www.openstreetmap.org/copyright)
with it. Map data © OpenStreetMap contributors, ODbL 1.0. Adapted databases
are released under the same licence.

```sh
python3 tools/bcn_roads.py DIR
python3 tools/bcn_expansion.py DIR DIR/b2/barcelona.bin
```

Use an empty DIR/b2 folder. The commands expect Python 3.12, NumPy,
Pillow, pyosmium and Shapely 2. This produces the
52,085,669-byte BCN2 intermediate survey. The first 64 bytes register its tile directory,
land, bus, street traffic and harbor. The native reader retains its
separate registered BCN1 decoder. Never concatenate two different surveys.

The converter preserves the original streets and clips adjoining roads
to the uncovered area using the real Volta outline. It quantizes geometry
to decimetres only once, keeps bridges in a separate paint pass, and
excludes underground ways. Unknown carriageway widths use the number
of lanes and class. Unknown tree and lamp finishes use a display palette.
A road line in the extended region only represents measured geometry.
The directed traffic replay has its own 1,301 verified city itineraries.

BCN2 adds 219,093 building parts, 27,721 linear records, 80,610 tree points
and 21,608 lamp positions. The original 131,672 building parts and bus
replay remain registered. The new release also connects the container and
cruise piers, control tower, marina, square and El Prat activity to Earth.
Moving cranes, passengers, boats, aircraft and vehicles are simulations.

## Metropolitan rectangle

The [municipal building pass](BARCELONA-BUILDINGS.md) uses the Spanish
cadastre surrounding Volta. Prepare those inputs in the same working
directory. Keep both the source and generated files outside Git.

```sh
mkdir DIR/b3
python3 tools/bcn_metro_land.py DIR/metro/icgc --fetch
python3 tools/bcn_expansion.py DIR DIR/b3/barcelona.bin --metro
```

BCN3 covers 53.248 × 46.080 km. East runs from −20,480 to +32,768 m and
north from −15,360 to +30,720 m. Each city uses the same metre and
isometric axes. In Earth the 128 m Catalonia survey remains behind this
layer and fills the outer transition. Local files from the BCN1 and BCN2
releases retain their own extents when opened with the native program.

The converter samples the ICGC 5 m elevation tiles and 2024 land cover
at 8 m spacing using Volta's geographic transform. It validates all 792
source tiles together. Exterior records use 1/32 m height units, a land
material and class-average canopy density estimated from the measured
overlap. Height storage precision does not imply survey accuracy. The old
terrain is authoritative inside its rectangle. Along the border a 128 m
band corrects the local height mismatch, retaining raw relief beyond it.

The new survey adds 1,083,362 building parts, 113,917 street records,
63,018 trees and 19,946 lamps. Some outlying towns supply very few
individual trees or lights. A tall building can include several records.
Unknown surfaces, measured floor counts converted to heights, atmospheric
light and vehicle assignments should be treated as estimates.

## Zoom timings

The renderer now draws opaque roofs and walls first. Where those
buildings cover the ground, it can skip the terrain calculation. The
extra depth buffer uses 2.03 MiB. During the 30 December 2026 Mac test,
buildings covered about 74% of the Mataró view and 1% of the hill view.

| Median renderer time in ms, before → after | Day | Dusk | Night |
| --- | ---: | ---: | ---: |
| Mataró | 161.9 → 88.9 | 100.3 → 56.0 | 103.7 → 54.5 |
| Inner Barcelona | 114.1 → 81.7 | 93.0 → 59.0 | 92.0 → 58.5 |
| Hills | 150.5 → 127.1 | 124.9 → 122.6 | 159.0 → 168.6 |

The night result in the hills varied under load. Paired changes were
+0.5% in one run and −1.9% on repeat, too small to show a reliable gain.
Holding the camera steady took a median 1.53 ms over 45 frames. Moving
the camera still takes longer than the 16.7 ms budget for 60 fps.

To repeat the 17-step paths in BCN3, use E/N in metres at (23157, 17015),
(−2254, 740) and (−15500, 15175). Start at 1.25×, then use 2, 3.25, 6.5,
9, 12.5, 18, 24 and 32× and reverse without repeating 32×. At each step
add half the zoom value in metres to the starting easting. Hold north
fixed. The three UTC times in milliseconds were `1798623000000`,
`1798648300000` and `1798661400000`.

The comparison alternated draw order in one native Blood build
(`--opt 1 --lto off`) before adding the two new scenes. Every terrain,
depth, surface and final pixel comparison matched in 91 BCN1, 91 BCN2
and 255 BCN3 frames and a repeat of the BCN3 run. The timings exclude
file loading, display and gesture handling.

## Barcelona on the continuous desktop globe

During a drag or pinch, the desktop keeps the nearest valid scenery
and prepares the next view off the display thread. Reproject only
where the source contains the requested ground. Outside the available
area the preview samples that part of Earth again. Keep vehicles, the
Port Vell cable car, the Mataró stalls and aircraft on the display clock.
When the camera stops, the matching full scene replaces the preview.

At the regional boundary, compare the same Earth approach in daylight
and at night. The blend broadens across both survey axes from 65,536 m
through 131,072 m altitude. The regional weight falls to zero at
600,000 m. The airport continues to supply aircraft while the city
is faint, then transfers the same activity to the city at full strength.
Check the 24,000 m El Prat views and scrub back through the transition.

For the paired frame checks, use the city and regional surveys with
the standard Earth file. Keep the optional two-minute relief out of
this comparison. It changes the underlying Earth pixels. Test that
version separately at the same cameras.

## Verification and next steps

The [daylight update](https://github.com/xberenguer/mini-world-blood/releases/tag/barcelona-daylight-20261231)
adjusts daytime foliage and reuses shadows at a stationary camera. The
paired offline viewers include the same Barcelona survey. The updated
renderer matched 55 city views and 56 Earth views in the Linux and web
checks. The Earth download also includes worldwide relief, the 200 m
Mojave survey and 96 archived weather observations.

The [December 30 package](https://github.com/xberenguer/mini-world-blood/releases/tag/barcelona-harbor-20261230)
ships the BCN3 survey and its credits separately for native use. Extract
`barcelona-survey.zip` into a clean directory outside the repository.
To reproduce the stills and animations, run these from the checkout.

```sh
tools/gallery.sh render --barcelona "$SURVEY" "$NEW_OUTPUT"
tools/gallery.sh check --barcelona
```

The first metro release passed 203 guarded tests on each of macOS and Linux. The two
native builds, staged browser viewers and standalone HTML downloads agreed
on 49 Barcelona frames and 50 Earth frames. Chromium also exercised motion,
resizing, time changes and reopening. The [C-58](BARCELONA-ARTERIALS.md)
and [holiday swim](BARCELONA-COPA.md) use simulated movements.

After adding the cable cars and the market, the same 15 cameras reproduced
all 17 previous files byte for byte. The two new four-second loops each
have 40 distinct frames. The two posters and two matched stills bring the
total to 23 files. The gallery check verified 1,087,440 printable cells.

The cable car and market build passed 289 guarded tests on each of
macOS and Linux. All 55 city and 56 Earth frames agreed across native
builds and the offline viewers. We checked the Earth link at 22 locations
and scales, including the limits. In Chromium with the network disabled,
the link opened the paired file at 182 m over both Port Vell and El Rengle
and kept the exact replay time. Both viewers also passed pan, zoom,
animation, clock, resize and restart checks.

Remaining work includes measuring redraw time on slower hardware, improving
sparse tree and lamp coverage with new records and checking more approaches
to the outer boundary. Keep release data and credit notices together.
