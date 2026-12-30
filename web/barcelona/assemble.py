"""Build a sealed offline Barcelona viewer or same-origin browser edition."""
import argparse
import base64
import gzip
import hashlib
from pathlib import Path

BASE = Path(__file__).resolve().parent
SIZE = 231596235
DIGEST = "10fa1d84b9ff2c0b561d8fcbf5692649d85da8cbe8a18f4e643aa001accb37e9"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def payload(raw, site=None):
    wire = gzip.compress(raw, compresslevel=6, mtime=0)
    attr = f'data-size="{len(raw)}" data-digest="{digest(raw)}"'
    if site:
        archive = digest(wire)
        with (site / (archive + ".gz")).open("xb") as file:
            file.write(wire)
        attr += f' data-archive="{archive}"'
        body = ""
    else:
        body = base64.b64encode(wire).decode("ascii")
    return f'<script type="application/octet-stream" {attr}>{body}</script>'


def script(path):
    text = (BASE / path).read_text(encoding="utf-8")
    if "</script" in text.lower():
        raise ValueError("Script terminator")
    return text


def build(wasm, pack, target, online=False):
    if target.resolve().is_relative_to(BASE.parents[1]) or target.exists() or target.is_symlink():
        raise ValueError("Use a new file outside the working tree")
    if not wasm.is_file() or wasm.is_symlink() or not 8 <= wasm.stat().st_size <= 1024**2:
        raise ValueError("Expected a Barcelona Wasm module")
    code = wasm.read_bytes()
    if not code.startswith(b"\0asm\1\0\0\0"):
        raise ValueError("Invalid WebAssembly")
    if pack.is_symlink() or not pack.is_file() or pack.stat().st_size != SIZE:
        raise ValueError("Need the complete BCN3 survey")
    raw = pack.read_bytes()
    if digest(raw) != DIGEST:
        raise ValueError("Different Barcelona survey")
    html = (BASE / "index.html").read_text(encoding="utf-8")
    if online:
        if html.count("connect-src 'none'") != 1:
            raise ValueError("Invalid offline policy")
        html = html.replace("connect-src 'none'", "connect-src 'self'")
    for tag, value in [
        ("__BCN_FILES__", payload(code) + "\n" + payload(raw, target.parent if online else None)),
        ("__BCN_WORKER__", script("worker.js")),
        ("__BCN_VIEW__", script("view.js") + "\n" + script("../city-gestures.js")),
    ]:
        if html.count(tag) != 1:
            raise ValueError("Invalid template")
        html = html.replace(tag, value)
    with target.open("xb") as file:
        file.write(html.encode("utf-8"))
    print(target.name, target.stat().st_size, digest(target.read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wasm", type=Path)
    parser.add_argument("survey", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("--online", action="store_true")
    args = parser.parse_args()
    build(args.wasm, args.survey, args.target, args.online)
