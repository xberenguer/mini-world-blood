# Sphere playback

The desktop plays reviewed motion from recordings of the real display. There is no live schedule feed. The [partnership gallery](https://www.thesphere.com/partnerships/gallery), [XO Art](https://www.thesphere.com/xo-art) and [Sphere Studios](https://www.spherestudios.com/work/exosphere-art) help identify the works. Verify the installation, the actual source edit, any camera moves and the timing of each clip. Record the capture date separately from its publication date.

The [renderer](../src/localled.blood) reads a registered 64 × 58 RGB frame. Its curved mask protects the skyline and foreground. The two pools below the screen reflect that frame's average color. Lettering can disappear in the final printable characters. Without a valid local pack, the base surface remains visible. Public builds contain no media or substitute show.

## Dated parking and pedestrian activity

The [venue calendar](https://www.ticketmaster.com/sphere-tickets-las-vegas/venue/189524) and event announcements supply local starts. The December 27 review includes daily bills from December 26, 2026 through February 14, 2027, then [46 selected dates through May 31](../src/spherepark.blood#L524), with 75 film starts and 34 stage starts in that later period. The [March 26–27 additions](https://www.sphereentertainmentco.com/eagles-live-in-concert-at-sphere-due-to-demand-more-shows-added-friday-march-26-saturday-march-27/) and both [April 4 performances](https://www.thesphere.com/shows/oprah-winfrey) are separate bookings. The April 2–4 engagement uses two hours. Other stage visits use an estimated 135 minutes unless a specific duration applies. Films use 75 minutes.

A car can return with the same paint and occupants on another scheduled date. The arrivals, seats in each vehicle, parking and walks are estimates. There is no assumed film on an unlisted date. January 5 has an empty public bill. The December 31 concert carries its last departures into January 1. A performance time controls arrivals only. The LEDs use a separate local recording playlist.

## January 6 arrivals

The [CES visitor guide](https://www.ces.tech/lenovo) lists a 14:30 queue opening and 15:30 showcase on January 6, 2027. The [keynote schedule](https://www.ces.tech/keynotes/) gives 17:00–18:30 Pacific. The [parking model](../src/spherepark.blood) lets the earliest group reach the venue up to 150 minutes before the keynote. Vehicles keep their original bays and departure order. The share of early vehicles, arrival positions and walking times are estimates. This schedule has no effect on exterior video.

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
