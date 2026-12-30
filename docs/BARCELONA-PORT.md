# Moll Sud • Barcelona

Watch the gold gantry south of Port Vell at **E −163.356, N −4204.181,
6–10×**, with the clock at **2026-06-21 10:00 UTC**. The trolley lifts
a box, crosses the ship's rail and leaves it on the apron. A straddle
carrier waits until the spreader clears, then takes the box around a
21 m radius turn to an open row. Recenter at **E −182.233, N −4185.955**,
15×, two minutes into the scene to see the turn.

The carrier puts that box down, picks up the other one and reverses.
The same cargo color stays with each load across deck, spreader,
hardstand, vehicle and rack. Every six minutes they exchange places.
The two-cycle sequence repeats after twelve minutes and scrubs in
either direction. A second handling station at **E 5.608, N −3891.835**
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
  The first pass covers ten seaward banks and the ship-to-yard exchange.
  Inland trucks, intermodal handling and other terminals remain separate
  work. The southern end of BEST extends beyond the current city survey.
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
blood test --release --guard -k 'Barcelona port'
```

The helper verifies the seven geometry records for 2026-12-30 10:52:53 UTC
and reprojects fourteen numerical picks from the fixed WMS extent. Pass
`--ortho /path/to/local-response.jpg` to check the original WMS digest.
The Blood tests check deck and rail alignment, minimum clearance, occupancy,
continuous load positions every 25 ms, reversible time, depth clipping,
animated frames and printable ASCII at eight zoom levels from 0.25× to 32×.
The terminal footprint shares the BCN1 sea-level datum. Cache
`bcn_port_ground` directly after the streets and draw `bcn_port` after
the moving water. The ship meshes remain in the cached base.
