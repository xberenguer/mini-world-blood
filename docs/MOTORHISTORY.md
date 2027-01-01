# One vehicle's measured history

The household history uses the sparse `CountyVehicle.key` for the car and the existing county person for driver preferences. The registration number is an edition-specific lookup. A work shift, return leg, second camera or restart keeps one ledger. Distances are ground metres along simulated paths, recorded in millimetres. They cover only the routes this owner can establish.

## Replay contract

Use the already admitted `HomeFleet`. Choose one fixed scenario epoch in UTC milliseconds and retain it across camera changes and restarts. The supported county interval is 1577836800000 through 4102444800000. The initial odometer, energy, equipment, access to home charging and driver preferences are scenario inputs. The convenience constructor starts at zero measured distance with a deterministic simulated fill.

```blood
let key=1048600i32
let epoch=1798481634119i64
let first=motor_history(f,key,epoch,1798481651352,false)
if first.valid && !first.blocked {
    let later=motor_history_seek(f,first,1798515305865)
    let earlier=motor_history_seek(f,later,1798481651352)
    // earlier and first agree, including fractional energy and counters.
}
```

* `motor_history(f,key,epoch_ms,ms,home)` resolves the registration in both directions and uses the registered class for the [vehicle model](MOTORFUEL.md). Set `home` only to simulate access to a matching home charger.
* `motor_history_from(f,s,initial,ms)` takes an explicit `MotorSpec` and opening `MotorLedger`. Use a fresh opening reading or a confirmed closed boundary. Keep the full original baseline for replay. Turning a partially charged reading into another opening would split that stay.
* `motor_history_seek(f,prior,ms)` projects the same active interval again or advances through this key's subsequent bookings. A reverse seek replays the original baseline. A changed pack selection invalidates the cursor. For a cold restart reproduce the same admitted editions, clock rules, equipment, opening ledger and service inputs. The query writes no save files.
* `motor_history_service(f,s,initial,ms,book)` replays an explicit `CountyServiceBook` admitted by `county_service_add`. A duty replaces home time and supplies no route length. Supply the book again at each query. A plain seek rejects a history with supplied shifts.

Check `valid` first. A separate authority such as I-15, a taxi, Sphere or non-household stock returns `source == .External` and no household reading. Unknown keys, invalid times and broken route bindings fail closed. There is no presumed owner for unrelated traffic or a different city's draw tokens.

## What is measured

VNH1 uses `home_stock_at`, including local spacing, the optional estate roster and passage rules. VHE1 uses the original county diary and `errand_position`. Only an admitted car, driver, purpose and departure weekday can claim the mapped aisle. Calendar-only travel and the gap beyond the neighborhood cut contribute elapsed time to `gap_ms` with no invented distance. An aisle stop contributes `aisle_ms`. Only confirmed home time contributes `home_ms` and can charge. Adjacent home intervals across Pacific midnight share one tapered session.

For each local leg, sum the signed Q64 knot displacements using the valley ground metric. Interpolate only the elapsed fraction of the current segment with the same clock as `home_point`. A brake hold contributes zero. Round cumulative length once at each reading. When the epoch falls inside a leg, subtract its opening prefix. Departure UTC ms identifies the leg. The outbound and returning routes can have different lengths.

| Reading | Meaning |
| --- | --- |
| `ledger.odometer_mm`, `balance.mm` | Opening odometer plus accepted travel, and accepted travel alone |
| `ledger.trip`, `ledger.trip_mm` | Most recent leg with positive credited motion and its accepted distance |
| `leg_mm`, `leg_total_mm` | Current full-path offset and length, both zero off the leg |
| `tour_mm`, `legs` | Current or last tour's credited distance and number of credited legs since opening |
| `ledger.energy`, `ledger.def_energy` | Exact remaining mL or usable Wh and DEF mL in 36,000,000 ticks per unit |
| `balance.used`, `balance.def_used`, `balance.added` | Consumption and home delivery since opening in the same ticks |
| `at_ms`, `ledger.at_ms` | Requested time and last accepted reading time |
| `position`, `until_ms` | Current interval and next clock boundary, which can be a civil day lookup |

A range limit sets `blocked` and retains the last affordable millimetre. No later tour, handback or home charge runs. The booking describes the interrupted path. The caller must respect the stop before continuing a vehicle. This query has no renderer or scheduler side effects.

## Route and station integration

`motor_trip_mm(f.raw,trip,ms)` gives a cumulative prefix for an admitted `HomeTrip`, clamped to its ends, or −1 on an invalid path. Do not add repeated readings as distance increments.

`motor_history_route(f,q)` returns a valid `MotorRoute` only on an active, funded leg. It includes the vehicle key, departure, direction, current world `pin`, distance travelled on the path, `left_mm` and the exact `HomeLeg` byte offsets. Use `f.raw` when `pair>0` and `f.errands` when `errand>0`. Both identifiers are one-based. A path ending at a coverage cut offers no guarantee of a safe stop.

```blood
let path=motor_history_route(f,q)
if path.valid {
    let prefs=motor_preferences(q.vehicle.person.to_i64())
    let proposal=motor_history_choice(q,prefs,next_mm,offers)
    // A nonzero site proposes a detour. The ledger is unchanged.
}
```

The caller supplies the connected distance to a known safe waypoint and a small slice of `MotorOffer` rows with verified access, legal route lengths, products, availability and any dated quotes. Unknown prices remain unknown. Empty offers are allowed. An off-network gap, calendar-only trip or depleted reading cannot produce a proposal. A future route owner must book the detour, measure travel, revalidate on arrival and meter the actual stop before recording a public delivery. No public transaction, station visit or price is generated here.

The query retains one boundary, two route totals and one opening reading. It does no per-frame fleet sweep. Cold cost follows elapsed days and this car's bookings, including the existing local release checks. Reuse the result only for selected vehicles. Never call the CLI loader or replay the entire county in the draw loop.

## Desktop checks after wiring

From the admitted desktop data directory, compare the paired commands and repeat the final timestamp in a fresh process.

```sh
./projector --motor-history 1048600 1798481634119 1798481651352 1798515289120 1798515305865 1798481651352
./projector --motor-registration 2 1798481634119 1798515305865
./projector --motor-history 1048680 1798529400000 1798531200000 1798533000000 1798587985115 1798588045115 --home-charge
./projector --motor-history 11807848 1798921534922 1798921585233 1798925525923
```

The first car measures 134679 mm at arrival and return departure, then 269288 mm at handback. The reverse seek recovers 134679 mm. The EV has one home session across midnight, measures 211730 mm on the two legs and has two sessions a minute after returning. Omitting the home flag leaves both public and home charging counts at zero. With approved VHE1 the errand measures 537058 mm. Without it the same interval stays calendar-only.

The optional [county service arguments](VEHICLES.md) follow the timestamps and optional home flag. Use only the queried key. The CLI checks the existing county position independently at every funded reading. A successful range-limited query identifies the stop explicitly. Exit codes 1 through 6 indicate arguments, missing register, unknown registration, separate authority, rejected service, or a failed consistency check respectively.
