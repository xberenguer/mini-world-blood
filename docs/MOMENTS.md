# Three moments in miniature

Select a time to open the full map at that moment. Each pair keeps the same camera. The times are local to Las Vegas. For a still frame use the [offline camera](../DEVELOPMENT.md#reproduce-a-camera-view-on-linux-or-macos) and the listed millisecond value. The crop gives the width, height and position of the detail in a 2560 × 1664 frame.

| Detail | Pan X, Y | Crop | Quiet | Active |
| --- | --- | --- | --- | --- |
| Silverton, July 4, 2026 | `4195 3805` | `90x70+1240+671` | [11:00:21.568](https://xberenguer.github.io/mini-world-blood/#view=1783188021568,4195,3805) · `1783188021568` | [11:00:46.968](https://xberenguer.github.io/mini-world-blood/#view=1783188046968,4195,3805) · `1783188046968` |
| Sunset Park, April 12, 2026 | `6072 365` | `155x98+1350+734` | [08:53:59.000](https://xberenguer.github.io/mini-world-blood/#view=1776009239000,6072,365) · `1776009239000` | [08:54:04.450](https://xberenguer.github.io/mini-world-blood/#view=1776009244450,6072,365) · `1776009244450` |
| DISCOVERY, January 5, 2027 | `-1650 -2874` | `80x63+1020+839` | [12:51:53.100](https://xberenguer.github.io/mini-world-blood/#view=1799182313100,-1650,-2874) · `1799182313100` | [12:51:50.000](https://xberenguer.github.io/mini-world-blood/#view=1799182310000,-1650,-2874) · `1799182310000` |

## Silverton

<a href="https://xberenguer.github.io/mini-world-blood/#view=1783188021568,4195,3805"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/silver-tray.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/silver-tray.gif?v=vegas1" alt="A walker reappears at the Silverton pool with a tray." width="475"></picture></a>

[Follow the guest](https://xberenguer.github.io/mini-world-blood/#view=1783188021568,4195,3805)

Find the pale green walker near (1282, 701) on the south deck. The guest crosses the same point empty-handed and then carrying a pale tray with an orange accent. The [summer program](SILVERTON.md#timetables-and-weather) gives the food service hours. The [walk](../src/silverpool.blood) uses the first full circuit after food service opens. The detour, 4.6-second stop under cover and tray are illustrative.

## Sunset Park

<a href="https://xberenguer.github.io/mini-world-blood/#view=1776009239000,6072,365"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/pond-start.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/pond-start.gif?v=vegas1" alt="A small racing boat throws spray around the first turn." width="496"></picture></a>

[Watch the starting turn](https://xberenguer.github.io/mini-world-blood/#view=1776009239000,6072,365)

Start with clear water. Follow the quickest boat around the upper left bend near (1381, 767). The [wake](../src/pondink.blood) opens on the outside of the turn. Compare the straight at `1776009248900` and the opposite bend near (1470, 800) at `1776009253700`. The [08:54 Sport Hydro results](https://namba19.liverc.com/results/?id=6671088&p=view_race_result) record six boats with one timed lap each. The [replay](SUNSET-MODELS.md#race-records) starts at second zero of the posted minute. Lanes, turn positions and spray are estimates.

## DISCOVERY

<a href="https://xberenguer.github.io/mini-world-blood/#view=1799182310000,-1650,-2874"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/school-wave.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/school-wave.gif?v=vegas1" alt="The last pair in a school group step toward the yellow coach." width="475"></picture></a>

[Replay the school group](https://xberenguer.github.io/mini-world-blood/#view=1799182310000,-1650,-2874)

Look just right of the yellow coach near (1058, 867). The last pair slows at the bend and holds from 12:51:48.304 to 12:51:50.104. At `1799182312000` the pair is stepping toward the door. In the quiet frame the pair has boarded and the door remains open. Other museum visitors can still pass.

The museum offers [school visits](https://discoverykidslv.org/educators/field-trips/). The [calendar and route notes](DISCOVERY.md#getting-there) explain the school terms and Promenade Place approach. The [coach](../src/discoverycoach.blood), bay, nine parties, stop time and 1.8-second pause are simulated. The museum has supplied no pickup procedure in these sources.

## Reproduce the pairs

Use a prepared private directory with the native projector, matching `strip.png`, `margins.png`, `south.bin`, `north.bin`, `valley.bin` and `sun.bin`. Each successful call replaces `view-proof.ppm`. This Bash example checks success and saves the original before the next call. ImageMagick is optional for a nearest-neighbor enlargement. Keep the images local.

```bash
(
  set -e
  output=$(mktemp -d ./moments.XXXXXXXX)
  save_moment() {
    ./projector --view-proof "$2" "$3" "$4"
    cp view-proof.ppm "$output/$1.ppm"
    if command -v magick >/dev/null
    then
      magick "$output/$1.ppm" -crop "$5" +repage -sample 800% "$output/$1.png"
    fi
  }
  save_moment deck-out 1783188021568 4195 3805 90x70+1240+671
  save_moment deck-back 1783188046968 4195 3805 90x70+1240+671
  save_moment pond-clear 1776009239000 6072 365 155x98+1350+734
  save_moment pond-turn 1776009244450 6072 365 155x98+1350+734
  save_moment coach-wait 1799182310000 -1650 -2874 80x63+1020+839
  save_moment coach-aboard 1799182313100 -1650 -2874 80x63+1020+839
  printf '%s\n' "$output"
)
```
