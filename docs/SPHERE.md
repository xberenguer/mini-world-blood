# Sphere playback

By default, the browser and both desktop hosts run the same [simulated Sphere show](../src/dome.blood) in Blood. Its [program](../src/domeclock.blood) uses the selected Las Vegas clock, with seasonal cues, a New Year countdown and light reflected on the plaza. These animations are original illustrations. They do not report what the venue is showing.

A valid local `xoled.bin` takes priority on desktop. If the file is missing or fails validation, playback returns to the simulated program.

## Optional local playback

The local pack uses individually reviewed stills and short video segments from actual displays. The [official partnership gallery](https://www.thesphere.com/partnerships/gallery), [XO Art](https://www.thesphere.com/xo-art) and [Sphere Studios](https://www.spherestudios.com/work/exosphere-art) identify the works. Verify that a photograph shows the installation and distinguish its capture date from upload time. A mockup, an old filename or a title alone cannot establish what appeared on the surface.

The [renderer](../src/localled.blood) samples the photographed curvature, masks off the skyline and foreground, and derives both reflected pools from the same frame. Each crop is 64 × 58 RGB samples before conversion to printable cells. Lettering can disappear at this size.

The order, the 15-second holds for stills and short fades are simulated. Motion excerpts run once at their measured speed with eight source samples per second. All seeking uses the selected motion clock, including reverse and reset. There is no live programming feed.

## Building a local pack

Use your own reviewed, permitted source images. Prepare a tightly registered 64 × 58 RGB24 frame or a headerless sequence of up to 480 frames at 8 fps. Place the center near (32,30), radius 31, leaving the physical base below the visible lower boundary. Check at least the first, middle and last frames against the curved mask.

Keep a private JSON array with one object per work. Each has a unique positive integer `id`, `title`, `source` URL, relative `file`, `fps` (0 for stills), `sha256` of the reviewed raw pixels and `verified` set to true after inspection. Use stable IDs even when a web gallery reorders its cards. Do not put source files or the local manifest in the public tree.

```sh
python3 tools/pack_sphere.py /path/to/manifest.json /path/to/staging/xoled.bin
```

The [packer](../tools/pack_sphere.py) rejects changed pixels, duplicate IDs and inconsistent frame sizes. It writes atomically. The player checks the LED2 directory and CRC32C before use. Limits are 512 works and 32 MiB. Stage the pack beside the executable, inspect playback, then restart with the verified files. Media and packs are excluded from the source release.
