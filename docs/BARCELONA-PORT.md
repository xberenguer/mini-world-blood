# Moll Sud • Barcelona

<a href="BARCELONA-METRO.md#bcn-moll"><img src="gallery/bcn-moll.webp" alt="A yellow gantry reaches from the quay over a ship at Moll Sud"></a>

Watch the gold gantry south of Port Vell at **E −163.356, N −4204.181,
6–10×**, with the clock at **2026-06-21 10:00 UTC**. The trolley lifts
a box, crosses the ship's rail and leaves it on the apron. A straddle
carrier waits until the spreader clears, then takes the box around a
21 m radius turn to an open row. Recenter at **E −182.233, N −4185.955**,
15×, two minutes into the scene to see the turn.

The carrier puts that box down, picks up a waiting load and reverses.
A different deck row receives the export. As the empty hook rises clear,
it travels to the next import row. Each vessel has four marked loads,
five working positions within one hatch and two yard pockets. The same
color follows each box through deck, spreader, hardstand, vehicle and
rack. The two other working boxes on deck stay aboard throughout each
exchange. The full restow sequence takes twenty 7½-minute cycles, or
two hours, and scrubs in either direction. A second handling station at **E 5.608, N −3891.835**
runs 137 seconds out of phase. Try 21:00 UTC for work lights and
**E −98.072, N −3848.830**, 0.84×, for both quay faces.

## Where the measurements end

