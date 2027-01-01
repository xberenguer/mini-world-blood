# Station approaches for household trips

RFA1 supplies directed approaches at 17 sites. These are dated map observations. **None of the 27 paths establishes a specific accessible dispenser or charge point.** The binding returns geometry and service evidence for planning. It never dispatches a vehicle, claims that a station is open, creates an offer, transfers energy or books a visit.

| City | OSM snapshot UTC | Epoch seconds | Sites | Paths |
| --- | --- | ---: | ---: | ---: |
| 1 · Las Vegas | 2026-12-26 21:21:21 | 1798320081 | 7 | 14 |
| 2 · Los Angeles survey | 2026-12-28 21:21:02 | 1798492862 | 10 | 13 |

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. See the [format writer](../tools/terrain/refuel/routing_format.py) and [source replay check](../tools/terrain/refuel/routing_check.py). Keep the binary, evidence and review files outside the checkout.

## Load once

`motor_routes_read()` opens the optional regular file `routing.bin` with a bounded, no-follow read. `motor_routes_decode(data)` accepts an already supplied byte slice. Keep the immutable `MotorRoutes` beside the admitted survey and share it across queries. A missing or invalid file leaves `motor_routes_ready(r)` false. The existing household simulation can continue.

The accepted edition has 12,552 bytes, 27 records of 128 bytes, 453 vertices of 20 bytes, EPSG 32611, centimetre units and a zero reserved word. The reader validates the header and both the stored and computed CRC32C against `0x6f1bc0b1` before decoding. It rejects the entire table on an invalid identity, access mask, product scope, offset, endpoint, control, stop or collapsed segment. RFA1 stores no per-city dates. Its pinned edition selects the dates and bit dictionaries above. Recheck the source manifest, compiler output, both cities and smoke expectations before admitting a new edition.

## Search the remaining path

```blood
let candidates=motor_route_near(r,f,q,500000)
if candidates.valid {
    for j in 0i32..candidates.n {
        let hit=candidates.items[j.to_u64()]
        let path=motor_route_at(r,hit.path)
        let target=motor_route_vertex(r,hit.path,path.stop)
        // Inspect the lane and product evidence. No stop has been booked.
    }
}
```

* `motor_route_near(r,f,q,radius_mm)` uses an active, funded [MotorHistory](MOTORHISTORY.md) and its exact VNH1 or VHE1 leg. An exhausted, parked or off-network reading has no active search path.
* `motor_route_trip(r,f,trip,ms,radius_mm)` checks a VNH1 `HomeTrip` against the assigned car, local clock, direction, purpose, route and knot offsets. This form establishes the schedule only. The caller still needs an energy-backed reading before travel.
* `motor_route_utm(r,city,line,radius_mm)` accepts the remaining polyline as absolute UTM zone 11 north metres in `MapPin.x` and `.y`. Use this for LA or an independent directed route. Vegas household queries invert the shared city projection and convert each remaining knot once.

The example radius is 500 m. Both the entry and exit portal must lie within the radius of the remaining polyline. The two minima are independent. They establish neither travel order nor accessible distance. `in_gap_mm` and `out_gap_mm` must never be used as `MotorOffer.to_mm`, `extra_mm` or odometer increments.

A valid empty result means no qualifying moving segment or site. The fixed shortlist groups paths by city, OSM object type and 64-bit ID. `n` counts sites and `paths` counts matching alternatives. Each `mask` sets bit *i* for qualifying path *i*. The representative `path` minimizes the larger portal gap, then the interior length, then the row index. Check all alternatives against the road graph. Work is bounded by the supplied line and the 27 records, with fixed scratch and no fleet scan. Query on a selected trip or planning event.

## Ask for product evidence

```blood
let nearby=motor_route_near(r,f,q,500000)
let main=motor_route_queries(r,nearby,q.spec,false)
let fluid=motor_route_queries(r,nearby,q.spec,true)
```

