# I-15 night crews

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798444170000,620,894"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/worktruck.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/worktruck.gif?v=75324cd" alt="Two workers in lime vests move between an amber truck and a pavement cutter beside northbound traffic." width="720"></picture></a>

[Find the detector crew](https://xberenguer.github.io/mini-world-blood/#view=1798444170000,620,894) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/worktruck-view.webp?v=75324cd) · Dec 27, 2026 · 11:49:30 PM

This December shift is simulated. Compare [the parked truck at setup](https://xberenguer.github.io/mini-world-blood/#view=1798443920000,620,894) with [the same stretch after clearance](https://xberenguer.github.io/mini-world-blood/#view=1798457400000,620,894).

Look along northbound I-15 between Tropicana and Flamingo. The white cab and amber service bed face northwest. Follow the two lime vests above the truck. One worker brings cable from the cab while the other guides a small pavement cutter under a cool work light.

[NDOT's September 10, 2025 notice](https://www.dot.nv.gov/Home/Components/News/News/8538/395) scheduled the northbound reduction to two lanes for pavement loop detector installation, from 8 p.m. on September 11 to 6 a.m. on September 12 Pacific. The existing [road calendar](../src/closures.blood) represents the reduction by diverting lane 5 and leaving two northbound through positions. Its later maintenance windows are simulated. The equipment, positions, people, timing within a shift and vehicle movements are illustrative on **all** dates.

## Where to look

Use a build that includes the crews. Pan is in display pixels from Home. The second crew requires the southern map. Local times are Pacific.

| Date and time | Pan | Unix ms | Watch for |
| --- | --- | ---: | --- |
| Sep 11, 2025 at 8:04:30 p.m. | `0,0` | `1757646270000` | Archived reduction. Follow the diagonal near the bottom of Home. |
| Dec 27, 2026 at 11:45:20 p.m. | `620,894` | `1798443920000` | Simulated setup. Parked truck and low steady amber markers. |
| Dec 27 at 11:49:30 p.m. | `620,894` | `1798444170000` | Both workers and the task lamps just north of the Tropicana overpass. |
| Dec 28 at 1:34:30 a.m. | `440,780` | `1798450470000` | The southern equipment is idle. Follow the freeway northwest to the second team. |
| Dec 28 at 1:40:30 a.m. | `440,780` | `1798450830000` | The northern crew takes its break while the southern team is working. |
| Dec 28 at 3:30 a.m. | `620,894` | `1798457400000` | The equipment has cleared. |

## Rendering and checks

<details>
<summary>Crew timing, lane clearance and replay checks</summary>

[The crews](../src/interstatecrew.blood) appear only inside a qualifying shift. The first and last minute are parked, with the same 8.5-second edge fade as the amber markers. The teams have staggered two-minute stops near mid-shift. Their motion and work lights ease in and out over 12 seconds.

The upper site follows lane 5 across the widening median. The lower site follows the [continuous northbound route](VALLEYROADS.md) 88 traffic samples from the join, with the same survey visibility and portal attenuation as the cars. Older maps without that route use the existing closed stream at metre 3900 of the [south road](SOUTHROADS.md). Each site follows its traffic clock, including during a dial hold and release. The two motion samples blend against the same ground. All marks enter the shared printable ASCII pass. Dispatch, following distances, lane closures and the parallel travel stream are unchanged.

Run `blood test --release --guard -k 'I-15 detector'` for [offline tests](../src/interstatecrewtests.blood) of both dates, the parked and moving stages, bridge cover, camera alignment, redraws, clock changes and printable output. To inspect motion, take 80 frames 200 ms apart. Use the archived Home time with cell crop `284 200 33 17` or the simulated working time at `620,894` with crop `246 118 33 17`. A wider view at `440,780` and crop `195 89 124 64` includes both teams.

A local Apple silicon release test used the prepared public district at Home, `620,894` and `630,1668`. It restored the ground between samples, advanced motion by 41 ms, warmed up 25 frames and timed 300 frames per case. In two runs the median time for the active crews plus an uncached ASCII foreground refit was 31–32 µs at Home, 55–56 µs for both crews and 27 µs for the southern site alone. The off-shift check took under 1 µs before the common refit. These figures cover the overlay on a fixed background. They exclude the rest of the city and presentation.

</details>
