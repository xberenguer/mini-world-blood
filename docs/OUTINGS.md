# Reusing guest departures

| [Walk to the plaza](https://xberenguer.github.io/mini-world-blood/#view=1798429315738,0,0) | [Back to the same car](https://xberenguer.github.io/mini-world-blood/#view=1798439789513,0,0) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798429315738,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/guest-plaza.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/guest-plaza.gif?v=vegas1" alt="Two visitors walk from the south rows toward the Sphere." width="332"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798439789513,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/guest-return.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/guest-return.gif?v=vegas1" alt="The pair retrace the path at the end of the evening." width="332"></picture></a> |

[Guest history](../src/guestlife.blood) may reconstruct twelve bookings to find one party. Each of 33 paths now keeps its [latest outing](../src/guests.blood) in memory, including empty bookings. The fixed vector adds 1,848 bytes of records and a 24-byte header on arm64.

Absolute motion time selects a slot starting at departure, or six slots later for the return. Its exact end requires a fresh lookup. Within the slot only age changes. Companions keep moving independently. Watchers, release fades on the outgoing clock and saved snapshots retain their original queries.

## Offline checks

`blood test --release --guard -k 'Held outings'` checks slot boundaries, restarts and time changes. An offline replay against `cd65313` matched 3,825,360 bookings and 9,969,120 companion samples across forward and reverse walks, both Pacific clock changes, New Year and distant jumps. At 30 Hz a forward sweep of the 33 paths fell from 147 to 1.1 µs. Large jumps with no cache hits cost 143 µs versus 142.5 originally.

All 25,296 paired frames across the tour, weather, time scrubs and calendar jumps matched on clocks, coach positions, source, view, damage, glyph keys and final pixels. Separate binaries matched 55 proof images. Three `--tour-check` runs per build had overlapping peak RSS ranges, with medians of 398.0 and 398.1 MiB.

## Renderer CPU

A paired release replay on a shared Apple silicon Mac alternated rendering order each frame. Whole-frame process CPU covers input through final pixels, excluding startup, comparisons and display. The fixed cameras and tour started at noon Pacific on December 27, 2026. Both renderers used the same maps, bus timetable and 15 synthetic aircraft reports refreshed every five seconds.

| Case | Fresh, ms/frame | Cached, ms/frame | CPU change |
| --- | ---: | ---: | ---: |
| Foreground only | 0.478 | 0.296 | -38.2% |
| Centre | 4.317 | 4.145 | -4.0% |
| West wing | 5.307 | 5.131 | -3.3% |
| Tropicana | 6.057 | 5.854 | -3.4% |
| Tour at rest | 2.351 | 2.300 | -2.2% |
| Tour in motion | 8.469 | 8.422 | -0.6% |
| Full tour | 3.880 | 3.830 | -1.3% |

All 3,150 foreground comparisons matched across seven `--frame-check` scenarios at 60 Hz, each with 30 warm-ups and 120 timed frames. The diagnostic times cached walks and checks final images against fresh bookings. Its built-in timer uses elapsed time.

Static rows use 260 frames after 10 warm-ups at 30 Hz. These and the foreground row average three paired runs. The full tour here covers the previous 15 stops, with 14,400 frames in one 480-second replay. The new 18-stop route takes 576 seconds. Only 2,880 stationary and 1,145 moving frames reach this foreground. Outer views skip these walks. Profile their visible layers separately.
