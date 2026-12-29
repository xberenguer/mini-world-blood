# Los Angeles to Las Vegas by road

This optional return runs **426,161.76 m** in UTM zone 11N. It starts
on N Broadway just north of W 1st Street and ends on W Flamingo Road
approaching Las Vegas Boulevard. It has its own [survey](../../tools/terrain/i15_return.ql)
and [reader](../../src/i15return.blood). The [outbound drive](I15ROUTE.md)
uses different ramps, streets and carriageways. Near Cajon Pass the two
mapped roads separate by more than 800 m.

## Use the return

Load `i15-return.bin` separately and call `i15_return_valid(data)` once.
`i15_return_count(data)`, `i15_return_length(data)`,
`i15_return_point(data, index)` and `i15_return_sample(data, metres)` use
the same units and `I15Pin` type as I15B. Supply `i15drive.blood` and
`tripaxes.blood` for the shared primitives, and `i15return.blood` and
`returnaxes.blood` for this direction. The 64-byte I15N header and the
2,127 twelve-byte records use the I15B little-endian layout. The high
three bits of a distance identify the outgoing stage. Positions and
distances are encoded in centimetres, with no claim of centimetre survey
accuracy. A seek clamps to either end. The unit tangent always points in
the direction of travel.

| Stage | First index | Metre | Movement |
| ---: | ---: | ---: | --- |
| 0 | 0 | 0.00 | N Broadway north, right on W Aliso, then E Aliso |
| 1 | 48 | 763.80 | Entrance for US 101 south |
| 2 | 63 | 1,000.06 | US 101 south, exit 1D at 2,022.16 m onto the San Bernardino Freeway |
| 3 | 119 | 4,111.20 | I-10 east |
| 4 | 798 | 66,447.67 | Exit 58A to I-15 north at Ontario |
| 5 | 834 | 67,945.96 | I-15 north via Devore, Cajon Pass, Victorville, Barstow, Baker and Primm |
| 6 | 2081 | 425,119.63 | Exit 38, eastern branch for Flamingo Road |
| 7 | 2113 | 425,680.60 | W Flamingo Road east |
| End | 2126 | 426,161.76 | Hold before Las Vegas Boulevard |

The start is at 385063.76 E, 3768824.95 N, the end at 664407.13 E,
3998205.56 N. Keep each direction's clock and traffic separate. A return
driver bypasses the southbound California inspection booths. The outbound surrounding-street
survey removes the southbound and westbound mainline segments. A return scene needs its own carriageway exclusion
and the opposite lanes restored. With 512 m tiles, 32 m station sampling
and a 2,139 m search radius, the return visits 6,988 road-survey tiles.
45 lie outside the outbound 7,020, giving 7,065 in the union.

## Curation and checks

The road and crossing data contain © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
Retain that credit and make the derived numerical database available
under ODbL when distributing it. The query fixes December 29, 2026 at
09:35:05 UTC. The first list of 644 way IDs is in driving order.
Each junction must have the same node ID and the same coordinates on
both ways. All 639 one-way sections run forward. Five sections of
N Broadway are bidirectional. The right lane of way 186076371 permits
the turn onto 1050959596 at node 122909086. All eight restriction
relations touching the route were checked, including restrictions
spanning several ways. The build rejects a disconnected join, reversed
link, wrong passenger access or altered survey.