The optional filter reuses the geographic result and preserves the path order, portal distances, vehicle, trip and available lane masks. The final argument selects a separate DEF inquiry. A valid empty list means there are no affirmative family tags for that request in this search. A mismatched vehicle key, invalid specification or inconsistent lane membership invalidates the result.

Gasoline prompts a grade inquiry for either gasoline engine. Diesel and DEF need separate evidence. Electric inquiries compare the vehicle with explicit NACS, CCS1, CHAdeMO and J1772 families. A NACS tag leaves AC versus DC unresolved. The caller must still confirm the actual grade or charge mode, individual equipment and all other offer conditions. Never set `compatible` from a shortlist hit.

## Evidence and handoff

All row and vertex indices are zero-based. `motor_route_paths(r,city,osm_type,station,version)` looks up a typed, versioned station and returns the corresponding path mask. OSM types 1, 2 and 3 denote node, way and relation. `motor_route_at(r,i)` returns index −1 on failure. Kind 1 denotes fuel and 2 denotes charging.

| Field or function | Interpretation |
| --- | --- |
| `site`, `unit` | Independent positive masks. Missing bits mean no affirmative evidence. Never copy site tags onto equipment. |
| `motor_route_fuel(scope,bit)` | Literal source indices 0 through 42, spanning two words. Bits 0 and 1 mean gasoline and diesel. Neither establishes an octane grade or DEF. |
| `motor_route_socket(scope,bit)` | Source indices 0 through 13. The first five are NACS, type1_combo, CHAdeMO, type1 and type1_cable. These differ from the motor model's connector constants. |
| `max_watts` | Maximum explicitly rated socket at that scope. The rating for a particular connector needs separate evidence. |
| `terminal` | 1 equipment-adjacent lane, 2 shared station node, 3 canopy, 4 charging area, 5 opposed rows, 6 exterior bank frontage. |
| `motor_route_vertex(r,i,j)` | Signed `e_cm` and `n_cm`, original 64-bit node, observed control bits and cumulative `along_mm`. Only the on-lane split may have node zero. Check `valid`. |
| `motor_route_point(r,i,mm)` | Interpolated absolute UTM metres at a measured distance along the service path. Out-of-range distances fail. No speed or travel time is supplied. |

Control bits 0 through 3 record stop, yield, signal and crossing. Determine applicability, direction and phase from the road owner. Access and direction flags follow the writer's `FLAGS` order. `motor_route_screen(a,c)` requires independent access, opening, payment, authentication and product compatibility checks, plus the marked customer, destination, permissive and class conditions. Exterior approaches require explicit inclusion. Absence of a fee or authentication flag supplies no clearance.

Use `motor_route_matches(r,i,entry,exit)` with **independent graph edges**. Both must match city, source epoch, way ID, version, ordered endpoint IDs and OSM reverse flag. The flag describes the original way order. It never authorizes reversing a path. The household trajectory alone lacks these edge identities. If either handoff is unresolved, keep the original journey.

Only vertices 1 through `count-2` belong to the approach. Vertices 0 and `count-1` provide street context and have `along_mm == -1`. The service length is `to_stop_mm + after_mm`. A future route owner must connect and reserve the actual entry and return, carry the same vehicle and traffic state, respect lane controls, and count each travelled segment once. Never snap to a coordinate, fill a missing path with a straight line or infer a lateral turn. `motor_route_unit` requires both graph matches, all access checks and identified adjacent equipment. It returns false throughout this edition. Future dispensing will also need specific verified product, supply, access, arrival and dwell evidence.

## Verification

The synthetic tests cover malformed inputs, full-width identities, geometry, both portals, city separation, site grouping, product families and access. Call `motor_routes_smoke(r)` and `motor_route_query_smoke(r)` on the prepared optional edition and `motor_route_home_smoke(r,f)` with the standard neighborhood fleet. These offline checks cover both cities, knots, directions, repeated lanes, advancing along a trip and agreement with the household clock. Keep them out of the frame loop.
