# Vehicle custody

[Custody](../src/custody.blood) answers four separate questions about a synthetic vehicle. Who holds its registration? Who usually drives it? Who has the keys now? Who is driving at this instant? A household member can borrow a car, park it and return it without creating a second car or changing its mileage.

This is a scenario model. It has no personal records, live ownership, lender data, observed borrowers or contract statistics. The caller supplies a scenario, a city and an instant in UTC milliseconds. The desktop reads a prepared list of approved loans for moving cars. No new journeys are booked, and no save file is needed.

## Follow a household from the desktop

Run `./projector --household-at KEY EPOCH_MS MS [MS ...]` in a prepared Vegas map directory. Use the **vehicle key** from a registration. The next number is the instant when the scenario opens. The remaining numbers are readings in any order, all at or after that instant. Times are UTC milliseconds in the range 1577836800000 through 4102444800000. Each reading also shows the Pacific date, time and daylight-saving offset.

```sh
./projector --household-at 1048600 1800086400000 \
  1800172800000 1800222477716 1800222486332 1800222494948 \
  1800229031716 1800229048461 1800222477716
```

This example opens at midnight on January 16, 2027. Car 1048600 belongs to synthetic household 1048592. The usual driver is 1048593. Follow the same keys through the next day.

| Pacific time on January 17 | Expected custody | Measured odometer |
|---|---|---:|
| 00:00:00.000 | The regular driver holds the keys during an overnight outing | 134.679 m |
| 13:47:57.716 | Member 1048594 takes the next errand | 269.288 m |
| 13:48:06.332 | The borrower is driving outbound | 333.971 m |
| 13:48:14.948 | The borrower keeps the keys beyond the mapped legs. Driver is zero | 403.967 m |
| 15:37:11.716 | The same borrower begins the return | 403.967 m |
| 15:37:28.461 | The car is home and the keys are released | 538.576 m |

The last argument rewinds to pickup. Its reading should match the first pickup exactly. The summary uses the latest requested **instant**, so it still covers two completed tours and one handback. Each member drove 269.288 mapped metres. Only one vehicle used energy. Zero in an identity field means unassigned.

The [desktop query](../src/custodyview.blood) opens a fixed synthetic energy ledger for each household car. It assumes a compatible home connection for electric cars, no public supply and no optional paid shifts. The [planner](../src/custodyviewclock.blood) considers new departures in time and key order, starting exactly at the epoch. An underway trip keeps its existing booking. The next midnight preserves both keys and energy. The first and last days can be partial. Even a pickup-only reading requires range through the full return.

The [readout](../src/custodyviewprint.blood) separates each member's measured millimetres in the selected car from their elapsed history across household assignments. The current state includes a handoff at its exact start. Elapsed time counts only completed milliseconds. A depleted operator's history stops at the affordable position. Unmapped gaps supply neither distance nor energy. Only local household cars with a supported ownership clock are eligible. Protected families and external registrations are rejected.

Two additional checks use the same scenario defaults.

```sh
./projector --household-at 1048680 1800171900000 1800172800000 1800173700000 1800172800000
./projector --household-at 1072648 1795420800000 1800893136890 1800893136891 1800925694643
```

The parked EV opens with 20,810 Wh. Expect 23,210 Wh at midnight, 25,610 Wh fifteen minutes later and 23,210 Wh on rewind, all from one home connection. The second car reaches its modeled range limit at 81,554,545 mm. The later reading should keep member 1072641 with the stopped car, with zero active driver and no handback.

## Reading one vehicle

```blood
let b=custody_county(f,services)
let s=custody_county_at(f,b,key,ms)
if s.valid {
    let style=custody_habit(s)
    let preferences=custody_prefs(s)
}
```

Here `f` is an admitted HomeFleet and `services` is the existing CountyServiceBook, possibly empty. Construct the book once. City zero means invalid. Rebuild if the edition or service scenario changes. Use `custody_motor(f,b,history)` for an actual [energy projection](MOTORHISTORY.md). A range stop retains the keeper at the affordable prefix, clears the driver and supplies no forecast return.

