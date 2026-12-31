#!/usr/bin/env python3
"""Check published guide shots, clip posters and replay registration offline."""
import argparse
import os
from html.parser import HTMLParser
from pathlib import Path
import re
import struct
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
SITE = "https://xberenguer.github.io/mini-world-blood/"
GALLERY = SITE + "gallery/"
DAY_RELEASE = "https://github.com/xberenguer/mini-world-blood/releases/download/strip-day-1/strip-day.gif"


def require(valid, message):
    if not valid:
        raise ValueError(message)


def read_shots():
    shots = {}
    rows = (ROOT / "tools/site-shots.txt").read_text().splitlines()
    regions = (ROOT / "tools/regional-shots.txt").read_text().splitlines()
    require(rows and regions and all(r.startswith("regional-") for r in regions), "regional registry")
    require(not any(r.startswith("regional-") for r in rows), "mixed registries")
    for line in rows + regions:
        name, *args = line.split()
        require(re.fullmatch(r"[a-z0-9-]+", name) and name not in shots, name)
        values = list(map(int, args))
        ms, x, y, col, row, w, h, count, step, fps, poster = values
        if name.startswith("regional-"):
            require(-37888 <= x <= 25088 and -21504 <= y <= 19840, name)
            require(x < -12486 or x > 7226 or y < -3328 or y > 4736, name)
        else:
            require(-12486 <= x <= 7226 and -3328 <= y <= 4736, name)
        require(0 <= col < col+w <= 512 and 1 <= row < row+h <= 237, name)
        hold = name == "strip-day"
        if hold:
            require((count, step, fps) == (170, 100, 10), name)
        require(0 <= poster < count <= (170 if hold else 160) and 1 <= fps <= 99, name)
        require(1 <= step <= 604800000 and 1577836800000 <= ms, name)
        require(ms + step*(count-1) <= 4102444800000, name)
        header = f"P7\nWIDTH {w*5}\nHEIGHT {h*7}\nDEPTH 4\nMAXVAL 255\nTUPLTYPE RGB_ALPHA\nENDHDR\n"
        # gallery.sh verifies large sequences in groups of at most 120 MiB.
        batch = min(count, (120*1024*1024) // (w*h*140))
        require(batch >= 1 and batch * (w*h*140 + len(header)) <= 128*1024*1024,
                f"{name} exceeds the gallery decoder limit")
        shots[name] = values
    return shots


def la_shots():
    result = {}
    for row in ((ROOT / "tools/la-shots.txt").read_text().splitlines() +
                (ROOT / "tools/la-ground-shots.txt").read_text().splitlines()):
        name, *fields = row.split()
        require(re.fullmatch(r"la-[a-z0-9-]+", name) and name not in result, name)
        ms, e, n, col, line, w, h, count, step, fps, poster, zoom = map(int, fields)
        require(-65288000 <= e <= 62712000 and -56814000 <= n <= 39186000, name)
        require(0 <= col < col+w <= 512 and 1 <= line < line+h <= 237, name)
        require(16 <= zoom <= 32000 and 0 <= poster < count <= 160, name)
        require(1 <= fps <= 99 and 1 <= step <= 604800000 and count*w*h <= 1600000, name)
        require(1577836800000 <= ms <= ms+(count-1)*step <= 4102444800000, name)
        result[name] = (f"{SITE}la/#view={ms},{e},{n},{zoom}", count)
    require(result, "Empty Los Angeles capture list")
    return result


def bcn_shots():
    result = {}
    guide = (ROOT / "docs/BARCELONA-METRO.md").read_text()
    for row in (ROOT / "tools/bcn-shots.txt").read_text().splitlines():
        name, *fields = row.split()
        require(re.fullmatch(r"bcn-[a-z0-9-]+", name) and name not in result, name)
        ms, e, n, col, line, w, h, count, step, fps, poster, zoom = map(int, fields)
        require(-20480000 <= e <= 32768000 and -15360000 <= n <= 30720000, name)
        require(0 <= col < col+w <= 512 and 1 <= line < line+h <= 237, name)
        require(250 <= zoom <= 32000 and 0 <= poster < count <= 160, name)
        require(1 <= fps <= 99 and 1 <= step <= 604800000 and count*w*h <= 1600000, name)
        require(1577836800000 <= ms <= ms+(count-1)*step <= 4102444800000, name)
        # The browser package opens from disk. Each picture links to the
        # exact fragment to paste into that copy, on one named table row.
        rows = [r for r in guide.splitlines() if f'<a name="{name}"></a>' in r]
        require(len(rows) == 1 and f"`#view={ms},{e},{n},{zoom}`" in rows[0], name)
        result[name] = (f"BARCELONA-METRO.md#{name}", count)
    require(result, "Empty Barcelona capture list")
    return result


def drive_shots():
    result = {}
    for row in (ROOT / "tools/drive-shots.txt").read_text().splitlines():
        name, *fields = row.split()
        require(re.fullmatch(r"drive-[a-z0-9-]+", name) and name not in result, name)
        ms, mm, camera, col, line, w, h, count, step, fps, poster, zoom = map(int, fields)
        require(1577865600000 <= ms < 4102387200000 and 0 <= mm <= 427323740, name)
        require(camera in (0, 2) and 0 <= col < col+w <= 512 and 1 <= line < line+h <= 237, name)
        require(1500 <= zoom <= 14000 and 0 <= poster < count <= 160, name)
        require(1 <= fps <= 99 and 1 <= step <= 604800000 and count*w*h <= 1600000, name)
        if camera == 2:
            require(138884130 < mm < 144275000, name)
        suffix = ",baker" if camera == 2 else ""
        result[name] = (f"{SITE}drive/#drive={ms},{mm},{zoom}{suffix}", count)
    require(result, "Empty drive capture list")
    return result


def replay_shots():
    """Keep each weather or eclipse replay tied to its place and clock."""
    result = {}
    for sheet in ("weather", "vegas-weather", "vegas-gauge", "vegas-valley", "eclipse"):
        for row in (ROOT / f"tools/{sheet}-shots.txt").read_text().splitlines():
            name, *fields = row.split()
            prefix = "eclipse" if sheet == "eclipse" else r"weather-(earth|la|drive|vegas)"
            require(re.fullmatch(prefix + r"-[a-z0-9-]+", name) and name not in result, name)
            ms, x, y, col, line, w, h, count, step, fps, poster, *scale = map(int, fields)
            require(0 <= col < col+w <= 512 and 1 <= line < line+h <= 237, name)
            require(0 <= poster < count <= 160 and 1 <= fps <= 99 and count*w*h <= 1600000, name)
            require(1 <= step <= 604800000 and 1577836800000 <= ms <= ms+(count-1)*step <= 4102444800000, name)
            if sheet == "eclipse":
                altitude, = scale
                require(50 <= altitude <= 15600000 and -90000000 <= x <= 90000000 and
                        -180000000 <= y <= 180000000, name)
                url = f"earth/#view={ms},{x},{y},{altitude},0"
            elif sheet in ("vegas-weather", "vegas-gauge", "vegas-valley"):
                require(name.startswith("weather-vegas-") and (not scale or (sheet == "vegas-weather" and scale == [0])), name)
                if sheet == "vegas-gauge":
                    require((x, y) == (4069, -4620) and
                            1706988600000 <= ms <= ms+(count-1)*step <= 1707177600000, name)
                elif sheet == "vegas-valley":
                    require(-37888 <= x <= 25088 and -21504 <= y <= 19840, name)
                else:
                    require(-12486 <= x <= 7226 and -3328 <= y <= 4736, name)
                url = f"#view={ms},{x},{y}" + ("" if scale == [0] else ",wx")
            elif name.startswith("weather-la-"):
                zoom, = scale
                require(-65288000 <= x <= 62712000 and -56814000 <= y <= 39186000 and 16 <= zoom <= 32000, name)
                url = f"la/#view={ms},{x},{y},{zoom},wx"
            elif name.startswith("weather-drive-"):
                zoom, = scale
                require(y in (0, 1) and 0 <= x <= (86400000 if y else 427323740) and
                        1500 <= zoom <= 14000, name)
                mode = "trip" if y else "drive"
                url = f"drive/#{mode}={ms},{x},{zoom},wx"
            else:
                altitude, = scale
                require(name.startswith("weather-earth-") and count == 1 and 50 <= altitude <= 15600000, name)
                require(-90000000 <= x <= 90000000 and -180000000 <= y <= 180000000, name)
                url = f"earth/#view={ms},{x},{y},{altitude},1"
            result[name] = (SITE + url, count)
    require(result, "Empty replay capture list")
    return result


def canonical(value):
    return value.split("?", 1)[0]


# These four archived weather crops show the bare street layer. Keep
# the exact weather links in order and check their source files, but
# require a separately registered illustrated capture in each guide.
STRIP_REPLAYS = {
    "VEGASWEATHER.md": ("weather-vegas-rain", "weather-vegas-clear"),
    "BELLAGIOWIND.md": ("weather-vegas-hold", "weather-vegas-fountains"),
}
SURVEY_CROPS = {"bellagio", "boulevard", "rio", "high-roller", "south-strip",
                "i15-rush", "i15-late"}.union(*STRIP_REPLAYS.values())


class Guide(HTMLParser):
    def __init__(self, path, shots, district=None):
        super().__init__()
        self.local = district or {}
        self.docs = os.path.relpath(ROOT / "docs", path.parent)
        self.local_used = set()
        self.archive = Path(os.path.relpath(ROOT / "docs" / "gallery", path.parent)).as_posix() + "/"
        self.page = path.name
        self.replays = []
        self.shots = shots
        self.link = ""
        self.poster = ""
        self.count = 0
        self.used = set()

    def handle_starttag(self, tag, pairs):
        args = dict(pairs)
        if tag == "a":
            self.link = args.get("href", "")
        elif tag == "picture":
            self.poster = ""
        elif tag == "source" and "prefers-reduced-motion" in args.get("media", ""):
            self.poster = args.get("srcset", "")
        elif tag == "img":
            self.check(args)

    def handle_data(self, data):
        if not self.link or not data.strip():
            return
        for key in STRIP_REPLAYS.get(self.page, ()):
            replay, count = self.local[key]
            if self.link != replay:
                continue
            for ext in ((".webp", ".gif") if count > 1 else (".webp",)):
                require((ROOT / "docs/gallery" / (key + ext)).is_file(), f"Missing archive {key}{ext}")
            self.replays.append(key)
            self.local_used.add(key)

    def handle_endtag(self, tag):
        if tag == "a":
            self.link = ""
        if tag == "picture":
            self.poster = ""

    def check(self, args):
        at = f"{self.page}:{self.getpos()[0]}"
        url = canonical(args.get("src", ""))
        # GitHub serves the large opening GIF from a pinned mirror. Its still
        # and the rest of the sequence use the same registered camera.
        if url == DAY_RELEASE:
            url = GALLERY + "strip-day.gif"
        if not url.startswith(GALLERY):
            archive = self.archive
            if url.startswith(archive):
                path = ROOT / "docs" / "gallery" / url[len(archive):]
                require(path.is_file() and path.parent == ROOT / "docs" / "gallery",
                        f"{at} missing archive file")
                require(path.stem not in SURVEY_CROPS, f"{at} use the illustrated Strip or its replay link")
                require(args.get("alt", "").strip(), f"{at} missing alt text")
                if path.stem.startswith(("la-", "drive-", "weather-", "eclipse-", "bcn-", "devore-")):
                    require(path.stem in self.local, f"{at} unknown local capture")
                    replay, count = self.local[path.stem]
                    # A local camera row may be linked from README or docs/.
                    if path.stem.startswith("bcn-"):
                        replay = (Path(self.docs) / replay).as_posix()
                    require(self.link == replay, f"{at} mismatched local replay")
                    require(path.suffix == (".gif" if count > 1 else ".webp"),
                            f"{at} mismatched local capture type")
                    self.local_used.add(path.stem)
                if path.suffix == ".gif":
                    require(canonical(self.poster) == url[:-4] + ".webp"
                            and path.with_suffix(".webp").is_file(),
                            f"{at} missing archive poster")
                self.count += 1
            return
        name = url[len(GALLERY):]
        key, ext = name.rsplit(".", 1)
        require(key in self.shots, f"{at} unknown {name}")
        ms, x, y, _, _, w, h, n, step, _, _ = self.shots[key]
        require(args.get("alt", "").strip(), f"{at} missing alt text")
        require(ext == "webp" or (ext == "gif" and n > 1), f"{at} wrong media type")
        if ext == "gif":
            require(canonical(self.poster) == GALLERY + key + ".webp",
                    f"{at} missing or mismatched reduced-motion poster")
        if key.startswith("example-"):
            require(canonical(self.link) == url, f"{at} offline exercise linked as live")
        if self.link.startswith(SITE + "#view="):
            view = urlsplit(self.link).fragment.removeprefix("view=")
            time, cx, cy, *_ = map(int, view.split(","))
            require((x, y) == (cx, cy) and ms <= time <= ms+(n-1)*step,
                    f"{at} camera or time outside {key}")
        self.count += 1
        self.used.add(key)


def check_output(folder, shots):
    expected = set()
    for key, row in shots.items():
        expected.add(key + ".webp")
        if row[7] > 1:
            expected.add(key + ".gif")
    actual = {f.name for f in folder.iterdir() if f.is_file() and not f.is_symlink()}
    require(expected == actual, f"Unexpected or missing files: {sorted(expected ^ actual)}")
    for name in sorted(expected):
        key, ext = name.split(".")
        w, h = shots[key][5:7]
        with (folder / name).open("rb") as f:
            b = f.read(32)
        if ext == "gif":
            require(b[:6] in (b"GIF89a", b"GIF87a"), name)
            dims = struct.unpack_from("<HH", b, 6)
        else:
            require(b[:4] == b"RIFF" and b[8:16] == b"WEBPVP8L" and b[20] == 47, name)
            size = struct.unpack_from("<I", b, 21)[0]
            dims = (1 + (size & 16383), 1 + ((size >> 14) & 16383))
        require(dims == (w*5, h*7), f"{name} dimensions {dims}")
    print(f"Verified {len(expected)} encoded files at the registered cell dimensions.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gallery", type=Path, help="completed Pages gallery directory")
    parser.add_argument("--coverage", action="store_true", help="require images in every guide")
    args = parser.parse_args()
    shots = read_shots()
    district = {**bcn_shots(), **la_shots(), **drive_shots(), **replay_shots()}
    # These are desktop comparisons. Keep the guide linked to the
    # exact offline clip instead of a different guided-drive camera.
    for line in (ROOT / "tools/devore-shots.txt").read_text().splitlines():
        row = line.split()
        name = row[0]
        require(name in ("devore-before", "devore-after") and name not in district, name)
        district[name] = (f"../gallery/{name}.gif", int(row[8]))
    district_used = set()
    guides = sorted((ROOT / "docs").glob("*.md"))
    guides += sorted(p for p in (ROOT / "docs/la").glob("*.md") if p.name != "SOURCES.md")
    guides.extend(ROOT / "docs/world" / name for name in
                  ("DRIVE.md", "WEATHER.md", "README.md", "I15SNOW.md", "EARTHCLOUDS.md", "SOLARALIGNMENT.md",
                   "HALLORAN.md", "BARSTOW.md", "BAKER.md", "HALLORANGROUND.md", "DEVORE.md",
                   "VICTORVILLE.md", "EARTHMOJAVE.md", "JEAN.md", "IVANPAH.md",
                   "PRIMM.md", "TRIPDUST.md", "ELMONTE.md", "RIOHONDO.md",
                   "IVANPAHFLOW.md", "MOJAVEWEATHER.md", "JEANFLOOD.md", "FREEWAYPLANTS.md", "SHADOWMTNS.md"))
    guides += [ROOT / name for name in ("README.md", "MAP.md", "DATA.md", "DEVELOPMENT.md", "PROGRESS.md")]
    guides.extend(ROOT / "tools/terrain" / name for name in
                  ("LAX.md", "LA-COAST.md", "PORTTRAFFIC.md", "PORTYARDS.md"))
    images = 0
    used = set()
    for path in guides:
        page = Guide(path, shots, district)
        page.feed(path.read_text())
        page.close()
        if args.coverage:
            require(page.count, f"{path.name} has no registered footage")
            if path.name in STRIP_REPLAYS:
                require(page.used and tuple(page.replays) == STRIP_REPLAYS[path.name],
                        f"{path.name} needs illustrated footage and both dated weather links in order")
        used.update(page.used)
        district_used.update(page.local_used)
        images += page.count
    if args.coverage:
        require(district_used == set(district), f"Missing local guides for {set(district)-district_used}")
    print(f"{len(guides)} guides, {images} images, {len(used)} Pages and "
          f"{len(district_used)} local cameras and crops.")
    if args.gallery:
        check_output(args.gallery, shots)


if __name__ == "__main__":
    main()
