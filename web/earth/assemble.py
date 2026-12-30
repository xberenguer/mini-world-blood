"""Assemble an offline or same-origin Earth viewer from pinned numerical surveys."""
import argparse
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parent
PROVIDERS = ("../weather/region-grid.js", "../weather/goes.js", "../weather/archive.js",
             "west.js", "gfs.js")
BARCELONA = (
    ("barcelona-region.bin", 6303814, "1c8ddd95b46cf96662a85039241dad17c98a3c5d2cb9636e47981ad6ad86ee4a"),
    ("barcelona.bin", 231654881, "126328a2492baf992b73b0a10f63c3d8f7f0f4b59318c7655ca0af3b3456b77b"),
)
EARTH = ("earth.bin", 58321092, "2223e7be369e238236784b788d32647ed043c267392083432203b13405510d48")
MOJAVE = ("earth-mojave.bin", 3264068, "a1d99fe7f18e5186e8d6620d992f1c68cedd174c341aeb2d806fe6ff50761035")
DETAIL = ("earth-mojave-200.bin", 12288068, "39c8dd6d2d246b55f56c6714d7cf7bc1399efc3a3efc33c362477a99d0c07968")
RELIEF = ("earth-relief.bin", 58320068, "4b1cfc66afb3cf18c9f75534afe2228c091891b48ae6457a591941a7d7b21ae0")
EARTH_WEATHER = (
    ("earth-ecl.bin", 8306464, "8a67844a4ee195639974b2031df46d1b5544ecb1e76fbd813e801ae882e9cf6a"),
    ("earth-ecm.bin", 492064, "6db798187241c44750e7db188b100ad5d897eab1b649ec9dae97b64130cbe860"),
    ("regional-skies.bin", 7865376, "84131bcc332488010e3d03a1b2746dc977640497160b54b877db74d53e7e708f"),
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def survey(folder, pin):
    name, size, sha = pin
    source = folder / name
    if source.is_symlink() or not source.is_file() or source.stat().st_size != size:
        raise ValueError(f"Invalid file or size for {name}")
    raw = source.read_bytes()
    if digest(raw) != sha:
        raise ValueError(f"Unexpected edition of {name}")
    return raw


def planes(data):
    """Separate the 16 fields. The EAR1 header, palette and CRC stay in place."""
    cells = 2700 * 1350
    if len(data) != 1088 + cells * 16 + 4 or data[:4] != b"EAR1":
        raise ValueError("Expected the full EAR1 grid")
    out = bytearray(data[:1088])
    previous = 0
    for month in range(12):
        # Each byte is the XOR against the previous month at the same position.
        current = int.from_bytes(data[1088 + month:-4:16], "little")
        out.extend((current ^ previous).to_bytes(cells, "little"))
        previous = current
    out.extend(data[1100:-4:16])
    # Store signed differences from the previous height in raster order.
    lo, hi = bytearray(cells), bytearray(cells)
    previous = 0
    for j, (a, b) in enumerate(zip(data[1101:-4:16], data[1102:-4:16])):
        height = a | (b << 8)
        delta = ((height - previous + 32768) & 65535) - 32768
        code = (delta << 1) ^ (delta >> 15)
        lo[j], hi[j] = code & 255, code >> 8
        previous = height
    out.extend(lo)
    out.extend(hi)
    out.extend(data[1103:-4:16])
    out.extend(data[-4:])
    return out


def payload(raw, folder=None, *, earth=False, hour=None, records=None, detail=False, city=None, relief=False):
    wire = gzip.compress(planes(raw) if earth else raw, compresslevel=6, mtime=0)
    if city is not None:
        info = f'data-barcelona="{city}" data-bytes="{len(raw)}"'
    elif relief:
        info = f'data-relief data-bytes="{len(raw)}"'
    elif detail:
        info = f'data-detail data-bytes="{len(raw)}"'
    elif hour is None:
        info = f'data-size="{len(raw)}"'
    else:
        clocks = json.dumps(records, separators=(",", ":"))
        info = f'data-hour="{hour}" data-records="{clocks}" data-bytes="{len(raw)}"'
    info += f' data-digest="{digest(raw)}"'
    if folder is None:
        blob = base64.b64encode(wire).decode("ascii")
    else:
        archive = digest(wire)
        with (folder / (archive + ".gz")).open("xb") as stream:
            stream.write(wire)
        info += f' data-archive="{archive}"'
        blob = ""
    return f'<script type="application/octet-stream" {info}>{blob}</script>'


def script(name):
    text = (BASE / name).read_text(encoding="utf-8")
    if "</script" in text.lower():
        raise ValueError("Script terminator")
    return text


def assemble(wasm, maps, target, *, online=False, weather=False, mojave=None, history=None, detail=None, barcelona=None, relief=None):
    if (wasm.is_symlink() or not wasm.is_file() or not 8 <= wasm.stat().st_size <= 4*1024*1024
            or maps.is_symlink() or not maps.is_dir() or target.is_symlink()
            or target.resolve().is_relative_to(BASE.parents[1])):
        raise ValueError("Need local inputs and an output outside Git")
    if target.exists():
        raise FileExistsError(target)
    code = wasm.read_bytes()
    if not code.startswith(b"\0asm\1\0\0\0"):
        raise ValueError("Invalid Wasm")
    html = (BASE / "index.html").read_text(encoding="utf-8")
    if online:
        if html.count("connect-src 'none'") != 1:
            raise ValueError("Invalid offline policy")
        html = html.replace("connect-src 'none'", "connect-src 'self'")
        html = html.replace("worker-src blob:", "worker-src blob: 'self'")
    with TemporaryDirectory(dir=target.parent) as tmp:
        folder = Path(tmp)
        # Only the hosted page can launch the separate opt-in NOAA worker.
        # Neither the page nor the projection worker may fetch outside the site.
        forecast = ""
        if online:
            src = b"\n".join((BASE / path).read_bytes() for path in PROVIDERS)
            forecast = digest(src)
            (folder / (forecast + ".js")).write_bytes(src)
        layers = [payload(code)]
        for pin in (EARTH,) + (EARTH_WEATHER if weather and history is None else ()):
            layers.append(payload(survey(maps, pin), folder if online else None, earth=pin == EARTH))
        if history is not None:
            if __package__:
                from .history import groups
            else:
                from history import groups
            for hour, records, data in groups(history, maps / "regional-skies.bin"):
                layers.append(payload(data, folder if online else None, hour=hour, records=records))
        if mojave is not None:
            if mojave.name != MOJAVE[0]:
                raise ValueError("Use the regional earth-mojave.bin survey")
            layers.append(payload(survey(mojave.parent, MOJAVE), folder if online else None))
        if detail is not None:
            if mojave is None or detail.name != DETAIL[0]:
                raise ValueError("Use earth-mojave-200.bin alongside earth-mojave.bin")
            layers.append(payload(survey(detail.parent, DETAIL), folder if online else None, detail=True))
        if relief is not None:
            if relief.name != RELIEF[0]:
                raise ValueError("Use the two-minute earth-relief.bin survey")
            layers.append(payload(survey(relief.parent, RELIEF), folder if online else None, relief=True))
        if barcelona is not None:
            if barcelona.is_symlink() or not barcelona.is_dir():
                raise ValueError("Use a local Barcelona survey directory")
            for number, pin in enumerate(BARCELONA, 11):
                layers.append(payload(survey(barcelona, pin), folder if online else None, city=number))
        for mark, value in [("__EARTH_CURRENT__", forecast), ("__EARTH_WORKER__", script("worker.js")),
                            ("__EARTH_VIEW__", script("view.js"))]:
            if html.count(mark) != 1:
                raise ValueError(f"Unexpected template marker {mark}")
            html = html.replace(mark, value)
        # Keep large ASCII payloads out of the multilingual Unicode
        # template. Widening each embedded byte for a single glyph used
        # several extra copies of the entire survey at each replacement.
        if html.count("__EARTH_INPUTS__") != 1:
            raise ValueError("Unexpected input marker")
        before, after = html.split("__EARTH_INPUTS__")
        page = folder / "page"
        with page.open("xb") as out:
            out.write(before.encode("utf-8"))
            for index, layer in enumerate(layers):
                if index:
                    out.write(b"\n")
                out.write(layer.encode("ascii"))
            out.write(after.encode("utf-8"))
        layers.clear()
        outputs = [(p, target.parent / p.name) for p in sorted(folder.iterdir()) if p != page] + [(page, target)]
        for _, destination in outputs:
            if destination.exists() or destination.is_symlink():
                raise FileExistsError(destination)
        for source, destination in outputs:
            source.chmod(0o644)
            os.link(source, destination)
            checksum = hashlib.sha256()
            with destination.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    checksum.update(chunk)
            print(destination.name, destination.stat().st_size, checksum.hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wasm", type=Path)
    parser.add_argument("maps", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--weather", action="store_true", help="Include eight NOAA cloud comparisons")
    parser.add_argument("--mojave", type=Path, help="Optional path to earth-mojave.bin for closer views")
    parser.add_argument("--online", action="store_true", help="Keep SHA-named compressed layers beside the page")
    parser.add_argument("--relief", type=Path, help="Optional global two-minute relief and shores")
    parser.add_argument("--barcelona", type=Path, help="Directory with the city and regional Barcelona surveys")
    parser.add_argument("--detail", type=Path, help="Optional 200 m supplement for --mojave")
    parser.add_argument("--history", type=Path, help="Use the expanded NOAA comparison directory")
    args = parser.parse_args()
    assemble(args.wasm, args.maps, args.output, weather=args.weather, online=args.online, mojave=args.mojave, history=args.history, detail=args.detail, barcelona=args.barcelona, relief=args.relief)
