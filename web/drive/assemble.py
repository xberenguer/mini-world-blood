"""Assemble the I-15 viewer from one Wasm module and four numeric surveys."""
import argparse
import base64
import gzip
import hashlib
import os
from pathlib import Path
import tempfile

BASE = Path(__file__).resolve().parent
PINS = (
    ("i15-route.bin",44224,"5d928252207f7e5a27746472d64eab631b180f9f068a5c2bd1bb03dfb12c75c6"),
    ("i15-land.bin",19198144,"55423c63a2a5460b969c1a73b426a80feed603bcebf47778253532d4c7cfd227"),
    ("i15-streets.bin",2277700,"ee72d8e503c787f420993abccbf41370f1f60cf90948497c9babffcf8f5758df"),
    ("trip-buildings.bin",4594230,"0e98b9a4bdaa3d7e2c2da11c52e873a276f184e426455581d25dc3a3f5ba0af3"),
)


def read(folder, pin):
    name,size,sha = pin
    path = folder / name
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        raise ValueError(f"Missing or invalid {name}")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"Wrong edition of {name}")
    return data


def payload(raw, site):
    zipped = gzip.compress(raw,compresslevel=9,mtime=0)
    sha = hashlib.sha256(raw).hexdigest()
    attrs = f'data-size="{len(raw)}" data-digest="{sha}"'
    if site:
        digest = hashlib.sha256(zipped).hexdigest()
        file = site / (digest + ".gz")
        with file.open("xb") as fp:
            fp.write(zipped)
        file.chmod(0o644)
        attrs += f' data-archive="{digest}"'
        body = ""
    else:
        body = base64.b64encode(zipped).decode("ascii")
    return f'<script type="application/octet-stream" {attrs}>{body}</script>'


def script(name):
    text = (BASE / name).read_text()
    if "</script" in text.lower():
        raise ValueError("Unexpected script terminator")
    return text


def assemble(wasm, folder, target, online=False):
    if (wasm.is_symlink() or not wasm.is_file() or not 8 <= wasm.stat().st_size <= 8*1024*1024
            or target.exists() or target.is_symlink() or target.resolve().is_relative_to(BASE.parents[1])):
        raise ValueError("Use a regular Wasm file and a fresh destination outside the checkout")
    code = wasm.read_bytes()
    if not code.startswith(b"\0asm\1\0\0\0"):
        raise ValueError("Not a Wasm module")
    layers = [read(folder,p) for p in PINS]
    content = (BASE/"index.html").read_text()
    files = [payload(code,None)] + [payload(data, target.parent if online else None) for data in layers]
    replacements = {"@@FILES@@":"\n".join(files), "@@WORKER@@":script("worker.js"),
                    "@@VIEW@@":script("view.js"), "@@ACCESS@@":"'self'" if online else "'none'"}
    for key, value in replacements.items():
        if content.count(key)!=1:
            raise ValueError(f"Bad template marker {key}")
        content = content.replace(key,value)
    with tempfile.NamedTemporaryFile(dir=target.parent) as fp:
        fp.write(content.encode("utf-8"))
        fp.flush()
        os.link(fp.name,target)
    target.chmod(0o644)
    print(target.name,target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wasm", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--online", action="store_true")
    options = parser.parse_args()
    assemble(options.wasm,options.folder,options.output,options.online)
