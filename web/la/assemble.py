"""Build the LA viewer from an explicit allow-list of public numeric grids."""
import argparse
import base64
import gzip
import hashlib
from pathlib import Path
from tempfile import NamedTemporaryFile
import os
import sys

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
from region_transport import REGION_CONNECT, regional_view, regional_worker
from observations import LA_WEATHER

PINS = (
    ("la-ground.bin", 221220, "89443fbb47bee1f0040f53239f054f8b29df8b528f6406ce1a77de422b5d17d6"),
    ("la-roads.bin", 199934, "fb4eebbd3cf34488b7f269287561e7a05a5ccd303bd4b9e22a129fa7fbdea58d"),
    ("la-echo-roads.bin", 115138, "0f22d077bd859db7851e4a2296e60b828810df35e3008c970b7184bea6f43ced"),
    ("la-buildings.bin", 903656, "50ff0c31f4369ad403c46010490412fe8570a5f80cfc88aaa32ab33d186a8ac5"),
    ("la-echo-buildings.bin", 1055000, "7e9c64a27a511234332fb8d76c3532513cc35118935db9bbb0956688f7fcca1a"),
    ("la-cover.bin", 3453189, "1363095a59afa4181e988663d89b5b404c6ec37af64633971e9d19c43f15db54"),
    ("la-south-roads.bin", 176410, "76db0dc4e44c8bf37dc5f13c8cfa1793f072ee14ab13a136695293fa73afc6a9"),
    ("la-south-cover.bin", 1804752, "d890e4a21955b2eefe741c4cc5a893252ae8964e5f8538a83b1004ec5f71c9d3"),
    ("la-south-buildings.bin", 1019104, "c3d9d38545001fff7f0c5ce3e3490b1b85a7cb53f13bd5e7c0be211b122349e7"),
    ("la-roofs.bin", 152248, "228116ecf5ccb895a1f7d9eb68669b73ca444b37517a7792c16f36a180fa8070"),
    ("la-basin.bin", 58372868, "6c2a34c7708be956132daeac0200a31249ce3a7603b6d7b9bf8c877c64f57baa"),
    ("la-regional-roads.bin", 5319704, "1737d176752c3f37b7a3ea4947d5d44d993255d6c5e6f4fb016a769f2ede11b7"),
    ("la-basin-buildings.bin", 65594942, "7dc0e38f9715d8de343730ef7771c2e93704f22ef3dabac79057ad9452f279ea"),
    ("la-basin-ring.bin", 23873988, "ce5f7cf9d67391f6b239fd789f81d1bb9d20ddf609fe60c8b6851c4b7294cbc0"),
    ("la-regional-traffic.bin", 40656, "43aa93f9563d23cb532a41b8ee84deafdb3e579c7c653282fa41773297799bcb"),
    ("la-orange-buildings.bin", 14053602, "e09660b40012df7b1a35aeff4a9aac06d9975ea45443025d21532c9f303576d3"),
    ("la-basin-repairs.bin", 389732, "7d79d3b7b892a3c08b1398115725f54e361858cb96f8b5b7bd149ce30cde8bb6"),
    ("la-yards.bin", 18000064, "26f74dd5744110580168d9c6232a39bdf109ed67348107037d216078dd7eb2d9"),
)


def survey(root, pin):
    name, n, sha = pin
    p = root / name
    if p.is_symlink() or not p.is_file() or p.stat().st_size != n:
        raise ValueError(f"Invalid {name}")
    data = p.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"Unexpected edition of {name}")
    return data


def blob(data):
    wire = base64.b64encode(gzip.compress(data, compresslevel=6, mtime=0)).decode("ascii")
    return f'<script type="application/octet-stream" data-size="{len(data)}">{wire}</script>'


def script(name):
    text = (BASE / name).read_text(encoding="utf-8")
    if "</script" in text.lower():
        raise ValueError("Script terminator")
    return text


def assemble(wasm, maps, target, *, online=False, compact=False):
    if (wasm.is_symlink() or not wasm.is_file() or not 8 <= wasm.stat().st_size <= 10*1024*1024
            or target.resolve().is_relative_to(BASE.parents[1])):
        raise ValueError("Need a regular Wasm module and an output outside Git")
    code = wasm.read_bytes()
    if not code.startswith(b"\0asm\1\0\0\0"):
        raise ValueError("Invalid Wasm")
    html = (BASE / "index.html").read_text(encoding="utf-8")
    parts = [blob(code)]
    # The shared archive opt-in requires every pinned layer. Reject
    # partial downloads rather than publishing unusable replay controls.
    pins = list(PINS)
    if any((maps / p[0]).exists() or (maps / p[0]).is_symlink() for p in LA_WEATHER):
        pins.extend(LA_WEATHER)
    if online:
        from transport import hosted
        if html.count("connect-src 'none'") != 1:
            raise ValueError("Invalid offline policy")
        html = html.replace("connect-src 'none'", "connect-src " + REGION_CONNECT)
        parts.extend(hosted(target.parent, pin[0], survey(maps, pin), compact=compact)
                     for pin in pins)
    else:
        parts.extend(blob(survey(maps, pin)) for pin in pins)
    for mark, value in [("__TERRAIN_NOTICE__", (BASE.parent / "terrain-notice.html").read_text(encoding="utf-8")),
                        ("__LA_INPUTS__", "\n".join(parts) + regional_worker(online)),
                        ("__LA_WORKER__", script("../weather/wire.js") + "\n" + script("worker.js")),
                        ("__LA_VIEW__", regional_view(online, script) + "\n" + script("../city-gestures.js"))]:
        if html.count(mark) != 1:
            raise ValueError(f"Invalid template marker {mark}")
        html = html.replace(mark, value)
    with NamedTemporaryFile(dir=target.parent) as staged:
        staged.write(html.encode("utf-8"))
        staged.flush()
        os.link(staged.name, target)
    print(target.name, target.stat().st_size, hashlib.sha256(target.read_bytes()).hexdigest())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("wasm", type=Path)
    ap.add_argument("maps", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    assemble(args.wasm, args.maps, args.output)