* [APM Terminals Barcelona](https://www2.apmterminals.com/en/barcelona/about/our-terminal)
  lists fourteen quay cranes, automated truck gates and on-dock rail. The
  scene uses twelve picks along the 1,159.2 m main face and two on the
  352.1 m end face, as visible in the 2025 orthophoto. These are mobile
  gantries. Their actual positions can change every shift.
* The operator describes [three new gantries and a straddle carrier in
  March 2025](https://akamai.apmterminals.com/en/barcelona/practical-information/news/2025/250331-apm-terminals-barcelona-welcomes-3-new-triple-e-sts-cranes).
  Its [equipment specification](https://www2.apmterminals.com/en/barcelona/practical-information/news/2025/250207-apm-terminals-barcelona-upgrades-with-five-new-sts-triple-e-cranes)
  gives 66 m outreach and 56 m under the spreader. The model assigns
  three of the blue machines that reach. Individual equipment classes,
  raised booms, service lighting and structural proportions are estimates.
  The [two delivered December 23, 2026](https://www2.apmterminals.com/en/barcelona/practical-information/news/2026/261223-APM-Terminals-Barcelona-welcomes-two-new-STS-cranes-as-modernisation-progresses)
  have no verified positions in this survey.
* Two anonymous, stationary 300 m and 280 m hulls, the two short cargo
  cycles, stack heights, colors and occupancy are illustrative. There
  is no ship tracking, operator manifest or inferred cargo volume.
  This pass covers ten seaward banks, two ship-to-yard exchanges and
  the truck entrance. Intermodal handling and other terminals remain
  separate work. The southern end of BEST extends beyond the city survey.
* The [dated OpenStreetMap survey](https://www.openstreetmap.org/way/618624031)
  fixes the terminal boundary and six crane rails. The long portal uses
  the same 30 m frame as LA with bogies centered on the mapped rails
  about 30.7 m apart. The shorter quay uses a narrow frame for its
  roughly 16 m gauge. A 512 m cell audit on the original BCN1 showed no
  public street within the main 395 m strip. The nearest building in that
  strip starts 374 m inland, beyond the 369 m east-end bank.
  © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0.
* Map derived from the 2025 Orthophoto of Catalonia of the
  [Institut Cartogràfic i Geològic de Catalunya](https://www.icgc.cat/en/Geoinformation-and-Maps/Online-services-Geoservices/WMS-Orthoimages/WMS-Territorial-Orthophoto)
  (ICGC), used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Along-rail centers and approximate seaward bank limits were measured
  in this survey. Positions can be off by several metres due to elevation
  and parallax. The renderer uses numerical measurements only.

## The eight inbound lanes

At **E −696, N −4068**, 8–10×, use **2026-06-22 09:59:54 UTC**.
Look for a blue load and a second tractor braking behind it. The approach
continues under the existing elevated roof and through the one-way merge
to the roundabout. Each short cab steers around a kingpin. Some skeletal
trailers arrive empty.

The [operator's hours](https://akamai.apmterminals.com/es/barcelona/practical-information/operating-hours)
give ship operations around the clock on 362 days. The
[Port de Barcelona](https://sac.portdebarcelona.cat/es/faqs/cuales-son-los-horarios-de-las-terminales-de-contenedores/)
identifies January 1, May 1 and December 25 as exceptions. Each gang
finishes at an empty-spreader rest immediately before closure, leaves
both boxes grounded and resumes at the same point after local midnight.
Obstruction lights remain on. Truck access runs from Monday 06:00 until
Saturday 02:00 in Barcelona local time, with sparse simulated bookings
in the optional Saturday 08:00–14:00 window. Opening times other than
this routine, including exceptional closures and individual requests,
are unavailable.

[OSM 1021642206](https://www.openstreetmap.org/way/1021642206)
through 1021642213 are the eight mapped one-way approaches. All cross
the roof of BCN1 feature 131518, 4.1 m above the road. A 3.99 m loaded
trailer passes below. The nearest packed through-traffic line is 79 m
away. Truck timing, loads, island details and lane paint are illustrative.
The model follows the one-way signs through the merge and shared exit.
It tapers at the limits of the measured section and does not assign
trucks to specific ships or extrapolate an off-site driveway.

## Verification

Run these commands from the repository with an external scratch directory.
The survey helper prints the exact Overpass and WMS requests without making
a network connection. The operator's 2025 imagery is optional for checking
the local response. Retain downloaded files outside Git.

```sh
python3 -B tools/bcn_port_survey.py
lab=$(mktemp -d)
python3 -B tools/bcn_port_survey.py | sed -n '1p' > "$lab/port.osmql"
curl -fsSL -A 'mini-world-blood/1 (+https://github.com/xberenguer/mini-world-blood)' \
  --data-urlencode "data@$lab/port.osmql" https://overpass-api.de/api/interpreter \
  -o "$lab/port.json"
python3 -B tools/bcn_port_survey.py "$lab/port.json"
python3 -B tools/bcn_port_gate.py > "$lab/gate.osmql"
curl -fsSL -A 'mini-world-blood/1 (+https://github.com/xberenguer/mini-world-blood)' \
  --data-urlencode "data@$lab/gate.osmql" https://overpass-api.de/api/interpreter \
  -o "$lab/gate.json"
python3 -B tools/bcn_port_gate.py "$lab/gate.json" --check
blood test --release --guard -k 'Barcelona port'
```

The helper verifies the seven geometry records for 2026-12-30 10:52:53 UTC
and reprojects fourteen numerical picks from the fixed WMS extent. Pass
`--ortho /path/to/local-response.jpg` to check the original WMS digest.
The Blood tests check deck and rail alignment, minimum clearance, occupancy,
continuous load positions every 25 ms, reversible time, depth clipping,
animated frames and printable ASCII at eight zoom levels from 0.25× to 32×.
At 25 ms spacing the two-hour sweep tests 360,000 steps per ship,
including every load, empty hook and swap between jobs. It also checks
that each destination is empty and supported by a four-tier stack.
The gate tool checks all eight lane directions and the shared exit against
the original numerical survey. Blood tests also sweep the heaviest gate
cycle every 50 ms for cab and trailer clearance. The terminal shares
the BCN1 sea-level datum. Cache `bcn_port_ground` directly after the
streets and draw `bcn_port` after the moving water, passing Barcelona
civil time before the UTC timestamp. Ship meshes stay in the cached base.

## Moll Adossat and the passenger ships

<a href="BARCELONA-METRO.md#bcn-adossat"><img src="gallery/bcn-adossat.webp" alt="Passenger ships alongside Moll Adossat"></a>

Set the clock to June 21, 2026 at 10:00 UTC (Barcelona noon). Try the
following metric cameras. At 21:00 UTC the carts have returned to their
bays and the ships have their deck lights on.

| View | East (m) | North (m) | Zoom |
| --- | ---: | ---: | ---: |
| Port Vell, Moll Sud and Moll Adossat | 280 | −3020 | 0.46× |
| Passenger ships across from the container terminal | 348 | −3855 | 1.45× |
| Terminal E and the two boarding bridges | 302 | −3994 | 3.2× |
| Pilot launch in transit | 229.64 | −3815.37 | 12× |
| Terminal E baggage cart | 303.88 | −3999.95 | 12× |

The 1,881 m face uses the [mapped quay](https://www.openstreetmap.org/way/4791315)
and six building outlines from © OpenStreetMap contributors, ODbL 1.0,
on December 30, 2026 at 10:52:53 UTC. The fixed 2025
[ICGC orthophoto](https://www.icgc.cat/en/Geoinformation-and-Maps/Online-services-Geoservices/WMS-Orthoimages/WMS-Territorial-Orthophoto)
(CC BY 4.0) places two ships alongside. The apparent bow-to-stern
distances along the quay are about 290 m at D and 345 m at E. Parallax
limits precision on high decks. Beams, superstructures, balconies,
roof layouts, colors, lights and parking occupancy are illustrative.
Neither ship generates a wake at berth. There is no live arrivals feed.

The [port facilities guide, pages 18–19](https://www.portdebarcelona.cat/sites/default/files/content/file/2025/02/19/98/bcf.pdf#page=18)
documents passenger and luggage handling. Small groups pass over the
boarding bridges while carts load at rest, circle the service area and
unload at the other bay. The two-minute circuits and local 07:00–20:00
window at E and 08:00–21:00 at D are examples. The
[November 2026 closure of C](https://www.portdebarcelona.cat/en/communication/news/port-barcelona-takes-steps-reorganise-cruise-terminals-adossat-wharf)
leaves a historical shell here. C has no boarding activity.

[Barcelona Pilots](https://www.barcelonapilots.es/spa/corporacion.php)
operate around the clock. A modeled 13.5 m launch passes a small craft's
wake in the survey at 4.85 knots, below the
[inner port limit](https://www.boe.es/buscar/doc.php?id=BOE-A-2023-6719).
The craft's identity and route are unknown. A 20-minute circuit keeps
the entire hull in mapped water. Its smallest clearance to a dry BCN1
cell is 14.99 m after accounting for hull dimensions and cell size.

### Recheck the quay and the water

Keep source files outside Git. The helper prints the pinned Overpass query
and the ICGC request separately. Reuse the lab directory and BCN1 file
from the city build.

```sh
python3 -B tools/bcn_port_adossat.py > "$lab/requests"
head -n 1 "$lab/requests" > "$lab/adossat.osmql"
curl -fsSL -A 'mini-world-blood/1 (+https://github.com/xberenguer/mini-world-blood)' \
  --data-urlencode "data@$lab/adossat.osmql" https://overpass-api.de/api/interpreter \
  -o "$lab/adossat.json"
curl -fsSL "$(tail -n 1 "$lab/requests")" -o "$lab/adossat.jpg"
python3 -B tools/bcn_port_adossat.py "$lab/adossat.json" \
  --ortho "$lab/adossat.jpg" --city "$lab/barcelona.bin"
blood test --release --guard -k 'Barcelona port'
```

The launch test follows 24,000 successive 50 ms steps through both
turns and the wrap. Cart checks cover both directions, load changes and
overnight parking. The port uses the original two draw calls. While
drawing this layer, skip exactly the six corresponding generic shapes
using `bcn_port_replaces(gid,v)` for walls and shadows. The matching
ground pass reaches the 0.116× whole-city cache. Preserve the generic
buildings when the port is disabled or the camera is unsupported.

## Torre de Control and the pilot pier

At **E −427, N −5151**, 8.5×, look from the ship traffic tower across
the access road to the four pilot launches. Try June 21, 2026
at 10:00 and 21:00 UTC. The weathering steel shaft rises to an illuminated
control room. The scanner turns above it. The four yellow craft shift
gently against their moorings and stay clear of both pier fingers. The
launch underway along Moll Adossat is a separate model.

* The [2008 Port report](https://opendatapre.portdebarcelona.cat/dataset/f1ec923a-0843-4579-9435-0a2601c25b73/resource/05b4dee0-3850-4e99-8b9b-2fab7a200945/download/portbcn-memoriaestadistica-2008-english.pdf#page=79)
  gives the 45 m tower height. The [architect's description](https://www.martiaviles.com/projectes/torre-control-port/torre-control-port.html)
  guides the cladding and [local history](https://envisitadecortesia.com/2026/04/09/memories-del-port-torre-de-control-del-port/)
  describes an approximate 10° rake. The [port authority](https://www.portdebarcelona.cat/es/comunicacion/noticias/el-port-de-barcelona-incorpora-un-nuevo-sistema-de-radares-para-mejorar-la)
  confirms the radar. The exact rake direction, glazing, mast details,
  2.7-second scan and night intensity are illustrative.
* The [tower](https://www.openstreetmap.org/way/1022350928),
  [annex](https://www.openstreetmap.org/way/1022350929),
  [pilot station](https://www.openstreetmap.org/way/1022350930) and
  [pier](https://www.openstreetmap.org/way/1022350931) share the dated
  OpenStreetMap and ICGC surveys and credits above. The four orthophoto
  lengths range from 11.2 m to 11.8 m. One centre moves 0.15 m offshore
  to allow for fenders. Beam, motion and mooring lines are modeled.
  The adjoining launch station retains its generic roof.
* Repeat the preceding survey commands with `bcn_port_tower.py` in
  place of `bcn_port_adossat.py` and `tower` as the file stem. The
  helper verifies five mapped ways and the existing city buildings.
  The tower replaces three old building parts and the annex replaces
  one, through the same camera guard. The test samples every 50 ms
  for a full repeat of the two mooring periods, including reverse seek,
  and renders from the 0.116× city cache to 32×.
