# Northbound I-15 at Devore

Follow the traffic over I-215 at UTM 11N **462132 E, 3787335 N**, at
the closest Earth corridor scale. The through cars stay on the mainline
while articulated trucks take the eastern bypass. Try December 29, 2026
at 10 a.m. Pacific (`1798567200000`) and 3 a.m. (`1798542000000`).
Both cameras are deterministic simulations.

## Why two paths

The [construction record](https://www.atkn.com/our-work/projects/i-15-i-215-devore)
and [Transportation Research Board account, p. 27](https://onlinepubs.trb.org/onlinepubs/trnews/trnews316.pdf#page=27)
describe the northbound connector and separate bypass completed in 2016.
The [opposing Census axis](OPPOSITE.md) follows the bypass at this fork.
Applying the through-car lane profile to it would move traffic onto the
wrong structure. The original 22,125–22,995 m evidence gap stays closed
to that procedure.

The desktop uses both measured branches when the validated I15B, TRS1,
I15N and OPP1 or OPP2 surveys are available. The regular fallback and
the independent guided drive keep their existing admission rules.

| December 29, 2026 survey | Centreline distance | Registration |
| --- | ---: | --- |
| Passenger mainline | 3,074.95 m | All 34 points at [I15N](I15RETURN.md) indices 944–977, within 0.008 m |
| Two-lane truck bypass | 3,146.23 m | Ten contiguous one-way OSM ways with the same split and merge nodes |
| Painted road window | 3,361.11 m of opposing station | 68 OPP pieces, 13 connecting pieces and 23 shared pieces in TRS1 |

The branches leave node 54316076 and meet again at 54304980. Way
437693825 crosses above 437693824 and 123904440. Way 437693827 crosses
above 35741739, 35741743 and 437693824. These roads are drawn in that
order. The survey supplies relative levels only. Surrounding ramps,
southbound traffic and the wash retain their normal layers.

## Traffic model and limits

Each branch uses distance along its own surveyed path between the same
two clock stations. The shorter mainline consequently covers about 2.3%
less distance in the same elapsed time. The three through streams retain
their existing departure slots, vehicle classes, paint, headlamps and
regional volume estimates. The whole profile fits the three lanes, with a
peak of 4,229 modelled vehicles per hour. A separate I-215 arrival count
is unavailable. Its incoming pavement does not generate extra tickets.

The truck paths share the through lane until the split, then select either
bypass lane using the stable ticket seed. The first mapped link is a
transition between road centres. A curve joins lane centres across the
split and again at the merge so a trailer avoids a sudden sideways turn.
Nominal lane spacing is 3.66 m. These manoeuvres, the mix of trucks in
each lane and the downstream taper are modelled. They describe neither
individual observations nor a legal routing requirement.

## Reproduce the registration

The [dated query](../../tools/terrain/devore.ql) uses the same
2026-12-29 09:35:05 UTC snapshot as I15N. Geometry and tags ©
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. The [generator](../../tools/terrain/devore.py) checks that
snapshot, the [public OPP2 inputs](OPPOSITE.md#rebuild-oppositebin),
the two end nodes, direction, lane counts, levels, consecutive map
segments and the passenger route. Use Python 3 with pyproj. Keep the
download and the public surveys outside the repository.

```sh
curl -fsS --data-urlencode data@tools/terrain/devore.ql \
    https://overpass-api.de/api/interpreter -o "$out/devore.json"
python3 -B tools/terrain/devore.py "$out" "$out/devore.json" > "$out/devore.blood"
cmp "$out/devore.blood" src/atlasdevoredata.blood
tools/check_opposite.sh "$out" "$out/opposite.bin" "$valley/mountain-traffic.bin"
```

The [public probe](../../tools/atlas_devore_probe.blood.in) checks both
truck paths and all three passenger lanes every 25 cm, both joins,
the 15.4 m trailer and 4.6 m tractor, and every replaced record. It checks
day and night at 0.45, 0.70 and 1.0 scale, including actual movement,
printable ASCII, exact rewind and the fallback without I15N. The OPP2
run counted 861 passenger and 30 heavy vehicle samples inside the old
gap across 42 frames. These counts include repeat views. The existing
Jean, Barstow, crossing and missing or corrupt file checks still run.
