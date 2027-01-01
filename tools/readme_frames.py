"""Check README framing and match each moving crop to its public full screen."""

import os
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

import readme_focus as focus

ROOT = Path(__file__).resolve().parents[1]
FULL = (0, 1, 512, 236)
ART = 5 * len(" City 1 by Marcelo Eduardo Oliveira (c) Google ")
CREDIT = 5 * len(" (c) OpenStreetMap contributors ")


class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = []

    def handle_starttag(self, tag, pairs):
        if tag == "img":
            self.sources.append(dict(pairs)["src"])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rgb(name, w, h):
    path = ROOT / "docs/gallery" / (name + ".webp")
    result = subprocess.check_output(
        [
            os.getenv("FFMPEG", "ffmpeg"),
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-threads",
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
    require(len(result) == w * h * 3, f"Invalid pixel count for {path}")
    return result


def match(full, crop, rect):
    col, row, cols, rows = rect
    x, y, w, h = 5 * col, 7 * (row - 1), 5 * cols, 7 * rows
    source = rgb(full, 2560, 1652)
    poster = rgb(crop, w, h)
    for j in range(h):
        # Only exempt the two right-aligned credits stamped on each export.
        attribution = CREDIT if j >= h - 7 else ART if j >= h - 14 else 0
        size = 3 * (w - attribution)
        i = 3 * ((y + j) * 2560 + x)
        k = 3 * j * w
        require(
            source[i : i + size] == poster[k : k + size],
            f"{crop} differs from {full} on row {j}",
        )


def main():
    text = (ROOT / "README.md").read_text()
    require(not re.search(r"!\[[^\]]*\]\s*[\[(]", text), "Use registered HTML images")
    parser = Images()
    parser.feed(text)
    parser.close()
    rows = {}
    for group in ("readme", "atlas"):
        for line in (ROOT / "tools" / (group + "-shots.txt")).read_text().splitlines():
            fields = line.split()
            if fields and fields[0].startswith(("readme-", "atlas-la-")):
                require(fields[0] not in rows, f"Duplicate capture {fields[0]}")
                rows[fields[0]] = tuple(map(int, fields[1:]))
    vegas = la = crops = 0
    shown = set()
    previous = None
    plan = focus.boxes()
    details = []
    for src in parser.sources:
        if src.startswith("docs/focus/"):
            details.append(Path(src).name)
            if src.endswith("-detail.webp"):
                continue
            src = focus.source_key(src)
        elif Path(src).stem in plan:
            raise ValueError(f"Missing registered detail for {src}")
        key = Path(src).stem
        require(
            src in (f"docs/gallery/{key}.webp", f"docs/gallery/{key}.gif")
            and key in rows,
            f"Unregistered README visual {src}",
        )
        require(key not in shown, f"Duplicate screen {key}")
        shown.add(key)
        ms, x, y, col, row, w, h, n, step, _fps, poster, *zoom = rows[key]
        box = col, row, w, h
        if box == FULL:
            require(n == 1 and poster == 0 and src.endswith(".webp"), key)
            if key.startswith("atlas-la-"):
                require(
                    len(zoom) == 1 and zoom[0] >= 3007, f"Outside desktop zoom {key}"
                )
                la += 1
            else:
                require(not zoom, f"Non-native city camera {key}")
                vegas += 1
            previous = key
            continue
        require(
            previous
            and previous.startswith("readme-")
            and key == previous + "-motion"
            and n > 1
            and not zoom
            and src.endswith(".gif"),
            f"Missing full view for {key}",
        )
        require(
            rows[previous][:3] == (ms + poster * step, x, y),
            f"Different camera or time for {key}",
        )
        match(previous, key, box)
        previous = None
        crops += 1
    require(
        (vegas, la) == (90, 10),
        f"Expected 90 Vegas and 10 LA screens, got {vegas} and {la}",
    )
    expected = {
        name
        for key, rectangles in plan.items()
        for name in focus.names(key, rectangles)
    }
    require(
        len(details) == len(expected) and set(details) == expected,
        "Missing or duplicate details",
    )
    for key, rectangles in plan.items():
        for name in focus.names(key, rectangles):
            link = (
                f'<a href="docs/gallery/{key}.webp?raw=1"><img src="docs/focus/{name}"'
            )
            require(link in text, f"Missing full desktop link for {name}")
    focus.render(plan, False)
    first = [Path(src).stem for src in parser.sources[:2]]
    require(first == ["readme-central", "readme-bay"], "Home and Mandalay should lead")
    require(rows["readme-central"][1:3] == (0, 0), "Expected Command-F3 home")
    print(
        f"README verified · {vegas} Las Vegas · {la} Los Angeles · {crops} matching motion crops"
    )


if __name__ == "__main__":
    main()
