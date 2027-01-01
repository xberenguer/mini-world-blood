# Individual vehicle energy and stops

The shared Blood functions in `src/motorfuel*.blood` are a deterministic
simulation. They read no files, sample no clock, allocate no fleet and
schedule no routes. The host owns identity, measured progress, physical
presence, legal access, station stock, confirmed parking, storage and
display. The same functions work in Vegas and LA with each city's own
routes and offers. Nothing here asserts a current price, operating pump,
observed engine, actual home charger or real purchase.

## Keep one account per vehicle

Use the persistent car key across personal, hired, fleet and parked roles.
Keep the same `MotorSpec` and save the **entire** `MotorLedger`. Generate
`motor_preferences(driver)` for the current driver separately.

- `motor_spec(key,truck,home)` provides repeatable scenario defaults.
  The truck argument describes the chassis. Home availability must be
  supplied by the host. For explicit equipment construct a MotorSpec.
- `motor_start(s,at_ms)` starts a zero simulation odometer with a modeled
  fill. `motor_ledger(s,odometer_mm,main,def_ml,at_ms)` takes explicit
  starting contents in whole mL or usable Wh. Invalid input returns an
  empty ledger. Check `motor_valid(s,l)` after creation and restoration.
- Preserve key, equipment, kind, odometer_mm, energy, def_energy, trip,
  trip_mm, at_ms, closed, last_site, last_brand, fills, def_fills, charges
  and home_charges. Store named fields in a versioned format. Equipment
  binds the two capacities and two consumption rates exactly. Check the
  same spec on resume. Keep accounts sparse for inactive cars.
- `motor_range_mm(s,l)` reports the lesser affordable travel distance of
  the main supply and any required DEF. A fraction smaller than one mm
  of travel stays in the tank. The odometer also has a hard upper bound.
- `motor_balance(s,earlier,later)` gives valid, mm, used, added, def_used,
  def_added and the four counter deltas. Compare accepted snapshots from
  the same history. A partial fill can add more stock without another
  counter increment. Use the delivery deltas for inventory reconciliation.

All identifiers are positive i64. A zero brand means unknown. Absolute
times and cumulative distances use i64 milliseconds and millimetres.
Quantities in a ledger, plan, visit, bill or balance use **36000000 ticks
per mL or Wh**. Divide by `MOTOR_UNIT` only for presentation. One whole
mL/km or Wh/km consumes exactly 36 ticks per mm. One watt delivers ten
ticks per ms before taper. DEF is exhaust fluid with its own capacity
and mL/km consumption. The diesel model treats required DEF exhaustion
as a hard stop. Consumption uses a constant simulated rate per vehicle.

### Advance from physical observations

`motor_drive(mut l,s,trip,mm,at_ms)` accepts cumulative path distance
since the start of this leg. Convert the cumulative route measurement
before taking differences. Do not round every sample independently.
The return is newly accepted millimetres. Move only that far.

Use a strictly increasing positive leg ID per car and strictly advancing
observation times. A departure timestamp can be the ID if unique. Coalesce
same-time observations. A repeated or smaller cumulative value, old ID,
older time or wrong vehicle cannot add distance. On exhaustion the last
affordable prefix is committed, the remaining request is discarded and
the leg closes. Start a new ID after a stop, including an interrupted one.
Older seeks and camera redraws must use copies or restored snapshots.

## Pick an actual destination

Call `motor_choose(s,p,l,next_mm,now_ms,offers)` at a route decision.
The slice contains nearby alternatives only. A valid no-stop result has
site 0 and slot −1. Check `required` for insufficient direct range and
`wanted` for falling below the driver's comfort reserve. If required
and no site is selected, obtain another legal itinerary or hold the car.
Never grant an artificial refill.

| Offer field | Host input |
| --- | --- |
| site, brand | Stable keys independent of slice order |
| eligible, legal | Confirmed access and a legal approach and exit, both false by default |
| to_mm, extra_mm | Travel to service and excess route length over the direct trip to the next safe waypoint |
| eta_ms, wait_ms | Time to arrival for price evaluation and pre-service wait |
| aki, diesel, has_def | One priced primary product per row, optional separate DEF |
| plugs, watts | Explicit connector mask and offered power |
| ml_s, def_ml_s | Modeled pump rates, default 600 and 125 mL/s |
| supply, def_supply | Maximum whole mL or Wh for this visit. Zero is unavailable. −1 imposes no additional cap |
| price, def_price | Independent MotorQuote values, unknown by default |

The remaining drive is `next_mm + extra_mm - to_mm`. Use measured legal
paths including the detour back to the itinerary. For a standalone fuel
run, next_mm can be zero with extra_mm equal to the complete round trip.
A very long journey needs successive safe waypoints. Both tanks must
reach the site and cover the onward leg after delivery. Partial supply is
allowed if it improves the limiting range and still permits the exit.

