# Flamingo Road at Las Vegas Boulevard, New Year's Eve 2026

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798560591000,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/rtc-202-strip.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rtc-202-strip.gif?v=vegas1" alt="Coaches pull away on opposite sides of the Strip pedestrian bridges." width="255"></picture></a>

This is the ordinary crossing. Compare it with the December 31 restrictions below.

The [Dec 21 visitor guide](https://www.visitlasvegas.com/experience/post/cue-the-fireworks/)
puts the pedestrian Strip between Russell and Sahara. Vehicle restrictions
may begin at 17:30 Pacific on Dec 31. Full closure is expected by 20:00.
The modeled Jan 1 reopening at 02:00 is typical and can change. The
[RTC diversion](https://www.rtcsnv.com/ways-to-travel/new-years-eve-transit-detours/)
starts at 17:00. That transit schedule does not set the road cutoff.

## At the crossing

The simulation diverts the middle of both Flamingo paths at their hidden
approaches. The ten-minute clearance, turn locations and amber markers
are estimates. There is no order here for the whole street or the freeway.

During a time hold, the displayed date can cross midnight while cars
move only a few seconds. [The gate](../src/nyegates.blood) looks up the
window at the selected date, then translates its bounds to the clock
used by the car. This preserves the age at entry, queue positions and
paired trips. The two samples of the half-second release use the same
selected date. On an ordinary frame the original lane lookup is unchanged.

## Check the transition

Use camera (0,0) and follow the intersection near source sample (815,503).
Check both approaches again at (1351,903). All dates below are Pacific
and the numbers are UTC epoch milliseconds.

| Selected time | UTC ms | Expected behavior |
|---|---:|---|
| Dec 31 19:50 | 1798775400000 | Begin diverting new entries at the modeled crossing. |
| Dec 31 20:00 | 1798776000000 | No through cars at the crossing. Amber markers fade in over 8.5 seconds. |
| Jan 1 02:00 | 1798797600000 | Markers have faded out. New entries may cross. |
| Jan 1 02:10 | 1798798200000 | The lookup for previously diverted trips has expired. |

For a held seek, select `1798776180000` with motion at `1798774200000`.
The crossing should stay clear through release. Swap the clocks to check
the open approach. The [guarded tests](../src/nyegatetests.blood) cover
both edges, the two motion directions and printable ASCII. See the
[separate downtown timings](NORTHROADS.md) for Main, Fourth and Casino Center.

## Reopening the Strip

With Jan 1 02:30 selected (`1798799400000`) and motion still at 01:30
(`1798795800000`), look for through traffic at (0,0) and the north
continuation at (-580,-1530). The ordinary departure roster keeps its
signal timing, prior trips and driver identity. Apply the difference
between the two clocks only to the current outbound and return access
checks, including both directions on the existing Spring Mountain/Sands
route. Either diverted leg cancels the pair. Both the northern preview
and its central lane must refresh cached decisions at the same offset.
See the [paired trip checks](../src/nyerostertests.blood).

The local taper from 17:30 through 19:50 and the extent of the simulated
cross-street diversions remain assumptions. No ramp, additional road or
police deployment is inferred from the Strip guide.
