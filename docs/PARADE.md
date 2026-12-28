# Nine evenings on Park Centre Drive

Four pairs of brown horses lead a red wagon up the diagonal street.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797646076000,-9728,3780"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/parade.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/parade.gif?v=75324cd" alt="The holiday parade passes rows of spectators below Las Vegas Ballpark." width="675"></picture></a>

[Catch the wagon](https://xberenguer.github.io/mini-world-blood/#view=1797646076000,-9728,3780) · December 18 was the only night with this visiting team.

Choose **West valley → Las Vegas Ballpark** on the matching
[Summerlin survey](SUMMERLIN.md). Look below the field for a diagonal
line of color moving up and to the left. Pan `-9728 3780` and use
whole cells `244 143 40 24` for a closer look. For a short replay,
start with December 18 at 6:07:56 PM and advance 30 frames at 800 ms
each.

| Local time in 2026 | UTC milliseconds | Look for |
| --- | --- | --- |
| December 18 at 5:47:30 PM | 1797644850000 | Early spectators along the two curbs |
| December 18 at 6:07:56 PM | 1797646076000 | Brown team and red wagon at the upper left of the procession |
| December 19 at 6:07:56 PM | 1797732476000 | Gold lead float instead of the team |
| November 27 at 6:07:56 PM | 1795831676000 | Quiet street on Black Friday |
| December 18 at 6:24 PM | 1797647040000 | Halfway through the modeled dispersal |
| December 18 at 6:30 PM | 1797647400000 | Route clear |

## Dates and evidence

[Downtown Summerlin's November 11 announcement](https://summerlin.com/from-a-little-holiday-magic-to-a-las-vegas-tradition-the-story-behind-the-downtown-summerlin-holiday-parade/)
puts the parade on Park Centre Drive at 6 PM each Friday and Saturday
from November 20 to December 19, 2026 except Black Friday. That gives
November 20, 21 and 28 plus December 4, 5, 11, 12, 18 and 19. The
[holiday program](https://summerlin.com/celebrate-the-holidays-at-downtown-summerlin/)
mentions floats, performers and staged snow. No yearly repeat is assumed.

On December 18 alone the [organizer announced a visiting team](https://thewarrengrouplv.com/downtown-summerlin-announces-special-appearance-by-the-world-renowned-budweiser-clydesdales-presented-by-nevada-beverage/)
of eight Clydesdales and a red, white and gold wagon at the front.
[FOX5 also reported that date](https://www.fox5vegas.com/2026/12/10/budweiser-clydesdales-visit-south-point-holiday-celebration/).
These are scheduled appearances. The renderer has no attendance feed,
on-site observations or cancellation service.

A [local viewing guide](https://nvmoms.com/downtown-summerlin-holiday-parade/)
describes a south-end start, an early wait and 15 to 20 minutes of
activity in earlier years. The simulation uses a northbound walk and
an 18-minute passage. Spectators gather from 5:35 PM and leave by
6:30 PM. Starts beyond 6 PM, group sizes, formation, colors, animated
lamps and exact start and finish points are modeled. The flurries
belong to the parade. Wind drifts them toward the curb and rain
reduces them and the crowd without changing the published dates.
Sources checked December 28, 2026. Recheck the organizer before
adding a different season.

## Street and rendering

The [event listing](https://www.outgoing.world/activity/downtown-summerlin-holiday-parade-704ffb69e235)
places the route between Sage Park Drive and Rosemary Park Drive.
The December 26 [OpenStreetMap survey](https://www.openstreetmap.org/copyright)
has two connected sections at the shopping centre. Follow
[way 348127360](https://www.openstreetmap.org/way/348127360) north
past the Promenade and [way 898017003](https://www.openstreetmap.org/way/898017003)
from Marketwalk Place to Rosemary Park Drive. The 270.3 m centreline
agrees with the ten map nodes to within 0.1 m. This describes a fit
to those nodes. The real road and its survey may differ.

The simulated seven groups allow clearance at both ends. A bright
wagon and four pairs of brown marks replace the usual gold lead light
on December 18. The team is tiny at this scale. Watch for the switch
in color and length. Each dancer steps to the side, and white specks
fall near two floats. Both lines of spectators leave gaps for the
Promenade and Marketwalk crossings. The Summerlin mask clips marks
behind roofs. The procession stays below the ballpark in this view.
No baseball date, road routing or camera position changes.

Six daylight patches tie the activity to the checked street. If a
survey replacement changes a patch, check all ten map positions and
street openings before updating the registration. There are no
additional files or retained actors at runtime.

## Checks

Use `blood test --release --guard -k "Park Centre parade"` and
`./projector --ascii-check` with matching Summerlin and illustrated
layers. The illustrated run checked 256 frames and the public
survey replay matched 100 pairs of cached and fresh frames including
held views, one-sample pans, reverse jumps and quiet dates. The
peak formation took about 0.15 ms per foreground draw in one local
release probe, excluding the rest of the district and final glyph fit.
The next candidate is an ordinary neighborhood activity with its own
seasonal calendar.
