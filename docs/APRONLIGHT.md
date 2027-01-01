# Airport twilight and catering lifts

The sky remains bright during civil twilight. A jet, jet bridge or service vehicle can still be visible when it can no longer cast a sunlight shadow.

## Direct sunlight

In [laxaircraft.blood](../src/laxaircraft.blood), `lax_sun` evaluates the LAX solar normal from the existing Mojave sky. For nonpositive solar elevation the direct contribution is zero. Above the horizon the service vehicles' existing smooth fade reaches full strength at a solar vertical component of 0.14, about 8°. The projection keeps its existing minimum denominator of 0.14. Only the unclamped component decides visibility. Falling rain reduces the direct beam once, before the fade.

Booked jets, jetways, ground vehicles, connecting arrivals, ordinary movements and the archived east-flow episode share that result. Aircraft paint, lighting, pavement reflections and wheel wakes keep their ambient and weather inputs. [El Prat](../src/bcnairportturns.blood) had the same denominator issue in the shared aircraft path. Its gates, transfer and flights use the Barcelona clock's local solar vector. [LAS](../src/airshadow.blood) already checks the horizon. None of the changes select flights, move gates or adjust a clock.

## A real-scale lift

The [Airbus A320 planning manual, July 2025](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2025-07/AC_A320_20250715.pdf) sections 2-3-0, 2-7-0, 5-1-3 and 5-2-0 support the aft right service position and working sill. The [DOLL X-Cat S 16 ft specification](https://www.doll-airport.com/en/catering-highloader.html) supplies representative dimensions. The illustrated box is 5.0038 × 2.54 × 2.2352 m. Its deck moves from 1.397 to 3.50 m. The equipment, finish, rail proportions and service times are illustrative. No individual visit or supplier is identified. See the [booking model](GATE-TURNS.md), [LAS layout](AIRPORT.md) and [LAX stand survey](../tools/terrain/LAX-STANDS.md).

At 1× that rise moves only 1.157 display pixels at LAS and 1.146 at LAX. [The lift painter](../src/rampservicepaint.blood) integrates the roof's projected edges over each working sample. The near edge bounds the visible panel and lower rail. Their disjoint contributions mix with the existing surface once. The sun-facing panel can approach the lid colour. Neither surface emits light. The same checks for a stopped aircraft, obstruction, zoom, fading and cast reach remain in force.

LAS moves part of the roof coverage to two samples in the existing service detail pass before aircraft occlusion and printable fitting. The samples fade near the host outline. Any rejected sample leaves its share in the working frame. LAX keeps all coverage in the depth-tested working frame before bridges and aircraft. Integer glyph selection can still change in steps.

## Repeatable checks

Run [apronlighttests](../src/apronlighttests.blood), [ramplifttests](../src/ramplifttests.blood) and [rampservicetests](../src/rampservicetests.blood) with the airport tests. The isolated printable check holds the sky fixed on a neutral apron and visits the same poses in reverse. It cannot establish visibility against the final airport artwork.

- At LAX 85 use 33.940946, −118.397682 at 3007 m. With clear weather and normal time, compare UTC ms `1798330500000`, `1798332000000` and `1798332600000`. The direct beam should diminish and disappear while ambient colour remains.
- At LAS D17 use field 128 with south pan (4135, 344). Use the same LAX 85 camera for the second lift. Start at UTC ms `1798314293760` and `1798323142238` respectively. Compare +15 s, +21.5 s and +28 s, then the same intervals before withdrawal ends at `1798314560321` and `1798323412688`. Repeat after a one-pixel pan and a held frame. Check the underside and the lid together.
- Verify the raised centre remains behind the D25 stabilizer at LAS (4027, 303), `1798319540114`. Check a blocked LAX depth sample, a wide view, no afterimage on departure and no new luminous point at night.
