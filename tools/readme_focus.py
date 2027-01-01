"""Publish exact whole-cell details from the registered desktop album.

The full-size link retains the source and credits. For very small subjects
a second view enlarges a subset of the same area. No alternate camera.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "docs/focus"
FF = os.environ.get("FFMPEG", "ffmpeg")
PATTERN = re.compile(
    r'<a href="docs/gallery/([\w-]+)\.webp\?raw=1"><img src="docs/gallery/\1.webp" alt="([^"]+)" width="100%"></a>'
)


def boxes():
    result = {}
    for line in (ROOT / "tools/readme-focus.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        key, *fields = line.split()
        if (
            not re.fullmatch(r"(?:readme|atlas-la)-[a-z0-9-]+", key)
            or key in result
            or len(fields) not in (4, 8)
        ):
            raise ValueError(line)
        crops = []
        for i in range(0, len(fields), 4):
            x, y, w, h = map(int, fields[i : i + 4])
            if min(x, y) < 0 or min(w, h) < 1 or x + w > 512 or y + h > 236:
                raise ValueError(line)
            if crops:
                a, b, c, d = crops[0]
                if not (
                    a <= x and x + w <= a + c and b <= y and y + h <= b + d and w < c
                ):
                    raise ValueError(line)
            crops.append((x, y, w, h))
        result[key] = crops
    return result


def names(key, crops):
    return [key + ("-detail" if i else "") + ".webp" for i in range(len(crops))]


def markup(key, alt, crops):
    def linked(i, name):
        label = ("Closer view. " if i else "") + alt
        return (
            f'<a href="docs/gallery/{key}.webp?raw=1">'
            f'<img src="docs/focus/{name}" alt="{label}" width="100%"></a>'
        )

    return "<br>".join(linked(i, name) for i, name in enumerate(names(key, crops)))


def rewrite(text, plan):
    def apply(m):
        key, alt = m.groups()
        return markup(key, alt, plan[key]) if key in plan else m.group()

    return PATTERN.sub(apply, text)


def source_key(src):
    if not src.startswith("docs/focus/"):
        return src
    return "docs/gallery/" + Path(src).name


def render(plan, write):
    # Lossless integer replication makes the 5x7 glyphs legible on click.
    # Check decoded RGB so differing encoder versions remain interoperable.
    def decode(path):
        return subprocess.check_output(
            [
                FF,
                "-loglevel",
                "error",
                "-nostdin",
                "-threads",
                "1",
                "-filter_threads",
                "1",
                "-i",
                str(path),
                "-frames:v",
                "1",
                "-pix_fmt",
                "rgb24",
                "-f",
                "rawvideo",
                "-",
            ]
        )

    expected = set()
    DEST.mkdir(exist_ok=True)
    for key, crops in plan.items():
        pixels = decode(ROOT / "docs/gallery" / (key + ".webp"))
        if len(pixels) != 2560 * 1652 * 3:
            raise ValueError(key)
        for name, (x, y, w, h) in zip(names(key, crops), crops):
            path = DEST / name
            expected.add(name)
            factor = min(5, max(1, 720 // (5 * w)))
            clip = bytearray()
            for row in range(7 * y, 7 * (y + h)):
                at = 3 * (row * 2560 + x * 5)
                line = pixels[at : at + 15 * w]
                if factor > 1:
                    line = b"".join(
                        line[i : i + 3] * factor for i in range(0, len(line), 3)
                    )
                clip.extend(line * factor)
            if write:
                subprocess.run(
                    [
                        FF,
                        "-nostdin",
                        "-loglevel",
                        "error",
                        "-y",
                        "-f",
                        "rawvideo",
                        "-pix_fmt",
                        "rgb24",
                        "-video_size",
                        f"{5 * w * factor}x{7 * h * factor}",
                        "-filter_threads",
                        "1",
                        "-i",
                        "-",
                        "-frames:v",
                        "1",
                        "-c:v",
                        "libwebp",
                        "-lossless",
                        "1",
                        "-compression_level",
                        "3",
                        "-pix_fmt",
                        "bgra",
                        "-threads",
                        "1",
                        str(path),
                    ],
                    input=clip,
                    check=True,
                )
            if decode(path) != clip:
                raise ValueError(f"{name} differs from desktop frame")
    if {p.name for p in DEST.glob("*.webp")} != expected:
        raise ValueError("Unregistered or missing detail")
    print(f"Verified {len(expected)} crops from {len(plan)} desktop screens")


if __name__ == "__main__":
    render(boxes(), sys.argv[1:] == ["--render"])
