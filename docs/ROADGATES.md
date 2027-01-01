# Sharing an intersection in Las Vegas

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798421266000,-2184,-5492"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-carey-view.webp?v=29a1" alt="Full regional view centred on Carey Avenue and North Las Vegas Boulevard" width="800"></a>

This earlier frame locates [Carey Avenue](https://www.openstreetmap.org/node/13468821443). For timing checks use the replays below. At Carey, two streets that cross at an angle have the same direction code. At Desert Inn and Eastern, separate signals on the same junction gave crossing movements nearly identical opening times. A queue can maintain its 6.4 m pitch and still meet another queue in the middle.

## What moves

The [vehicle clock](../src/rimclock.blood) gives conflicting through movements separate windows on the same 95-second cycle. Compatible lanes can go together. At Carey and at [Harmon and Pecos](https://www.openstreetmap.org/node/137295343), even the opposite directions on one road pass close together at a bend. They get separate windows. The timings are **simulated**. The survey establishes the roads and controls. It supplies no live signal plan.

The clock uses the original booking, including its driver, paint, lane, count hour and route. Queue delay carries forward to later signals. The original acceleration, braking, lane following and merge rules still apply. At two specific bends the model reserves extra space.

* At [the west approach](https://www.openstreetmap.org/node/4809029123), the third waiting car can stand in the opposing exit path. District direction 792 spends part of its existing red wait before the bend, then advances to the usual line. Its total wait is unchanged.
* At [the first crossing on regional direction 35920](https://www.openstreetmap.org/node/137597747), the inside offset narrows through a sharp turn. The minimum time gap eases up to 1.1 seconds where the ordinary pitch could bring centres within 4.46 m.

No booking is dropped or reassigned. The time at which a car passes a particular point can move to another hour. Signals, turns, road markings, parking and fixed lamps are unchanged. The Fifth Street freeway overpass is a separate visibility problem.

## Coverage and evidence

[OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0, Nevada extract of December 26, 2026. The [offline survey](../tools/terrain/roadgates/survey.py) checks that extract and the registered traffic and visit packs. It looks for signal marks on approaches that cross at a shared node of named ground roads. It rejects bridge, tunnel, covered and elevated ways, and checks the actual route flags across the approach and exit. The [planner](../tools/terrain/roadgates/plan.py) also checks the fitted city paths and the eased regional lane offsets in metres.

| Roster | Directions changed | Reserved marks |
|---|---:|---:|
| Regional VFO1 | 529 | 1,096 |
| City VUC1 | 94 | 461 |
| District VUD1 | 330 | 609 |

The screen considered 5,055 signal marks. Of 3,159 transverse movement pairs, 184 failed grade or geometry checks and 34 lacked a matched signal. The table covers **1,924 pairs in 617 junction groups**. There are 546 two-phase, 66 three-phase and five four-phase groups. Another 60 groups already shared suitable phases. The planner left 100 groups with insufficient modeled capacity, 89 with insufficient clearance, 59 with existing special handling and 11 complex or ambiguous groups on their previous clocks. These are groups of connected approach marks. One intersection can contain several such groups.

The planner screens peak hourly demand with a nominal 1.9-second headway. It reserves at least 7.5 seconds between incompatible windows. In Blood, the arrival clock retains 30% of entry spacing during discharge, reduced where necessary to fit a shorter window. The inverse calculation carries earlier queue compression to the next light. The [city agenda](../src/cityschedule.blood) includes longer red waits. Wide views retain predecessor tickets before grouping. The [timing table](../src/roadgatetimes.blood) needs one binary search per eligible mark when preparing a route. There is no per-frame citywide vehicle search.

This protects scheduled releases. Actual exit storage, unsignalized priority, high-demand merges, other fleets, pedestrians, turn permissions and unmeasured lane geometry remain open checks. The schedule cannot guarantee that downstream traffic always clears the box. Existing special controllers and the exit-crosswalk rule retain precedence. Other cities use their existing clocks. New coverage needs local ground topology and demand checks.

## Repeat the checks

Use the pinned packs in a private directory with Python, Shapely 2 and pyosmium. The default command compares the table without writing it. Only the compact timing records belong in source. To inspect a replacement, add `--emit` and redirect stdout to a private file.

```sh
OSMIUM_POOL_THREADS=1 python -IB tools/terrain/roadgates/plan.py "$PACKS" "$PBF"
blood test --release --guard -k Roadgate
```

Check a three-second clip centred on each former close approach at native scale 128. Follow the same cars through the exit and try a cold seek, adjacent pan and wider zoom. Repeat after dark for brake and lamp continuity.

| Intersection | UTC ms | Pan x, y | Directions |
|---|---:|---|---|
| Desert Inn / Eastern | 1798590039750 | 2158, −2309 | C14, C24 |
| Fremont / Maryland | 1798590060050 | −685, −3389 | C88, D630 |
| Carey / N Las Vegas Boulevard | 1798590278750 | −2174, −5497 | R31614, R33614 |
| Rafael Rivera Way / Buffalo | 1798591799450 | −1194, 5183 | D210, D441 |
| Harmon / Pecos | 1798590297150 | 4370, −1936 | D531, D999 |

Keep [the existing regional checks](REGIONALTRAFFIC.md), weekly admissions, hour rollover, both clock changes and the [release checks](ROADCHECKS.md) in the comparison. Benchmark wide views separately because a reserved route can require more predecessor work.
