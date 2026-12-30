# Flamingo Road at Las Vegas Boulevard, New Year's Eve 2026

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798560591000,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/rtc-202-strip.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rtc-202-strip.gif?v=vegas1" alt="Coaches pull away on opposite sides of the Strip pedestrian bridges." width="255"></picture></a>

This is the ordinary crossing. Compare it with the December 31 restrictions below.

## Dated orders, Pacific time

* [LVMPD, Dec 29](https://www.lvmpd.com/Home/Components/News/News/3332/263)
  places the progressive Strip restriction from Spring Mountain to Reno
  at 18:30 on Dec 31. Full closure is due by 20:00. Drivers keep their
  relative order over a modeled 18:30–19:50 taper. The last ten minutes
  clear queues. The model still releases the Strip at 02:00 on Jan 1.
  That time is an estimate. [Police briefing coverage](https://www.ktnv.com/news/watch-las-vegas-officials-to-discuss-new-years-eve-safety-preparations-at-press-conference)
  keeps Spring Mountain and Russell open both ways.
* [Clark County, Dec 29](https://x.com/ClarkCountyNV/status/2137990508127338790)
  and the [NDOT schedule](https://www.fox5vegas.com/2026/12/29/ndot-announces-new-years-eve-closures-i-15-tropicana-flamingo/)
  give a separate 17:30–05:00 window for eastbound Flamingo and
  Tropicana from Valley View to Las Vegas Boulevard. Westbound stays
  eligible except at the existing pedestrian crossing on Flamingo.
* [RTC](https://www.rtcsnv.com/newyears/) schedules Strip detours
  from 17:00 to 02:00 [subject to reopening](https://www.rtcsnv.com/special-event/latest-special-events-alerts-detours/).
  Preserve the timetable. Hide only the eastbound [996 curb](RIO202.md)
  inside the longer road closure, including six possible Jan 1 calls
  from 02:23:58 to 04:51:58. This is a conservative display choice.
  Actual service and exemptions are unknown.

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
| Dec 31 19:50 | 1798775400000 | Start clearing the crossing in both directions. |
| Dec 31 20:00 | 1798776000000 | No through cars at the crossing. Amber markers fade in over 8.5 seconds. |
| Jan 1 02:00 | 1798797600000 | Markers have faded out. The eastbound order still applies west of the Strip. |
| Jan 1 02:10 | 1798798200000 | The crossing lookup has expired. The west approach still has its own gate. |

For a held seek, select `1798776180000` with motion at `1798774200000`.
The crossing should stay clear through release. Swap the clocks to check
the westbound approach. The [guarded tests](../src/nyegatetests.blood) cover
both edges, the two motion directions and printable ASCII. See the
[separate downtown timings](NORTHROADS.md) for Main, Fourth and Casino Center.

## Reopening the Strip

With Jan 1 02:30 selected (`1798799400000`) and motion still at 01:30
(`1798795800000`), look for through traffic at (0,0) and the north
continuation at (-580,-1530). The ordinary departure roster keeps its
signal timing, prior trips and driver identity. Apply the difference
between the two clocks only to the current outbound and return access
checks on the Strip. Spring Mountain/Sands runs independently. Either
diverted Strip leg cancels its pair. Both the northern preview
and its central lane must refresh cached decisions at the same offset.
See the [paired trip checks](../src/nyerostertests.blood).

## Bounds and remaining gaps

Survey © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
Nevada Dec 26, 2026. Project the intersections with `strip_xy` onto
[SouthRoad](../src/southroadmap.blood). Distances increase in travel order.

| Movement | Survey anchors | Applied extent |
|---|---|---|
| Flamingo east, primary and extra lanes | [Valley View](https://www.openstreetmap.org/node/8462317918), [Strip](https://www.openstreetmap.org/node/1307215340) | First whole sample x364 through the registered signal at (815,503). Use each lane's own times. |
| West Tropicana east | [Valley View](https://www.openstreetmap.org/node/13315752964), [Strip](https://www.openstreetmap.org/node/13130044223) | Route 4, metres 2729 through 4237. |
| Strip south, north | [West Reno](https://www.openstreetmap.org/node/137492737), [East Reno](https://www.openstreetmap.org/node/530533356) | Route 0 resumes at metre 830. Route 1 stops at 3704. Russell stays outside. |

Keep local dispatch, signal phases and downstream reservations. The
masked sections do not simulate diversions onto another street. Test
one millisecond either side of 17:30 (`1798767000000`), 18:30
(`1798770600000`), the crossing transitions above and 05:00
(`1798808400000`). Reverse the held clock. A previously diverted
car must not reappear inside a restricted section on release.

The same county notice covers both directions of the I-15 Flamingo
entrances and exits, Tropicana exits, the northbound Harmon exit and
Hotel Rio at Dean Martin. [Nevada 511](https://www.nvroads.com/list/events/traffic)
also lists [36334](https://www.nvroads.com/map#Closures-346007), **W Harmon
Avenue onto southbound I-15**, separately from [36333](https://www.nvroads.com/map#Closures-346006),
**northbound I-15 onto W Harmon Avenue**. Both were scheduled for Dec 31
17:30 to Jan 1 05:00 PST as of Dec 30 at 01:49 PST. These need separately
registered movements. Leave through lanes, unrelated driveways and crossing
roads alone.
The northern preview shares the through roster. It cannot represent
independent local-only trips north of Spring Mountain.
