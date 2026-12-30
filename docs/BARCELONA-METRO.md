# Barcelona beyond the municipal boundary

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

## Handoff

The first expanded native build passed 57 guarded checks and rendered 15
printable cameras including Mataró, Sabadell, Terrassa, Granollers, El Prat,
Camp Nou, the former western boundary and Moll Adossat. Verify the same
frames in the Linux and browser builds with moving traffic and sun changes.
Keep the geographic downloads and attribution separate from the source.
