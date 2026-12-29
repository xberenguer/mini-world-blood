# Resorts World glass and LED walls

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437930000,-400,-880"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rw-glass-night.webp?v=vegas1" alt="Dim windows and a red roofline run along the curved bronze facade of Resorts World" width="744"></a>

[Open the tower after dark](https://xberenguer.github.io/mini-world-blood/#view=1798437930000,-400,-880) · The west tower plays a 130-second film of moving lights. Look for room lights through the openings. The east return has its own independent input.

The [2026 fact sheet](https://www.rwlasvegas.com/wp-content/uploads/2026/02/03.2026-Fact-Sheet.pdf#page=2) lists two separate building displays, 100,000 square feet on the west tower and 19,000 on the east. The [exterior specifications](https://www.rwlasvegas.com/wp-content/uploads/2025/03/CCW-00054-Update-Convention-Branding-Guide.pdf#page=3) give the west wall 2,069 × 1,788 LEDs at 50 mm pitch, about 340 × 294 feet. The east wall is about 64 × 300 feet. [Enclos](https://enclos.com/project/resorts-world-las-vegas/) describes the bronze curtain wall.

## West wall in motion

A pulse opens into spinning rings, three lanes of traveling lights, a rising arc, folding chevrons and five mint blocks. The [built-in film](../src/westfilm.blood) draws 23 × 25 color samples at 25 frames per second on the city clock. The renderer fits them to the curved facade, leaves 96 openings clear and converts the scene to printable ASCII. No extra download is needed with the registered northern map.

[Watch the enlarged blocks](https://github.com/xberenguer/mini-world-blood/releases/download/vegas-west-wall-20261229/west-preview.mp4) · [Download the silent movie, wall pack and checksums](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-west-wall-20261229)

This original animation is an artistic interpretation. The venue’s current advertising schedule is unknown. To rebuild all 3,250 exposures independently, run `python3 tools/motion/west.py new-directory` with NumPy and FFmpeg. The [generator](../tools/motion/west.py) needs no footage. Its decoded RGB stream has SHA-256 `46ba836336a42e10530dc2fa2e2463f6d62e5e7a42d4397933c220fd849ae8bd`.

## Separate animated walls

On the connected desktop, the native [Blood player](../src/westfilm.blood) uses two independent sequences. The west wall runs a 130-second, 23 × 25 animation. The slender return wall runs a separate 30-second, 2 × 25 animation. Both advance at 25 exposures per second on the same selected clock in street and wide views. The colors and movement are original artwork. They make no claim about what is on the real screens today. A frame check covers both sides of the loop, including the narrow return wall.

## Optional recorded motion

The West and East walls have independent video inputs. A video made for one wall never substitutes for the other. The [West Tower supplier](https://strinkovisualdesign.com/) documents a Tekion takeover designed for this screen. The available creative has 3,898 frames at 30 fps. Its campaign date is unverified. A replay of the commissioned work makes no claim about today's schedule. [TiVo](https://www.linkedin.com/posts/tivo_ces2026-tivo-contentdiscovery-activity-7416599891713564672-HMBd) and [Samsung](https://biz.chosun.com/en/en-it/2026/01/04/DZL5GYQ3ORCWTIEGJZLJHIUT3Q/) photographs inform the layout only.

The [player](../src/wallmedia.blood) follows the selected motion clock, with the same 120 kHz precision as the [Sphere](SPHERE.md). On the connected desktop, a missing or invalid recording selects that wall’s own drawn animation. In the [public west-wall release](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-west-wall-20261229), the west loop runs by default and the east wall shows glass and rooms until it has a matching input. A black sample in a valid recording remains black. The display mask keeps the architectural glass, roof markers and rooms outside the active area.

## Private input

<details>
<summary>Preparing a private recording for a registered wall</summary>

Prepare a permitted silent recording registered to the actual screen. Each headerless RGB24 frame is 23 columns by 25 rows for the west wall or two by 25 for the small visible east return. For the west, the 23 sample centers along the curved face are at 24, 83, 143, 202, 261, 321, 376, 421, 466, 511, 556, 600, 645, 688, 723, 758, 793, 828, 863, 899, 934, 969 and 1004 decimetres along a 1036 decimetre arc. Average light between the midpoints of neighboring samples. Retain all original exposures.

Create a private JSON object with `face` (west or east), `source` (recording URL), `title`, `file` (relative to the manifest), `sha256` (reviewed RGB sequence) and exact `fps`. Only after watching the complete moving sequence and inspecting its registration, set `verified`, `motion_reviewed` and `complete` to true. Use [pack_wall.py](../tools/pack_wall.py) to create the local pack. Keep media and manifests outside the repository.

```sh
python3 tools/pack_wall.py /path/to/west.json /path/to/staging/rwwest.bin
python3 tools/pack_wall.py /path/to/east.json /path/to/staging/rweast.bin
```

The RWM1 header stores wall ID, exposure count and ticks per frame in little endian. The exact RGB samples follow, then CRC32C. The 32 MiB size limit applies to each wall. Validation rejects a second of unchanged visible samples, including motion confined to mesh openings. This is a guard against freezes. Compression noise can pass the check, so human review is still essential.

</details>

## Camera and registration

<a href="https://xberenguer.github.io/mini-world-blood/#view=1782068400000,-400,-880"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rw-glass-day.webp?v=vegas1" alt="The curved bronze Resorts World tower above its podium in full daylight" width="744"></a>

[Compare the west face at noon](https://xberenguer.github.io/mini-world-blood/#view=1782068400000,-400,-880) · Follow the curve from the broad left face to the narrow return at the right edge.

[Way 316303708](https://www.openstreetmap.org/way/316303708) supplies the footprint and height. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The map projects the 205.4 m tower to 113 half-samples in height. The roof and two samples of the glass must match the reference survey before painting.

The west face follows the curve from x 350 through 372. Its 25 rows include 96 openings where the windows remain visible. Only a narrow strip of the east face appears at x 429 and 430 from this angle. Both panels follow exposure through dusk. The separate roadside sign and low building have different positions. A photograph of one does not justify moving its advertisement onto another.

At pan (−400, −880), check the west frame, visible east return, roof trim and foreground. Advance a half-step in each direction and clip the corner at (745, −159). The mask should stay on the building, preserve preceding light passes and leave the podium clear. Run the Resorts World tests and the final printable frame check.

## Projection limits

The low building has a separate wraparound screen. In this view the plausible footprint falls on podium roof near the join to the central illustration. There is no reliable match for an exposed vertical surface, so that screen stays out. The estimated transmission of the bronze glazing keeps room lights dimmer than the LEDs.
