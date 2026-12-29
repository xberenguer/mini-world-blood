# Bridges across both carriageways

[The crossing survey](../../src/tripbridgesurvey.blood) joins 40
structures across the [outbound](I15PROFILE.md) and [return](I15RETURN.md)
alignments. It replaces 29 partial deck redraws and adds 11 verified
crossings. The other 37 outbound redraws keep their original extents
and order. None of the stored road or route files change.

At Baker, [SR 127](https://www.openstreetmap.org/way/25507109) runs
above the freeways at 142,279.20 m on I15B and 284,285.21 m on I15N.
The mapped upper way is about 86 m long. The supported road on NBI
structure 54 0610 is 74.1 m long, with an 8.5 m roadway and 10.4 m
overall width. One drawing spans both freeways.

## Which crossings qualify

* © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/),
  December 29, 2026 at 09:35:05 UTC. The [generator](../../tools/terrain/i15_crossings.py)
  checks the return survey's upper ways against 38 separate motorway
  ways in the other direction. Each upper axis must cross both mapped
  motorways at a higher layer and intersect the actual I15B path.
* FHWA and USDOT/BTS [National Bridge Inventory](https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0),
  June 20, 2025. Use [item 49](https://www.fhwa.dot.gov/BRIDGE/mtguide.pdf#page=39)
  for the supported length between backwalls, 51 and 52 for roadway
  and deck width and 28A for lanes. The joint positions are inferred
  by centring that length on the upper way. The mapped length must
  agree within 20 m. The fit allows at most 1.7 m deviation from the
  chord, with both approaches checked against the road grid. Divided
  upper axes share a centre where they describe the same structure.
  Split, sharply bending or poorly aligned spans are left out.
* [Census Bureau 2026 TIGER/Line](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html)
  provides the visible approach traces through TRS1. The deck ends
  join them with 14 m tapered approaches. The generator identifies
  one contiguous chain across the deck and 11 m beyond each end.
  A 3 m overlap keeps the road connected. It rejects an ambiguous fork,
  a gap over 20 cm, an offset over 8 m or a change of road type between
  a ramp and a street. No freeway segment is cut. Of 245 affected
  records, 165 lie inside and 80 retain one exterior portion. For example
  Palmdale's diverging ramp 138849 stays visible.
* The simulation draws a fascia, shoulders, joints and approximate lane
  markings. Lane widths, paint patterns, visual depth and approach tapers
  are modeled. The renderer does not claim survey accuracy for heights,
  striping or exact abutment positions.

## Draw order and verification

The [bridge pass](../../src/tripbridges.blood) is paired with the
[optional oncoming layer](OPPOSING.md). Only enable both parts with
a validated I15N and TRS1. In the secondary road loop, draw the usual
band unless the optional layer calls `trip_bridge_band(mut g,i,a,b,style,scale,across)`
and receives true. That helper handles the surviving exterior portion
or the entire omission. After the traffic and before the buildings,
call `trip_route_decks(mut g,route,north,v,s,day)`. With no return,
draw all the original secondary roads and 66 original deck patches.

Regenerate the table using the existing [return query](I15RETURN.md#rebuild-and-test)
saved as `$d/osm.json`, the original two files at `$MAPS` and an
outside scratch directory `$d`. The generator uses NumPy, Shapely
and pyproj. The runtime is shared Blood with no network calls.

```sh
prep=tools/terrain
osm=https://overpass-api.de/api/interpreter
nbi=https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0/query
python3 "$prep/i15_crossings.py" --query > "$d/lower.ql"
curl -fsSL -A 'MiniWorldBlood/1.0 (+https://github.com/xberenguer/mini-world-blood)' \
  --data-urlencode "data@$d/lower.ql" "$osm" -o "$d/lower.json"
curl -fsSL --data-urlencode "where=$(python3 "$prep/i15_return_profile.py" --nbi-query)" \
  --data 'returnGeometry=false&outFields=STRUCTURE_NUMBER_008,STRUCTURE_LEN_MT_049,DECK_WIDTH_MT_052,ROADWAY_WIDTH_MT_051,TRAFFIC_LANES_ON_028A,MAIN_UNIT_SPANS_045&f=json' \
  "$nbi" -o "$d/lengths.json"
python3 "$prep/i15_crossings.py" "$d/osm.json" "$d/lower.json" "$d/lengths.json" \
  "$MAPS/i15-route.bin" "$MAPS/i15-streets.bin" | cmp - src/tripbridgesurvey.blood
blood test --engine native --release --guard -k 'Trip crossings' -k 'Trip opposing'
```

For a visual check use start `1781902800000` and
`--drive-at 1781902800000 142279200 7000`. Repeat at Cajon SR 138
near 325,270 m and Hacienda near 3,256 m. At each of the 40 stored
outbound positions, compare 1.5×, 7× and 14× with and without the
return survey. In the native integration check, removing I15N matched
the prior RGB field and ASCII keys at all 120 poses.