Regular accepts at least 87 AKI, premium at least 91 AKI. A diesel engine
accepts diesel only. An equipped truck can buy DEF alone. EVs require a
shared explicit plug and positive power. The mask bits are J1772 (1),
CCS1 (2), NACS AC (4), NACS DC (8) and CHAdeMO (16).
AC and DC support are independent. Include an adapter only when
supported. Power is capped by the station, vehicle and AC limit where
applicable.

Reserve is limited to one third of full effective range. The driver aims
for a target in thousandths of capacity, raised as needed for onward
travel and reserve. DEF is replenished below one fifth or when needed
for that travel. The personal optional detour limit yields to a required
stop. Physical reachability and legal access always apply.

Selection prefers less reserve shortfall, then a lower score. The score
combines extra distance, a smaller approach penalty, service time,
site or brand loyalty and savings on useful purchased quantity. Positive
loyalty weights use explicit preferred keys or the last successful public
site and brand. Drivers differ in time penalty, search distance and price
weight. Only usable quotes from feasible options set the comparison price.
An unknown tariff earns no discount. Excess detour consumption earns
none either. Site key resolves equal-distance ties across sites.

## Transfer and payment

After following the selected path, call
`motor_arrive(s,l,q,o,at_ms)` with the selected route distances and
rechecked offer. Check `v.valid`. A changed site, vehicle, arrival
odometer, amount, grade, connector, access or insufficient stock rejects
the stop. Replan after a reroute. The host must verify actual presence
and reserve stock before admitting service.

For confirmed plugged-in parking, `motor_home(s,l,begin_ms)` creates a
home visit only when compatible AC charging is available and the battery
is below the home target. Neither merely being parked nor owning an EV
supplies energy. A home visit never changes public loyalty or billing.

For a completed home stay, call `motor_park(mut l,s,begin_ms,until_ms,plugged)`
once. This records the entire parked interval, even after the battery
reaches its target. Overlapping intervals are rejected. Pass false when
unplugged. For a live session use the visit API below. If the car remains
parked after the visit ends, close that remaining interval from l.at_ms
to departure with plugged false. Never submit the same interval twice.

Keep the same immutable visit and call `motor_progress(mut l,v,until_ms)`
at any cadence using absolute time. A true result advances the ledger.
Service starts after wait and setup. Main and DEF meters run in sequence.
EVs use full effective power through 80%, half through 95% and one fifth
thereafter. An integrated piecewise curve handles both boundaries without
a per-second loop. Dwell includes waiting, setup and both transfers.
Each counter increments on the first positive delivery, once per visit.
Public EV charges and home charges are disjoint. Save the visit as well
as the ledger to resume an in-progress stop exactly. Drop it on departure.

`motor_payment(v,l.at_ms)` projects the cumulative bill for a committed
visit. It never transfers money or changes energy. Each price locks at
the start of its meter. Quotes use USD thousandths per US gallon or kWh,
with an explicit half-open interval [at_ms, until_ms). A modeled quote
must set modeled. The separate statuses are Unknown, Future, Expired,
Modeled and Dated. Missing prices leave the applicable amount and total
at −1, known false. An explicit zero with valid dates is free. Payment
rounds each cumulative product once to the nearest mill. Keep cash
settlement and payment history with the host.

### Example with synthetic inputs

```blood
let s=MotorSpec{key:41,kind:.Regular,capacity:50000,per_km:85}
let p=motor_preferences(17)
let l=motor_ledger(s,0,2000,0,1000)
let o=MotorOffer{site:12,brand:4,eligible:true,legal:true,to_mm:2000000,extra_mm:1000000,aki:87}
let q=motor_choose(s,p,l,30000000,1000,[o])
assert q.valid && q.required && q.site==12
assert motor_drive(mut l,s,101,o.to_mm,201000)==2000000
assert l.energy==1830*MOTOR_UNIT
let v=motor_arrive(s,l,q,o,201000)
assert v.valid && motor_progress(mut l,v,v.begin_ms+v.dwell_ms)
assert l.fills==1 && !motor_payment(v,l.at_ms).known
```

## Checks and limits

The pure tests in `src/motorfueltests.blood` exercise duplicate and reversed
travel, depletion, changing drivers and prices, a 32 km savings detour,
access and stock changes, separate DEF delivery, partial payment, AC/DC
compatibility, both taper thresholds, interrupted stops, fixed-point
conservation and integer limits. Time is bounded to 300000000000000 ms
and odometer to 10000000000000 mm. Capacities are at most 2000000 main
units and 200000 mL DEF. Main rates are 1–10000 per km and DEF 1–1000
when fitted. Inputs outside the model are rejected. The chooser uses
constant scratch and at most two passes over nearby offers. Driving and
service use constant work independent of the elapsed interval.
