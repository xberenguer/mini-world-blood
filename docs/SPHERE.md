# Sphere playback

The desktop plays reviewed motion from recordings of the real display. There is no live schedule feed. The [partnership gallery](https://www.thesphere.com/partnerships/gallery), [XO Art](https://www.thesphere.com/xo-art) and [Sphere Studios](https://www.spherestudios.com/work/exosphere-art) help identify the works. Verify the installation, the actual source edit, any camera moves and the timing of each clip. Record the capture date separately from its publication date.

The [renderer](../src/localled.blood) reads a registered 64 × 58 RGB frame. Its curved mask protects the skyline and foreground. The two pools below the screen reflect that frame's average color. Lettering can disappear in the final printable characters. This preview branch uses an original simulated light show when there is no valid pack. Public builds contain no recorded media. The simulation makes no claim about the actual show at that time.

## January 6 arrivals

The [CES visitor guide](https://www.ces.tech/lenovo) lists a 14:30 queue opening and 15:30 showcase on January 6, 2027. The [keynote schedule](https://www.ces.tech/keynotes/) gives 17:00–18:30 Pacific. The [parking model](../src/spherepark.blood) lets the earliest group reach the venue up to 150 minutes before the keynote. Vehicles keep their original bays and departure order. The share of early vehicles, arrival positions and walking times are estimates. This schedule has no effect on exterior video.

## Local motion pack

Prepare silent recordings that you have permission to use, keeping every source exposure in order. Export headerless 64 × 58 RGB24 video with the center near (32,30) and the cap radius near 31. Check the crop throughout, especially at edits, then watch at actual display scale. Reject camera shake masquerading as animation, stills, slideshows and incomplete sequences.

Keep the manifest and all files private. Each item in the JSON array needs the following fields.

| Field | Meaning |
| --- | --- |
| `id` | Unique positive 32-bit integer, stable across gallery reorderings |
| `title`, `source` | Work title and URL for the actual recording |
| `file` | Path to raw video beneath the manifest directory |
| `fps` | Integer or exact fraction string, e.g. `"24000/1001"` |
| `sha256` | SHA-256 of the reviewed RGB bytes |
| `verified`, `motion_reviewed` | Set both to `true` only after review |

```sh
python3 tools/pack_sphere.py /path/to/manifest.json /path/to/staging/xoled.bin
python3 -m unittest discover -s tools -p 'test_pack_sphere.py'
```

The [packer](../tools/pack_sphere.py) writes atomically. The LED3 directory records the ID, exposure count and exposure length in ticks of a 120 kHz clock. The limits are 512 works and 64 MiB total. The player accepts exact rates from 8 to 60 fps on that clock. It rejects incomplete frames, bad checksums and a second of identical screen samples. Pixel changes alone cannot establish that motion is genuine. Older LED2 clips can still play at 8 fps when every clip passes the same motion checks. Rebuild older mixed packs before upgrading.

Playback follows ascending IDs and cuts directly between recordings at their actual duration. Order and repetition are local choices. The motion clock supports reverse, hold and reset without keeping an independent video cursor. Inspect a full cycle, including every boundary, before installing the pack beside the executable.
