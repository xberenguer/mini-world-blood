# Sphere playback

## Local wallpaper, December 28

After BEPIS, Ohio crosses the glass three times from left to right. The next leading shore appears as the previous one leaves. The centers pass at 10.2, 28.8 and 47.4 seconds. At 57.4 seconds the third pass gives way to Flushed. The coast still moves 12 degrees per second. The water, clouds and glint keep one continuous clock throughout.

The figures and links below describe the published gallery. Its timing can differ from this local edition.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437517000,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/flushed.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/flushed.gif?v=vegas1" alt="The illuminated face on the Sphere changes expression above the parking lot." width="480"></picture></a>

[Replay Flushed](https://xberenguer.github.io/mini-world-blood/#view=1798437517000,0,0) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/flushed-view.webp?v=vegas1) · [Browse every design](SPHERE-SHOWS.md). Blood draws this simulated show.

[Flushed](https://xberenguer.github.io/mini-world-blood/#view=1798437512000,0,0) · [Crying](https://xberenguer.github.io/mini-world-blood/#view=1798437558000,0,0) · [Play BEPIS](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,0,0) · [56 simulated designs](SPHERE-SHOWS.md) · [Watch the last nine seconds of the year](https://xberenguer.github.io/mini-world-blood/#view=1798790391000,0,0)

On macOS, Linux and the web, the lights come on automatically. Blood draws the changing faces, moving surfaces and reflections, then fits the scene to the same printable characters as the city. With the same files loaded, the same instant in the regular rotation gives the same design.

## Two expressions

Look for the yellow face in the upper right of the Home view. The two illustrated performances are parodies. The schedule and the gestures are authored for this city.

| Start here | What to watch |
| --- | --- |
| [Flushed](https://xberenguer.github.io/mini-world-blood/#view=1798437512000,0,0) | The eyelids lift, the eyes dart sideways and the cheeks turn pink. The head follows the gaze. After 46 seconds, the smile falters. |
| [Crying](https://xberenguer.github.io/mini-world-blood/#view=1798437558000,0,0) | The blush fades. Two broad streams run off the glass. The face catches its breath. Only the second cry fills the dome. |
| [Watch the water settle](https://xberenguer.github.io/mini-world-blood/#view=1798437591000,0,0) | Watch the lettering turn as the pool drains into the moving blue band. The same reel carries on under clear glass. |

The [face renderer](../src/reactions.blood) turns one spherical surface. It samples the [blushing](../src/flushed.blood) and [crying](../src/crying.blood) expressions at the selected time. [The water](../src/tearpool.blood) stays level as the head tilts. The two expressions share a pose at their boundary. There is no blackout between them or at the water transition. With no local recordings, the end of the book blends into a turning Earth.

## BEPIS

| [The can](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,0,0) | [The splash](https://xberenguer.github.io/mini-world-blood/#view=1798437594600,0,0) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798437600000,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/bepis.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/bepis.gif?v=vegas1" alt="A red and blue can fills the simulated Sphere." width="332"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798437594600,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/bepis-water.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/bepis-water.gif?v=vegas1" alt="The red front gives way to a rush of blue." width="332"></picture></a> |

The public illustrated edition plays a cola parody automatically. Watch the ice give way to a pull tab, then follow the pour into a stadium and a cascade of cherries. At the end the letters spin past the viewer. The [reference spot](https://www.youtube.com/watch?v=FEDieQ3WEso) was published in February 2024. BEPIS is an unofficial, relettered ASCII interpretation. Its place in the cycle is simulated. There is no live schedule feed.

The [drawing book](../src/bepis.blood) contains 2,699 printable grids at 30 frames per second. The camera movement is registered against the curved display. Each drawing has 64 columns and 58 rows. A character picks a color from a 95-entry palette. The [glass and reflections](../src/localled.blood) are drawn into the city before the final 5 × 7 character pass. Small lettering can merge at this scale. The book contains no audio, source video, surrounding skyline, local recordings or private maps.

The second edition restores the image to the edge of the glass. The previous packing mask left a black ring around the reel. The original 2,556 samples in each frame, the palette, reflected light and timing are unchanged. The extra 327 samples come from the same drawing before that mask was applied. The full-width artwork moves under the water as Crying ends.

The player now centers the last partial LED sample on the edge of the glass during BEPIS. A narrow blue fringe along the top and right is compared with adjacent ink from the same drawing, preserving solid blues, the lettering and the transparent margin. The visible return during the turn uses the drawing itself. Each handoff eases over six exposures. The original drawing book, motion clock, foreground mask and Ohio passes are unchanged.

The [three-second reveal](https://xberenguer.github.io/mini-world-blood/#view=1798437597000,0,0) uses the first 90 drawings of the book. The clock advances at 30 frames per second throughout. The last drawing of the reveal is already unobstructed. The existing BEPIS link lands on the next drawing, three seconds into the reel. The two faces and the book now run for about 174.97 seconds in total.

On a prepared macOS or Linux build, move any previous `bepis.txt` outside the working directory for rollback. Then run `tools/bepis.sh native .` from the project root to stage the [pinned release](https://github.com/xberenguer/mini-world-blood/releases/tag/bepis-ascii-v2) beside the local map. The helper checks both file sizes and SHA-256 digests. Pass a downloaded `bepis.txt.gz` as the last argument for offline setup. To uninstall, move `bepis.txt` out of the working directory and relaunch. The two expressions are built in. If the book is absent, the water fills the Sphere. Local recordings play next if loaded. Otherwise the water blends into Earth.

The [shared clock](../src/sphereplayer.blood) advances 4,000 ticks per drawing at 120,000 ticks per second, retaining the fractional last second across loops. A verified local pack follows the book in its existing order. Each explicit catalogue visit temporarily selects its listed show. Live time passing through the same instant never selects that visit. An undisturbed seek to the same instant with the same files is repeatable.

## Two turning globes

| Earth | Ohio |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798437693967,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/orbit-earth.webp?v=28p"><img src="https://xberenguer.github.io/mini-world-blood/gallery/orbit-earth.gif?v=28p" alt="The Americas and the Pacific rotate across the blue Sphere" width="318"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798437727967,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/orbit-ohio.webp?v=28p"><img src="https://xberenguer.github.io/mini-world-blood/gallery/orbit-ohio.gif?v=28p" alt="A single Ohio-shaped continent turns into the light" width="318"></picture></a> |
| [Replay Earth](https://xberenguer.github.io/mini-world-blood/#view=1798437693967,0,0) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/orbit-earth-view.webp?v=28p) | [Replay Ohio](https://xberenguer.github.io/mini-world-blood/#view=1798437727967,0,0) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/orbit-ohio-view.webp?v=28p) |

Earth turns once in 30 seconds. As it turns away, the Ohio mainland comes into view as a single island. The northern edge follows the Lake Erie shoreline. The island crosses the center and fades into Flushed at the right edge.

The links use the public rotation with BEPIS loaded. If the map starts before the download finishes, select the replay again once the book has loaded. On a desktop with local recordings, the globes follow those clips. Each has a 30-second slot. With no recordings, a full rotation lasts about 234.97 seconds with BEPIS or 145 seconds without it. The [56 catalogue choices](SPHERE-SHOWS.md) keep their own replays, including Turning Earth and Earth at night.

Both scenes use [Natural Earth](https://www.naturalearthdata.com/) coordinates at 1:50 million. The [world grid](../src/worldmask.blood) combines Land 4.1.0 and Lakes 5.0.0. The [Ohio outline](../src/ohiocoast.blood) follows the lakes edition of Admin 1 States and Provinces 5.1.1. Small islands and channels can disappear at this scale. The colors, clouds and lighting are illustrative.

## Dated parking and pedestrian activity

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798792546544,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/back-out.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/back-out.gif?v=vegas1" alt="A parked car backs out of the south row below the Sphere." width="460"></picture></a>

[Open the parking row](https://xberenguer.github.io/mini-world-blood/#view=1798792546544,0,0) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/back-out-view.webp?v=vegas1) · Watch the short pause before the car changes direction.

The [venue calendar](https://www.ticketmaster.com/sphere-tickets-las-vegas/venue/189524) and event announcements supply local starts. The December 27 review includes daily bills from December 26, 2026 through February 14, 2027, then [46 selected dates through May 31](../src/spherepark.blood#L524), with 75 film starts and 34 stage starts in that later period. The [March 26–27 additions](https://www.sphereentertainmentco.com/eagles-live-in-concert-at-sphere-due-to-demand-more-shows-added-friday-march-26-saturday-march-27/) and both [April 4 performances](https://www.thesphere.com/shows/oprah-winfrey) are separate bookings. The April 2–4 engagement uses two hours. Other stage visits use an estimated 135 minutes unless a specific duration applies. Films use 75 minutes.

A car can return with the same paint and occupants on another scheduled date. The arrivals, seats in each vehicle, parking and walks are estimates. There is no assumed film on an unlisted date. January 5 has an empty public bill. The December 31 concert carries its last departures into January 1. A performance time controls arrivals only. The display runs independently of parking and admissions.

## January 6 arrivals

The [CES visitor guide](https://www.ces.tech/lenovo) lists a 14:30 queue opening and 15:30 showcase on January 6, 2027. The [keynote schedule](https://www.ces.tech/keynotes/) gives 17:00–18:30 Pacific. The [parking model](../src/spherepark.blood) lets the earliest group reach the venue up to 150 minutes before the keynote. Vehicles keep their original bays and departure order. The share of early vehicles, arrival positions and walking times are estimates. This schedule has no effect on exterior video.

## What the references tell us

The [official gallery](https://www.thesphere.com/partnerships/gallery) shows examples of the exterior displays. It provides no running schedule. The game has its own drawings, paths, colors and timing. It does not stream, record or redistribute the shows. The small yellow faces are original pictograms. They interpret documented actions without copying the venue’s mascot.

| What you can see | Basis for the action |
| --- | --- |
| A nap, floating Zs and a smile on waking | [Snoozin’ and Smilin’](https://www.thesphere.com/partnerships/gallery/details?vId=873832180) and [the design team’s interview](https://neon.reviewjournal.com/?p=3312496) |
| Looking between the ground and the hotels, down at a passing train, up at a departure or over at a tee shot | [Local reporting on the movements](https://neon.reviewjournal.com/?p=3312585) and [the golf shot](https://neon.reviewjournal.com/?p=3312496). These are timed glances, independent of real vehicles. |
| A wink around sunrise, a yawn and morning coffee | [Sunrise account](https://neon.reviewjournal.com/?p=3317043), [2 News Nevada](https://www.2news.com/news/local/las-vegas-sphere-emoji-gets-official-name/article_36e7b5e0-f537-11ef-a179-df3e0aec084c.html) and [the venue](https://www.sphereentertainmentco.com/hello-my-name-is-orbi/) |
| Looking up into the night sky | [A collection of night and daytime appearances](https://www.youtube.com/watch?v=yPc84ywCaPM) |
| A sweat drop, a face sagging in the heat and sunglasses | [Review-Journal](https://neon.reviewjournal.com/?p=3312585) and [Advertising Week](https://advertisingweek.com/aw360/news/meet-orbi-the-iconic-las-vegas-sphere-emoji/8071). The summer window approximates hot afternoons. |
| Snowflakes, weekend party hat, Valentine hearts, Halloween fangs and New Year glasses | [Sphere’s account of the occasions](https://www.sphereentertainmentco.com/hello-my-name-is-orbi/). The date and weekday use Vegas time. |
| Soccer ball, popcorn, Earth at the boundary of day and night, holiday snow globe | [Campaign and art gallery](https://www.thesphere.com/partnerships/gallery) |
| Baseball stitching and October lantern | [Baseball appearance](https://www.reviewjournal.com/?p=3316863) and [the opening displays](https://www.explore.com/1354616/las-vegas-sphere-explained/). The baseball omits team marks. |
| Cubes, color fields, bubbles, a turning tunnel, coral and ribbons | [XO/Art](https://www.thesphere.com/xo-art). These use the subjects of documented works, with independent geometry. |

## Timing

When the catalogue runs on its own, [the scheduler](../src/domeclock.blood) chooses 20 different displays in each ten-minute block. Normal scenes last 21–39 seconds with a 1.6-second dissolve. Two slots are for yellow faces. The other new surfaces alternate between two groups, with occasional seasonal inserts. The date limits which ones appear on a given day. The local clock, sunrise, sunset, July 4 openings and the [last 30 seconds of the year](https://www.sphereentertainmentco.com/sphere-new-years-eve-celebration/) retain their cues.

Seeking to the same instant gives the same program. [Schedule tests](../src/domeqa.blood) check both Pacific clock changes, solar cues, duplicate scenes, seasonal windows and visible movement. [Expressions](../src/expressions.blood) and [other new surfaces](../src/exhibits.blood) use the same rendering path on Linux, macOS and the web.

## Local motion pack

Prepare silent recordings that you have permission to use, keeping every source exposure in order. Export headerless 64 × 58 RGB24 video with the center near (32,30) and the cap radius near 31. Check the crop throughout, especially at edits, then watch at actual display scale. Reject camera shake masquerading as animation, stills, slideshows and incomplete sequences.

Keep the manifest and all files private. Each recording in the JSON array needs the following fields.

| Field | Meaning |
| --- | --- |
| `id` | Stable unsigned integer from 1 through 4294967295. Zero is reserved |
| `title`, `source` | Work title and URL for the actual recording |
| `file` | Path to raw video beneath the manifest directory |
| `fps` | Integer or exact fraction string, e.g. `"24000/1001"` |
| `sha256` | SHA-256 of the reviewed RGB bytes |
| `verified`, `motion_reviewed` | Set both to `true` only after review |

## Choosing playback order

- **LED3** — A plain array of recordings keeps the original behavior. The packer sorts by increasing ID even when the input array is unsorted.
- **LED4** — Use a JSON object with exactly two fields. Put the same array in `recordings` and the desired sequence of integer IDs in `playlist`. For example, given recordings with IDs 7, 2 and 9, use `"playlist": [9, 2, 7]` to play 9 first, then 2, then 7 and return to 9. Each recording must have a unique ID and appear exactly once. The order of the `recordings` array has no effect.

The packer writes the directory and the matching blocks of frames in playback order. LED4 requires an updated reader. Keep a working LED3 pack for rollback with an older player. The updated reader still requires strictly increasing IDs in LED2 and LED3 files.

```sh
python3 tools/pack_sphere.py manifest.json staging/xoled.bin
python3 -m unittest discover -s tools -p 'test_pack_sphere.py'
```

The [packer](../tools/pack_sphere.py) writes atomically into an existing directory. Both LED3 and LED4 store the ID, exposure count and ticks per exposure in each directory row. CRC32C covers the header, directory and all frame data. The limits are 512 works and 64 MiB total. Each recording must last at least one second at a rate from 8 to 60 fps representable on the 120 kHz clock. The reader rejects incomplete frames, bad checksums and a second of identical screen samples within a recording. Pixel changes alone cannot establish that motion is genuine. Older LED2 clips can still play at 8 fps when every clip passes the same motion checks.

The clock sums exact exposure durations across mixed rates, retaining repeated recorded frames and fractional milliseconds through the wrap. Playback supports reverse, hold and reset. By default it cuts directly between recordings. Review the screen and reflections for a full cycle, including the last cut back to the first recording. Reordering can reduce a visible jump but cannot guarantee a seamless cut.

## Optional desktop cut review

Leave native fades, continuous loops, authored edits and uncertain joins alone. For an abrupt change between reviewed recordings the desktop can dim only the active picture and its reflected light. This is an optional display model. Two observed changes in a [February 2026 replay](https://www.youtube.com/watch?v=hQG8l3S8UDM&t=14s) passed through brief near-black states around 16.5 and 76.4 seconds. They do not establish a standard duration or a rule for other programs.

An optional private file named `xoled.cuts` beside `xoled.bin` applies only to its verified LED4 pack at startup. Use one byte per physical playlist row, describing the join **after** it, including the wrap. Zero preserves both sides. Use 1 for an abrupt outgoing edge with a native incoming fade, 2 for the reverse, and 3 only when both edges need treatment. Leave a single recording at zero unless its loop has a reviewed abrupt join.

Each selected side ramps over 0.2 seconds inside its own runtime. When both sides are selected they share another 0.2 seconds of dark glass, half on each side. These are modeling choices. No picture is held, replaced by another source or moved in time. Edge exposures can be hidden by the dip.

A matched review prints `Sphere · reviewed transitions matched to this playlist` at startup.

The file contains ASCII `LCT1`, the pack's four CRC32C trailer bytes, the row bytes, then a little-endian CRC32C over everything preceding it in the review file. A missing or rejected review leaves the original cuts in place. Browser uploads retain original playback. Keep review files private and recheck boundaries after any playlist change.