| Field | Meaning |
|---|---|
| `unit.key`, `unit.role` | Original sparse registration, paint and energy key and the underlying CountyUse |
| `unit.holder`, `unit.term` | One registration holder and its contract label |
| `unit.regular` | Usual assignee, even while parked. Zero when there is no known regular operator |
| `keeper`, `driver`, `borrower` | Person responsible through the stop, operator in motion, and temporary user where applicable. Zero means unassigned |
| `access`, `reason` | Basis for this interval and its purpose. Paid duty leaves the household registration intact |
| `position`, `service` | Underlying county claim and admitted paid role. The original booking person survives a substitution |
| `dock`, `parked` | Known or modeled stop, travel, range stop or unresolved time. A missing location never supplies a charger |

A booking covers `[begin,end)`. The keeper retains the keys during `[arrive,leave)`. The return takes effect at `end`. An unassigned asset can be parked at its base without putting a driver behind the wheel. A raw county claim reports its current phase bounds. An approved handoff exposes its full window as well as the original phase in `position`.

### Registry and people

The [Clark adapter](../src/custodyregistry.blood) uses [CountyRegister](VEHICLES.md), [household member slots](HOUSEHOLDS.md), their driving eligibility and the separate taxi roster. The registered household remains the sole holder. A non-household fleet vehicle keeps its own asset ID as a custody reference when the operator company is unknown. A trailer has a household assignee but no independent driving habit. Taxi seats resolve to the correct cab and shift. No new person is assigned to an anonymous truck.

Use `custody_county_person(reg,person)` and `custody_traits(p)` for stable care, planning, sociability, willingness to share and [driving preferences](DRIVERHABITS.md). The regular operator retains the existing vehicle or I-15 alias. A substitute brings their usual habit key, or their member ID without a regular car. The keeper's fuel preferences follow the person. Never use a habit, taxi seat or borrower ID as a replacement odometer key.

The three personal contract labels come from an equal synthetic draw. Friendship links use a paired household index and an eligible adult slot. Neither implies a measured population share, a known friendship or neighboring addresses. A [sharing decision](../src/custodysocial.blood) combines the two people's fixed traits, their relationship, the local departure date and completed handbacks in the previous 28 elapsed days. An active commitment vetoes willingness. A future return cannot influence a past choice. Consent, access and safety checks are separate.

## Lending an existing car

* `custody_county_trip(f,b,key,person,ms)` describes the full mapped home errand or outing containing the instant. A zero key means no matching tour. It retains the original departure, both legs, entire gap and return. `custody_county_suggest(f,b,key,ms)` selects a willing, available co-resident without changing the book.
* `custody_funded(mut b,f,q,opening)` verifies the target's opening MotorHistory and projects the original booking through its return. A depleted or stale projection cannot grant access. For a schedule-only query, `custody_county_lend(mut b,f,q)` tests the calendars alone. Both return a CustodyResult. An outside friend requires an explicit handoff at the origin.
* `custody_family_day(mut b,f,holder,ms,openings)` replays one [household day](../src/custodyday.blood) in departure and key order. Supply one valid opening per local route or diary car no later than Pacific midnight. The helper checks the target through its return and the proposed driver's regular cars through pickup. It skips previously approved tours. Only trips starting on that civil day enter the candidate list.
* `custody_return(mut b,key,person,at,dock)` allows an early return of a parked key exchange at its origin. An active road tour cannot be cut short. A scheduled handback needs no mutation.

The [county checks](../src/custodycounty.blood) cover the whole interval, including earlier starts, overnight returns, sibling vehicles and approved shifts. A parked handoff requires the car to stay home. No reassignment of through bookings, linked motorcycle families, protected venues, taxis, mixed-use work vehicles, escorts or unlocated diary events is allowed. Only the driver changes on an approved tour. All existing lane, gate, distance and eligibility rules still apply.

## Other city registries

Use `custody_open(city)` with a positive local domain other than reserved Clark. `CUSTODY_LA` is available to an LA provider. No LA plate, operator, taxi, port or route registration is inferred. Keep one book per registration domain and use `custody_identity(city,key)` to disambiguate matching local IDs across domains. The local key remains unchanged inside the provider.

The [register](../src/custodybook.blood) accepts `custody_register(mut b,unit,at)` once. A new title requires `custody_retitle(mut b,oldHolder,unit,at)` after return, with the same key, role and physical dock. Only the current holder can surrender it. Titles remain queryable by date. The caller supplies an eligible person, a verified shared pickup point and an already authorized interval to `custody_transfer(mut b,person,request)`. Both leg times zero mean a stationary exchange. Otherwise the stop must fit between departure and return.

