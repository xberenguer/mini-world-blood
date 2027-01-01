# Caesars Palace and Flamingo lighting

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437724000,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/palace-lights.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/palace-lights.gif?v=vegas1" alt="Warm towers at Caesars Palace face the pink lights of the Flamingo entrance." width="592"></picture></a>

[Find the two façades](https://xberenguer.github.io/mini-world-blood/#view=1798437724000,0,0) · Look for the small pylon above the cream towers and the pink entrance lights to the right.

[Issue #4](https://github.com/xberenguer/mini-world-blood/issues/4) covers the two properties on the registered City 1 illustration. The existing cream and rose tower lighting and independently occupied hotel rooms remain in place. [The new Blood layer](../src/facades.blood) picks out the small signs that were still dark or washed in the general building color.

The [current playback pass](STRIP-LIGHTS.md) animates the upper Caesars screen after this red base has been prepared. The registration and historical color comparisons below concern the base and fixed trim.

## What the references support

* UNLV Special Collections and The Neon Museum recorded [reddish-orange tower lettering at Caesars Palace](https://special.library.unlv.edu/sites/default/files/NEO%20Neon%20Survey/neo000013/neo000013-006.pdf#page=3) on August 11, 2017. The visible west tower mark stays steady. Using the same hue for the entrance pylon title is an estimate.
* [Daktronics reported on March 25, 2019](https://www.daktronics.com/news/caesars-entertainment-partners-with-vision-sign-and-daktronics-for-multiple-las-vegas-marquee-renovations) that the main Caesars marquee received video on two faces and the fixed and moving panels traded positions. Only one face is visible here. The upper dark panel looks like the video surface in this illustration. The lower placard, supports and pale frame stay untouched.
* [YESCO documented another installation on July 1, 2026](https://www.yesco.com/yesco-unveils-colossal-marquee-for-caesars-palace/) at Flamingo Road and Las Vegas Boulevard. The illustration has no matching 210-foot pylon at that corner. The modeled panel sits beside the resort drive farther north. The [June installation photograph](https://www.fox5vegas.com/2026/06/30/new-caesars-palace-marquee-lights-up-las-vegas-strip/) informs the red color only. The two sites have different geometry. The corner, nearby pedestrian bridges and the Horseshoe display across the street retain their original shapes.
* The [August 11, 2017 Flamingo survey](https://special.library.unlv.edu/sites/default/files/NEO%20Neon%20Survey/neo000024/neo000024-006.pdf#page=2) describes a pink center, orange accents, flared feathers and gold outlining at the entrance. It records no animation. The [UNLV archive](https://special.library.unlv.edu/ark:/62930/d1wh2dn67) includes an older survey with other effects. The simulation keeps the entrance steady and leaves space between the fan and the neighboring building.

The frame and separate architectural accents follow the painted perspective. The upper screen shows a single opaque red field that varies with daylight. No lettering, sweep or playback schedule is inferred. The illumination levels are estimates.

## Masks and checks

The steady accents are part of the night image after bloom, so they cannot cast light into adjacent samples. Traffic draws over that layer. The left tip of the Flamingo feathers would intersect a passing Deuce bus and is omitted. The red field has no halo. [Four Blood tests](../src/facadetests.blood) check the individual row spans, passing cars, both coach directions including their end points and interpolation footprint, exposure, time independence and ASCII projection.

All coordinates below are zero-based in the 1280 × 832 center and 512 × 238 display grids. The ranges include both ends. The projected counts include full 5 × 7 glyphs even where a glyph mixes part of a sign with its frame.

| Feature | Lit source samples | Centered ASCII columns and rows |
| --- | ---: | --- |
| Caesars west tower | 6 | 251–252 on row 145 and 251–253 on row 146 |
| Caesars pylon | 7 fixed accents, 10 screen samples | 281–282 on rows 122–124, screen confined to rows 123–124 |
| Flamingo entrance | 20 | 317–320 on rows 135–136 |

The video surface spans x = 703 through 706. From left to right its y ranges are 432–434, 432–433, 431–433 and 431–432.

## Historical comparison

The results and reproduction commands below describe an earlier animated study. They do not specify expected hashes or motion for the current renderer. For current checks, compare the ten red samples across two motion clocks at equal exposure. The two former pale samples at (704,433) and (705,432) should match the rest of the field. Check the separate lettering and the foreground at noon and night.

Compared with `b5ff20c` on macOS with Blood 0.0.22, the registered illustration gave these results on December 26, 2026 in Las Vegas time.

| Local time | Result |
| --- | --- |
| 06:50 sunrise, 16:33 sunset | Partial exposure at 80/256 and 79/256 daylight. Only the 43 sign samples changed. |
| 12:00 | Byte-identical daytime frame |
| 21:00:00 and 21:00:10 | The two color fields differed at all ten panel samples. The entrance and lettering stayed steady. |
| 21:00:19.983 and 21:00:20 | The panel matched the first frame. Other city motion continued. |

The original portable suite passed 278 tests. Each input completed 56 frames of pan, rewind, release and reset. Both fixed proofs on both inputs changed exactly 43 source samples, 19 glyphs and 665 displayed pixels. Removing the two calls in a temporary build restored all previous SHA-256 hashes. The same mask and four checks passed again at `41238fe` after the walking party and airport updates. The [offline checker](../tools/vegas_check.py) contains the replacement hashes.

| Input | Proof | Previous SHA-256 at `41238fe` |
| --- | --- | --- |
| Pattern | show | `7a751c50d879e6cb9214171700c2c438f6bbfca40af1a0d3074fa6c80138bc21` |
| Pattern | NYE | `f9cb0b4e4d52b19aeaf34e089453a9d853575cbc362e034db3143afb031820b4` |
| City 1 | show | `61a17db3d5851505a6ce0d3a76241939cebdf1f21cf6fe9ebfd0c925d1ce91df` |
| City 1 | NYE | `64cec302e01cffe0a72a89f1770cc0e4148691eb00323b22b2792d467a512467` |

### Reproduce the historical comparison

Run `python3 tools/vegas_check.py` from the checkout for the suite and pattern proofs. Add `--rgb` and your private [registered RGB input](../DEVELOPMENT.md#offline-verification) for both inputs. To isolate the signs at this revision, run the comparison below from the same directory. Optionally set `CITY1_RGB` to that same file. Both builds and their images live in a temporary directory.

```sh
python3 -B - <<'PY'
import hashlib, os, subprocess, tempfile
from pathlib import Path
from tools import vegas_check as v
os.umask(0o077)
inputs = {"Pattern": v.test_pattern()}
if os.getenv("CITY1_RGB"):
    inputs["City"] = Path(os.environ["CITY1_RGB"]).read_bytes()
    assert hashlib.sha256(inputs["City"]).hexdigest() == v.RGB
expected = {(x, y) for y, a, b in [(145, 251, 252), (146, 251, 253), (122, 281, 282),
                                  (123, 281, 282), (124, 281, 282), (135, 317, 320),
                                  (136, 317, 320)] for x in range(a, b + 1)}
before = {}
with tempfile.TemporaryDirectory() as folder:
    for run in ("before", "after"):
        w = Path(folder).resolve() / run
        w.mkdir()
        v.assemble(Path.cwd(), w)
        if run == "before":
            for file, call in [("lighting", "center_marquees(mut buf)"),
                               ("boulevard", "caesars_video(mut buf,ms,light)")]:
                f = w / "src" / (file + ".blood")
                assert f.read_text().count(call) == 1
                f.write_text(f.read_text().replace(call, ""))
        subprocess.run(["blood", "--db", str(w / "db"), "build", "--release", "-o", "render"],
                       cwd=w, check=True)
        for label, data in inputs.items():
            (w / "strip.rgb").write_bytes(data)
            for flag in v.SYNTHETIC:
                subprocess.run(["./render", flag], cwd=w, check=True)
                ppm = (w / "proof.ppm").read_bytes()
                print(run, label, flag, hashlib.sha256(ppm).hexdigest())
                rgb = ppm.split(b"\n", 3)[3]
                if run == "before":
                    before[label, flag] = rgb
                    continue
                pairs = zip(before[label, flag], rgb)
                changed = {i // 3 for i, (a, b) in enumerate(pairs) if a != b}
                cells = {(i % 2560 // 5, (i // 2560 + 1) // 7) for i in changed}
                print(len(changed), sorted(cells))
                assert len(changed) == 665 and cells == expected
PY
```

The later `dc24205` integration passed 387 native macOS tests, 383 Linux tests and 370 portable tests. Four Mac-specific checks were skipped on Linux. The two centered proofs, twelve southern views and airport proof matched between ARM64 macOS and Debian. The shared bus test covers the moving coach in both directions.

Next, remeasure the corner when a registered illustration includes the 2026 marquee. Playback would require a reviewed continuous recording of the correct face.