* Ways 858902623 through 1360448095 take the US 101 entrance. The
  [Caltrans 2024 US 101 exit list, page 21](https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/exit/202412-calnexus-us-101-a11y.pdf#page=21)
  confirms 1D for the I-10 branch. Its way 120374579 carries a historic
  US 99 reference and an explicit I-10 east destination.
* [Caltrans I-10 exit list, page 4](https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/exit/calnexus-i-10-03-2020-a11y.pdf#page=4)
  identifies 58A for Barstow and Las Vegas. Ways 156927268, 35104915
  and 35104914 form the connector. The passenger path stays on I-15
  through 35741501 and 437693825 at Devore. A preliminary Census trace
  followed the parallel truck bypass here.
* Ways 14282644 and 1001706460 lead to 1436311006 for Flamingo east.
  They identify exit 38. The [NDOT interchange study](https://www.dot.nv.gov/home/showpublisheddocument/19920/637695475375970000#page=28)
  describes the northbound approach from Tropicana.

The simulation starts 12 m beyond crossing 3698056031 and stops 8 m
before signal 13060798868. It rounds the Broadway right turn with an
8 m setback and a quadratic curve, and nine smaller bends with at most
6 m of setback. A stage change inside a bend uses its midpoint. Three
straight segments longer than 5 km gain a midpoint. The resulting
polyline has no self-crossings. Its largest change in bearing is 12.71°.
These choices describe a drive along the mapped road axes. Individual
lane centres, lane changes, waits and live restrictions are unsurveyed.

### Lanes, timing and overhead roads

The [profile generator](../../tools/terrain/i15_return_profile.py) lists
every selected upper way and its bridge identifier. `return_lane_count(s)`
uses 46 outgoing lane runs. It keeps mapped ramp and local transitions,
using five lanes across both directions at Broadway's short untagged
way 405180171. On stages 3 and 5 the grouping minimizes mismatched
length with an 800 m penalty per extra run. Some auxiliary lanes remain.
The three continuous two-lane sections of I-15 north cover metres
183616.46–288232.09, 315786.20–322794.09 and 356873.68–365190.38.

Mapped speed context in mph is 25 on Aliso, 55 on US 101, 65 from
I-10 through the early I-15 mainline, 70 from 77,624.88 m, 65 from
405,447.66 m and 35 on W Flamingo. The exit ramp has a 35 mph advisory.
The entrance, spur and Ontario connector lack a full speed profile.
Forward or shared traffic signal nodes occur at 119.09, 264.57, 398.65,
517.65, 645.65, 746.71, 425,556.02 and 425,956.13 m before the terminal
approach. These are mapped points, with no observed phase or queue data.

`RETURN_SPANS` contains 86 selected road decks. For each one, intersect
the packed road axis and mapped upper way. Require a higher layer and a
bridge or viaduct tag. Find the upper tangent using points up to 5 m
on either side. For a divided road on one structure use the mean
station and aligned mean tangent. At 67,217.69 m and 67,269.56 m
two layer-3 ramps cross the layer-2 Ontario connector. At Devore the
car passes **above** ways 437693824 and 123904440. Both are checked and
excluded from the overhead list.

Deck widths use field 052 from the [FHWA National Bridge Inventory via
USDOT/BTS](https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0),
June 20, 2025. Match by facility, route and crossing, since inventory
reference points can fall elsewhere on a long structure. There are 84
distinct NBI records. Soto and Marengo share 53 0133. The remade
Tropicana main deck uses the same 54 m estimate as the outbound
survey. Each redraw reaches at least 24 m along the deck and covers
the skew of the crossing, nominal 3.66 m lanes and 4 m at the verge.
This is a selection of overhead roads, without deck heights or a
complete inventory of pedestrian bridges or railways.

## Rebuild and test

Use Python 3.12, pyproj 3.8, NumPy 2.3 and Shapely 2.2. Run from the
repository root with an empty scratch directory outside Git. No network
access is needed by Blood or by the numerical builders.

```sh
d=$(mktemp -d)
prep=tools/terrain
osm=https://overpass-api.de/api/interpreter
nbi=https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0/query
curl -fsSL -A 'MiniWorldBlood/1.0 (+https://github.com/xberenguer/mini-world-blood)' \
  --data-urlencode "data@$prep/i15_return.ql" "$osm" -o "$d/osm.json"
curl -fsSL --data-urlencode "where=$(python3 "$prep/i15_return_profile.py" --nbi-query)" \
  --data 'returnGeometry=false&outFields=STRUCTURE_NUMBER_008,DECK_WIDTH_MT_052,FACILITY_CARRIED_007,FEATURES_DESC_006A&f=json' \
  "$nbi" -o "$d/decks.json"
python3 "$prep/i15_return.py" "$d/osm.json" "$d/i15-return.bin" --csv "$d/i15-return.csv"
python3 "$prep/i15_return_profile.py" "$d/osm.json" "$d/decks.json" > "$d/returnaxes.blood"
cmp "$d/returnaxes.blood" src/returnaxes.blood
python3 "$prep/check_i15_return.py" "$d/osm.json" "$d/decks.json"
tools/check_i15_return.sh "$d/i15-return.bin"
blood test --engine native --release --guard -k "I-15 return" -k "I-15 drive"
```

The pack is 25,588 bytes, CRC32C `c63c51e2`, SHA-256
`bf4fc5c39a4e35ded75446a3869057083ddb85ada461d170ef7b6009b472e832`.
Two separate source queries produced identical binary, CSV and profile
files. The Blood probe checks both ends, all 2,127 knots, every chord
midpoint, 426,161 one-metre steps, eight heading controls and the skew
clearance at each overhead. The survey checker also exercises eight
invalid inputs, including via-node and via-way prohibitions.

### Independent registration

The [Caltrans postmile network](https://data.ca.gov/@caltrans/state-highway-network-postmiles)
and [NDOT Statewide Routes](https://services1.arcgis.com/9Y4hSlLf13E9S0Eo/ArcGIS/rest/services/StatewideRoutes/FeatureServer/0)
provide independent directional controls. Query the following services
and sample the mapped mainlines every 5 m, starting at each interval's
first metre and omitting its end. Use the nearest projected segment
in the specified direction. The Primm split at 363,891.80 m is where
the two survey distances agree within 0.03 m. Keep the I-10 spur
`LA.010.S.R` and exclude `LA.010S..R`. Omit city streets and connector
ramps. These figures measure agreement between maps.

| Mainline | Interval in m | Samples | Median m | p95 m | Largest m |
| --- | --- | ---: | ---: | ---: | ---: |
| US 101 south | 1000.06–2022.16 | 205 | 1.42 | 3.68 | 4.54 |
| I-10 east and spur | 2431.45–66447.67 | 12,804 | 3.46 | 10.28 | 14.86 |
| I-15 north in California | 67945.96–363891.80 | 59,190 | 1.67 | 5.45 | 14.30 |
| I-15 north in Nevada | 363891.80–425119.63 | 12,246 | 2.65 | 7.43 | 15.15 |

```sh
ca=https://caltrans-gis.dot.ca.gov/arcgis/rest/services/CHhighway/SHN_Postmiles/FeatureServer/0/query
nv=https://services1.arcgis.com/9Y4hSlLf13E9S0Eo/ArcGIS/rest/services/StatewideRoutes/FeatureServer/0/query
curl -fsSL --get \
  --data-urlencode "where=(PMRouteID LIKE 'LA.101%' AND Direction='SB') OR ((PMRouteID LIKE 'LA.010%' OR PMRouteID LIKE 'SBD010%') AND Direction='EB') OR (PMRouteID LIKE 'SBD015%' AND Direction='NB')" \
  --data 'outFields=PMRouteID,Direction&returnGeometry=true&outSR=32611&f=json' \
  "$ca" -o "$d/caltrans.json"
curl -fsSL --get --data-urlencode "where=RouteID='1CL' AND ToDate IS NULL" \
  --data 'outFields=RouteID,RouteNameFull&returnGeometry=true&outSR=32611&f=json' \
  "$nv" -o "$d/ndot.json"
python3 "$prep/check_i15_return.py" "$d/osm.json" "$d/decks.json" \
  --states "$d/caltrans.json" "$d/ndot.json"
```

The state and NBI services can change. Recheck the relevant location
and inputs if an offset exceeds 16 m or a published width changes.
