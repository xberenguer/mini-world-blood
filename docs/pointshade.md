# South Point daylight

<a href="https://xberenguer.github.io/mini-world-blood/#view=1782054000000,6428,4736"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/point-shadow.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/point-shadow.gif?v=vegas1" alt="The South Point tower shadow clears the pool and crosses the lower roof during a summer day" width="735"></picture></a>

[Open the 8 a.m. view](https://xberenguer.github.io/mini-world-blood/#view=1782054000000,6428,4736) · Watch the turquoise pool emerge below the tower. Each second of this June 21 time lapse spans one hour.

The hotel uses its existing surveyed footprints and measured roof heights.
The ground grid retains hidden casters, including the lower tiers of the
hotel. Only visible top faces, including the pool and paving, receive the
local shadow. Streets and open lots remain outside this pass.

Each projected height unit represents 1/0.55 metres. The sweep converts
the shared solar displacement to world half-samples and follows its longer
axis. Two rays per tap carry the farthest shadow tip across gaps. Comparing
the tip with the receiver at its own height shortens a shadow on a raised
roof. The last tap fades over one sample. Cloud cover and low sun soften
direct light, while the night palette and room lights remain independent.

The four camera phases use the existing complete-character guards. The
ground pass changes only the daylight taps inside each permitted footprint.
A wall adjoining a roof retains its own color. The resulting samples go
through the ordinary printable ASCII renderer.

## Sharing the mask with foreground details

`point_ground` paints the guarded ground. For a frame that also draws
the native accents, `point_ground_mask` takes the same arguments, paints
the same ground and returns the projected shadow coverage. The renderer sends this
slice through `point_foreground` to `point_facade` for that frame. It uses
`point_accent_day(edge, shade)` in both places where the facade reads
`edge.tone.day`. Keep the night color and lamp blend unchanged. An
empty slice gives the original daylight color.

## Rendering checks

<a href="https://xberenguer.github.io/mini-world-blood/#view=1782068400000,6428,4736"><img src="https://xberenguer.github.io/mini-world-blood/gallery/point-crown-day.webp?v=vegas1" alt="A sunlit turquoise pool below the South Point hotel wings at local noon" width="735"></a>

[Jump to noon](https://xberenguer.github.io/mini-world-blood/#view=1782068400000,6428,4736) · Compare the pool with the first frame above, when most of it lies in shade.

Run the Blood tests filtered by `South Point shade`. Compare the June 21,
2026 views at camera (6428, 4736) and repeat one half-step right, up and
diagonally. The coordinates below are world half-samples.

| Pacific time | Unix milliseconds | Expected result |
| --- | ---: | --- |
| 08:00 | 1782054000000 | The tower shades the pool near (7600, 5646). |
| 12:00 | 1782068400000 | The pool brightens and the crown stays lit. |
| 16:00 | 1782082800000 | The shadow reaches the casino roof near (7666, 5585). |

Check the warm and clean redraws at (4901, 4400) with the hotel partly
offscreen. Compare clear and overcast skies, then scrub across sunset,
reverse and release. Watch the paving, pool highlights and roof seams for
a stationary second shadow or a jump during the camera change.
