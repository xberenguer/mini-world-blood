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
python3 tools/bcn_expansion.py DIR DIR/extended/barcelona.bin
```

Use an empty DIR/extended folder. The commands expect Python 3.12, NumPy,
Pillow, pyosmium and Shapely 2. The page and native viewer read the same
52,085,669-byte survey. The first 64 bytes register its tile directory,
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

## Handoff

The first integrated Mac run passed 57 guarded checks and 13 printable
views, including the B-23, L'Hospitalet, Moll Adossat and control tower.
Repeat at the old boundary and at night, verify animated worker frames and
publish the numeric package separately. The next concentric pass is
the full Barcelona metropolitan rectangle through Sabadell and Mataró.
