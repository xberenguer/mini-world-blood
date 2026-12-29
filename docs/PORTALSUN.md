# Sunlight at the illustrated Strip crossings

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437724000,0,0"><img src="https://xberenguer.github.io/mini-world-blood/gallery/strip-day.webp?v=vegas1" alt="A day of moving sunlight across the central Las Vegas Strip." width="690"></a>

Use the moving shadows to check which deck should shade the lanes below.

The original 1280 by 832 plate owns the shapes. The Nevada extract
dated 2026-12-26 confirms the crossing order. Positions below are in
central source samples. The OSM way IDs identify the evidence.

| Painted center | Above | Below |
| --- | --- | --- |
| 154,287 | Wilbur Clark D.I. Road 123222443 | I-15 1521973420 |
| 624,640 | West Flamingo Road 27831406 | I-15 691367727 |
| 816,776 | West Harmon Avenue 174448878 | I-15 674621871 |
| Spring Mountain near 281,379 | ramp 27831608 | I-15 1051852573 over Spring Mountain Road 600528788 |

OSM layers establish order only. The painted Spring Mountain edge band
is 300 units deep at 200 units per vertical row. Use 1.5 rows per level,
about 5.45 m at the cartography scale of 0.275 rows/m. This is an
illustration estimate for all spans, including walks. No measured deck
elevation or clearance is claimed. As a registration check, the center
of walk 111380640 near x575 is drawn at y180.5 above the mapped crossing
at y182.1. Other offsets vary with local artwork. Revisit the estimate
if surveyed sections or revised plates become available.

The masks give the visible tops. Drop each to the receiving plane and
add the signed Vegas ground displacement for the same separation. The
loop casts one level onto the freeway and two onto ground. The middle
span casts only from the drawn lower street opening. Only the displaced
footprint blocks light. Its open underside, the top road and the small
parapet faces remain distinct. Fixed approach blends are absent from
both plates. Original paint, divider relief and vehicle clipping remain.

Call `portal_day(mut dst,day,night,mask,grid,light)` inside
`expose_surface` after `approach_day` and before `leaf_exposure`.
The pass uses the solar cache's ten-second midpoint, direct strength
and registered ground mask. Stronger coverage replaces weaker coverage
using pristine daylight. Night lights retain their original contribution.
Only seven small windows are visited per fresh exposure.

## Replay

Use the illustrated city at pan (0,0), move to (1,1) and return. Check
the clean base before traffic, then the final ASCII view. These are
clock probes with clear skies. Full coverage means 255 before material
weighting, cloud attenuation and competition with other shadows.

| Vegas time | UTC ms | Probe |
| --- | --- | --- |
| Dec 28 2026 08:00 PST | 1798473600000 | Full at (145,287), clear at (162,287) |
| Dec 28 2026 noon PST | 1798488000000 | Partial at (145,287), full at (265,384) |
| Dec 28 2026 15:00 PST | 1798498800000 | Clear at (145,287) and (265,384) |
| Dec 28 2026 16:35:38 PST | 1798504538000 | No direct cast |
| Jun 21 2026 18:00 PDT | 1782090000000 | Clear at (145,287), full at (162,287) |
| Jun 21 2026 22:00 PDT | 1782104400000 | No direct cast |

Rewind to the morning and compare with a cold view. Check both traffic
directions and the unchanged top at (154,287). Run
`blood test --release --guard -k "Portal sun"`, the existing freeway
and portal tests and `./projector --ascii-check` on the prepared valley.
