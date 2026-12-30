# Taxiways at Los Angeles International

Watch the green and blue lines resolve into individual lights. On a closer
pass, look for amber lights alternating across a runway hold, yellow
pavement guides and turning aircraft. The [runway replay](LAX.md) uses
the same public LA files, UTC clock and printable ASCII conversion.

| View | East and north in metres | Zoom | Look for |
| --- | --- | ---: | --- |
| Evening overview | −15417, −12240 | 0.435 | Two runway pairs and the lit routes around the terminals |
| North pair | −16691, −11390 | 4.1 | Curved exits, green and amber leads |
| South apron | −15519, −12654 | 2.1 | Blue edge lights and guides continuing into aprons |
| South holds | −14800, −12610 | 8.6 | Alternating amber guards and white runway markings |
| Storm replay | −16030, −13060 | 6.8 | Reversed traffic approaching from the Pacific |

```sh
./la --la-view 1798514508000 -15417000 -12240000 435
./la --la-view 1798514508000 -16691000 -11390000 4100
./la --la-view 1798514508000 -15519000 -12654000 2100
./la --la-view 1798514508000 -14800000 -12610000 8600
./la --la-view 1798514508625 -14800000 -12610000 8600
./la --la-weather 1707099661000 -16030000 -13060000 6800
```

## Geometry and movement

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The [dated survey](lax.osmql) covers the airport at 2026-12-30 01:50:36 UTC.
The [builder](lax_taxiways.py) projects 373 taxiway ways and 15 taxilane
ways into the [LA runway coordinates](LAX.md#geometry). Together these
contain 4,867 points and 70,075 m of mapped lines including branches.
A 0.24 m simplification and quarter-metre rounding preserve the curves.
Each way starts with an independent move. Crossing an apron boundary
changes the pavement treatment while retaining the guide. The 24 mapped
aprons keep their own surface.

The [FAA airport diagram](https://aeronav.faa.gov/d-tpp/2613/00237AD.PDF)
and mapped geometry locate seven exits. The assigned turn, aircraft
and speed are simulated. The [February reports](LAX.md#february-4-2024-storm)
identify approaches. This replay uses the newer ground survey.

| Arrival | Exit | OpenStreetMap way |
| --- | --- | --- |
| 24R | V or Y for heavier jets | 1301373037 or 4341143 |
| 25L | H7 or H9 for heavier jets | 666192242 or 139991795 |
| 06R | L | 1301373039 |
| 07L | B5 | 727108658 |
| 07R | H1 | 249350514 |

Each turn joins the runway tangent on the intersection pavement. Blood
interpolates 17 samples spaced by travel distance, following the tangent
at about 12 m/s. The aircraft switches to taxi lighting when its tail
clears the runway pavement. It fades over the last 42 m of the sampled
route and disappears 92 m to the side of its original runway axis. No
crossing clearance, taxi to a gate or live ATC instruction is implied.

## What the lights represent

[LAWA's August 2025 visibility plan](https://www.lawa.org/media/16143#page=10),
section 2-1-2 and appendix 1, identifies the centerline circuits. The
model follows H, K, L, N and Y, plus B east of B6 or west of J, E east
of E12 and D between Y and D10. It includes the E6, R, E7, E8 and B1
entrances and rapid exits on 24R and 25L. Wide intersections use the
shorter illuminated stretch. The [airfield handbook](https://www.lawa.org/media/16087#page=7)
and [FAA guidance](https://www.faa.gov/air_traffic/publications/atpubs/AIM_html/chap2_section_1.html)
guide the colors. Fixture positions, individual bulb counts and brightness
are estimates.

* 1,151 green and 65 amber lights sample the centerlines at intervals up
  to 15.24 m before removing overlaps. Amber alternates near the runway.
  The 745 blue lights approximate exposed edges on named taxiways without
  modeled centerline lighting. Long straights use up to 60.96 m spacing.
  The builder removes points inside intersection pavement or too near
  other lights. Runway paint, lights and closure symbols take priority.
* The [FAA installation guide](https://www.faa.gov/documentLibrary/media/Advisory_Circular/150-5340-30J.pdf),
  sections 2.5.3 and 4.4 and table 4-1, informs the spacing. A 75 ft
  pavement width based on [LAWA's airport planning](https://www.lawa.org/media/18057#page=13)
  stands in for missing individual widths. Curved fillets, shoulders,
  materials and bridge elevations remain approximate.
* The survey contains 61 runway, 17 ILS and 17 intermediate
  [holding marks](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap2_section_3.html)
  with an orientation. Clipping them to the represented pavement yields
  122 segments. The model omits two untyped ways and 201 isolated nodes
  as independent marks. Runway holds have 720 inset lamp positions and
  136 elevated pair locations with clear edges. The pairs alternate at
  48 flashes per minute per lamp, a modeled rate informed by the
  [FAA L-804 evaluation](https://www.airporttech.tc.faa.gov/Products/Airport-Pavement-Papers-Publications/Airport-Pavement-Detail/ArtMID/3684/ArticleID/2527/Evaluation-of-L-804-Elevated-Runway-Guard-Light-Fixtures).
  The guards stay active by day. LAWA reports no clearance bars or stop bars.

## Reproduce and verify

Use Python 3.12, pyproj 3.8.0 and Shapely 2.2.0 for preparation only.
The [shared reader](lax_osm.py) checks the dated elements. The simulator
needs no additional file, service or Python runtime.

```sh
tmp=$(mktemp -d)
curl --fail --show-error --location --data-urlencode data@tools/terrain/lax.osmql \
  https://overpass-api.de/api/interpreter -o "$tmp/lax.json"
python3 tools/terrain/lax_taxiways.py "$tmp/lax.json"
blood test --release --guard -k 'LA LAX' -k 'KLAS flight lights'
```

The default comparison checks the generated numeric tables byte for byte.
Use `--write` only after reviewing survey changes. Recheck the mapped
exits, holding positions and illuminated routes when either the airport
diagram or the low-visibility plan changes. The tests cover route lengths,
position and speed on turns, clearance of the adjacent strip, runway paint
priority in both traffic directions, ground-light registration at changing
zoom, occlusion and the alternating guard cycle.