| Access | Required relationship and purpose |
|---|---|
| Owned, financed, lease | Usual driver in the registered home, matching the contract |
| Family | Another eligible member of the same household and home, for sharing, commuting, errands, outings or escort |
| Friend | Named adult outside that household, with an explicit favor |
| Work, business | Same employer and business vehicle, for shift, commute or client use |
| Loaner, rental | Matching pool and positive provider-scoped contract for a repair or hire |

The transfer cannot overlap another assignment for the car, driver or provider contract, including the dwell. An immediate change of car requires the same dock. Arrival and travel between separate pickup points remain the provider's responsibility. The model never supplies a connecting trip. Apply consent events in chronological order, breaking ties consistently. Rejected entries leave every index unchanged.

## Reverse lookup and history

| Query | Returns |
|---|---|
| `custody_county_keys(reg,holder,mut keys)` or `custody_county_regular(reg,person,mut keys)` | All matching vehicle keys including slots five and six and the auxiliary stock. Seven entries suffice |
| `custody_county_driver(f,b,person,ms)` | The active keeper's unique car, including a stop or approved outside loan |
| `custody_at(b,key,ms)`, `custody_driver_at(b,person,ms)` | Equivalent lookups for an independent city |
| `custody_contract_at(b,holder,contract,ms)` | Active hire or repair loan for that provider and contract |
| `custody_holder_keys(b,holder,ms,mut keys)`, `custody_regular_keys(b,person,ms,mut keys)` | Dated registration or regular-driver lookup after changes of title |
| `custody_county_day(f,b,key,ms)`, `custody_county_history(f,b,key,begin,end)`, `custody_history(b,key,begin,end)` | Vehicle time and commitments |
| `custody_county_memory(f,b,person,begin,end)`, `custody_memory(b,person,begin,end)` | Regular county assignments plus handoffs, or just explicit handoffs in any book |

Key lists return the full count even for a short output buffer. The [history](../src/custodyhistory.blood) counts starts in `[begin,end)` and returns in `(begin,end]`. Carry plus starts equals returns plus open commitments. Travel, home, estimated office, other parking and unresolved time partition the interval. Work and borrowing overlap these categories. Personal time counts actual assignments only. Someone else's loan never adds to the regular driver's travel.

An office is an estimated token only between mapped work legs. Unlocated work and the unknown gap between local errand legs remain away. An admitted mapped errand may resolve a destination aisle. None of these establishes a precise stall. Civil days use successive Pacific midnights, including 23 and 25 hour days. Unsupported continuous histories, including taxi and I-15 calendars, return invalid. Their point queries still use the original clock.

Replay the same input sequence from a fixed epoch after a restart. Keep a book outside camera updates. Lookups use sparse event links, the queried person's small family or a single taxi seat. Time histories walk clock transitions for the requested keys. No full-population ledger or global per-frame scan is added.

## What appears on the road

The private Vegas build includes three consecutive nine-day [loan schedules](../src/custodylive.blood), from December 31, 2026 through January 26, 2027 in Pacific time. The schedules cover 728,158 vehicles on 50,603 routes. They record 571,687, 631,877 and 599,595 approved outings respectively. These are simulated outings, including repeats by the same car. Other regions and dates have no such schedule. Missing or invalid sections fall back to the regular assignment without repeating an old week.

An eligible relative must have a reason for the trip, access to the keys and enough range for the return. The original departure owns the assignment through the park and return, including after midnight. The regular service booking keeps priority. Borrowing changes whose driving habits are used on a braking approach. It preserves the departure, vehicle, energy history, route, stop time and lane occupancy.

The offline compiler starts all three sections from the same energy opening. The desktop checks each file against its expected dates and checksum. Run `--vehicle-at 8309321 1798824110910 1798824110911 1798827006000` in the prepared directory to compare the driver immediately before departure, during the outing and on the return. Use `--household-at 8309321 1798704000000` with the same three times to inspect the underlying calendar.

## Checks

Run `blood test --release --guard -k Custody` for the [city-independent tests](../src/custodytests.blood), [county fixtures](../src/custodycountytests.blood) and [desktop scenarios](../src/custodyviewtests.blood). Check both an empty and an admitted service book. Verify a repeated date produces no new handoff, and an opening that cannot fund the return produces none. Compare a fresh replay with reverse-time queries, especially an outing carried through midnight.
