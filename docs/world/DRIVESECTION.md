# Start partway along I-15

A section places the car directly on the measured highway at a chosen
time. It makes no claim about a trip across any earlier road closure.
The section ends at the usual Civic Center destination. Its clock,
playback and weather start at the selected origin. Distances always
refer to the [full surveyed route](I15ROUTE.md).

For example, compare two points two metres apart near Mountain Pass at
18:32:20 PDT on September 2, 2023. Each independent camera reads the
same 01:32 UTC radar scan on September 3. The 1 km grid changes from
7.20 mm/h to 0.00 mm/h. The cell boundary does not establish a sharp
rainfall change over two metres.

[Open the wet cell](https://xberenguer.github.io/mini-world-blood/drive/#section=1693704740000,85415950,0,3500,wx) · [Open the adjacent dry cell](https://xberenguer.github.io/mini-world-blood/drive/#section=1693704740000,85417950,0,3500,wx) · [Continue 30 seconds](https://xberenguer.github.io/mini-world-blood/drive/#section=1693704740000,85415950,30000,7000,wx)

```sh
./projector --drive-section 1693704740000 85415950 0 3500 --weather
./projector --drive-section 1693704740000 85417950 0 3500 --weather
./projector --drive-section 1693704740000 85415950 30000 7000 --weather
```

The arguments are UTC milliseconds **at the origin**, route millimetres
in 1–427,323,739, elapsed milliseconds and zoom in thousandths.
The last example continues the first section for 30 seconds.
As for the full [drive](DRIVE.md), historical access controls require
the shipped replay and an explicit weather request. Controls ahead
remain in force. The reader rejects a section that would start within
an active stop or its braking approach. A section beyond a closure
does not inherit time spent waiting upstream.

## Where an observation ends

Keep the camera on the same road section and open [the final valid
millisecond](https://xberenguer.github.io/mini-world-blood/drive/#section=1693705320000,85415950,0,3500,wx).
The rain estimate still reads 7.20 mm/h. [One millisecond later](https://xberenguer.github.io/mini-world-blood/drive/#section=1693705320001,85415950,0,3500,wx)
the ten-minute limit has passed. The remaining satellite measurement
still reports 100% cloud. Rainfall is now unknown. The same distinction
applies to a [measured zero](https://xberenguer.github.io/mini-world-blood/drive/#section=1693092720000,85415950,0,3500,wx)
and the [first moment without it](https://xberenguer.github.io/mini-world-blood/drive/#section=1693092720001,85415950,0,3500,wx).

Drive, trip and section links restore their camera, clock and bundled
weather selection on the same page, including through Back and Forward.
Local CSV files and live requests are never stored in these links.

## Shared clock and browser request

The distance clock uses the same speed stations and integrates the
fraction of the first interval before subtracting that time from every
station. This keeps a sub-metre origin precise, including when elapsed
time is zero. An origin exactly at an ordinary stop begins at its first
arrival. Earlier stations cannot be played. Changing the origin, UTC
time or applicable replay rebuilds the timetable.

The seven browser request words and frame response retain their size.
Modes 0 and 1 remain full-route elapsed and distance seeks. For a
section use the negative origin in millimetres as the mode. A
nonnegative position means elapsed milliseconds. For a distance seek
encode the absolute route millimetres as `-target-1`. Clamp backwards
time steps to zero before encoding. Distance seeks before the origin
return elapsed zero. The response reports section elapsed and total
milliseconds, and absolute route millimetres. A normal request restores
the through timetable.

Run `blood test --engine native --release --guard -k "Independent drive section"`
for the section clock, control boundaries, signed requests and CLI.
