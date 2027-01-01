"""Check README framing and match each moving crop to its public full screen."""

import os
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FULL = (0, 1, 512, 236)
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
    result = subprocess.check_output([
        os.getenv("FFMPEG", "ffmpeg"), "-nostdin", "-v", "error", "-xerror",
        "-threads", "1", "-i", str(path), "-frames:v", "1",
        "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
    ])
    require(len(result) == w*h*3, f"Invalid pixel count for {path}")
    return result


def match(full, crop, rect):
    col, row, cols, rows = rect
    x, y, w, h = 5*col, 7*(row-1), 5*cols, 7*rows
    source = rgb(full, 2560, 1652)
    poster = rgb(crop, w, h)
    for j in range(h):
        # Each capture receives its own single line of map attribution.
        size = 3 * (w - (CREDIT if j >= h-7 else 0))
        i = 3 * ((y+j)*2560+x)
        k = 3 * j*w
        require(source[i:i+size] == poster[k:k+size],
                f"{crop} differs from {full} on row {j}")


def main():
    text = (ROOT / "README.md").read_text()
    require(not re.search(r"!\[[^\]]*\]\s*[\[(]", text), "Use registered HTML images")
    parser = Images()
    parser.feed(text)
    parser.close()
    rows = {}
    for group in ("readme", "la", "drive", "bcn", "weather"):
        for line in (ROOT / "tools" / (group + "-shots.txt")).read_text().splitlines():
            fields = line.split()
            if fields and fields[0].startswith(("readme-", "la-", "drive-", "bcn-", "weather-")):
                rows[fields[0]] = tuple(map(int, fields[1:]))
    screens = crops = 0
    previous = None
    for src in parser.sources:
        key = Path(src).stem
        require(src in (f"docs/gallery/{key}.webp", f"docs/gallery/{key}.gif")
                and key in rows, f"Unregistered README visual {src}")
        ms, x, y, col, row, w, h, n, step, fps, poster, *zoom = rows[key]
        box = col, row, w, h
        if box == FULL:
            require(n == 1 and poster == 0 and src.endswith(".webp"), key)
            screens += 1
            previous = key
            continue
        require(previous and previous.startswith("readme-") and key == previous+"-motion"
                and n > 1 and not zoom and src.endswith(".gif"), f"Missing full view for {key}")
        require(rows[previous][:3] == (ms+poster*step, x, y), f"Different camera or time for {key}")
        match(previous, key, box)
        previous = None
        crops += 1
    require(screens > 0, "Missing full README screens")
    print(f"README verified · {screens} full screens · {crops} matching motion crops")


if __name__ == "__main__":
    main()
