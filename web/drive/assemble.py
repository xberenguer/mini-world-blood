"""Assemble the I-15 viewer from one Wasm module and eight numeric surveys."""
import argparse
import base64
import gzip
import hashlib
import os
from pathlib import Path
import tempfile
import sys

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
from region_transport import REGION_CONNECT, regional_view, regional_worker
from observations import DRIVE_WEATHER
if __package__:
    from .terrain_transport import hosted
else:
    from terrain_transport import hosted
PINS = (
    ("i15-route.bin",44224,"5d928252207f7e5a27746472d64eab631b180f9f068a5c2bd1bb03dfb12c75c6"),
    ("i15-land.bin",19198144,"55423c63a2a5460b969c1a73b426a80feed603bcebf47778253532d4c7cfd227"),
    ("i15-streets.bin",2277700,"ee72d8e503c787f420993abccbf41370f1f60cf90948497c9babffcf8f5758df"),
    ("trip-buildings.bin",4594230,"0e98b9a4bdaa3d7e2c2da11c52e873a276f184e426455581d25dc3a3f5ba0af3"),
    ("i15-height.bin",35942464,"f9920c639946470033f7c6a5779e54856a5fb73ca16fbe290268f3b0277cf3f7"),
    ("i15-return.bin",25588,"bf4fc5c39a4e35ded75446a3869057083ddb85ada461d170ef7b6009b472e832"),
    ("i15-plants.bin",10322496,"aabad5077746f88bc1583add2caf547ea611c3c588c30f4775b89ecb306e67e2"),
    ("i15-wash.bin",2322,"37a59528aa1c4f881cb5c4b8d09d7dc61f97f1f4b16f3e8007567d369cadab32"),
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
    # The high-relief grid has many repeated delta sequences. Level six
    # avoids a long search through nearly equivalent encodings.
    level = 6 if len(raw) >= 32_000_000 or raw[:4] == b"MWX1" else 9
    codec, transport = hosted(raw) if site else (None, raw)
    zipped = gzip.compress(transport,compresslevel=level,mtime=0)
    sha = hashlib.sha256(raw).hexdigest()
    attrs = f'data-size="{len(raw)}" data-digest="{sha}"'
    if site:
        digest = hashlib.sha256(zipped).hexdigest()
        file = site / (digest + ".gz")
        with file.open("xb") as fp:
            fp.write(zipped)
        file.chmod(0o644)
        attrs += f' data-archive="{digest}"'
        if codec:
            attrs += f' data-codec="{codec}"'
        body = ""
    else:
        body = base64.b64encode(zipped).decode("ascii")
    return f'<script type="application/octet-stream" {attrs}>{body}</script>'


def script(name):
    text = (BASE / name).read_text()
    if "</script" in text.lower():
        raise ValueError("Unexpected script terminator")
    return text


def assemble(wasm, folder, target, online=False, *, shared=None):
    if (wasm.is_symlink() or not wasm.is_file() or not 8 <= wasm.stat().st_size <= 8*1024*1024
            or target.exists() or target.is_symlink() or target.resolve().is_relative_to(BASE.parents[1])):
        raise ValueError("Use a regular Wasm file and a fresh destination outside the checkout")
    code = wasm.read_bytes()
    if not code.startswith(b"\0asm\1\0\0\0"):
        raise ValueError("Not a Wasm module")
    pins = list(PINS)
    if any((folder / p[0]).exists() or (folder / p[0]).is_symlink() for p in DRIVE_WEATHER):
        pins.extend(DRIVE_WEATHER)
    layers = [read(folder,p) for p in pins]
    content = (BASE/"index.html").read_text()
    files = [payload(code, None)]
    if shared and (not online or len(pins) == len(PINS)
                   or set(shared) != {pin[0] for pin in DRIVE_WEATHER[:2]}):
        raise ValueError("Expected exactly the regional grid and station report layers")
    for (name, size, digest), data in zip(pins, layers):
        if shared and name in shared:
            # These came from the same validated archive as the drive's own
            # snow survey. Reuse the verified gzip stream.
            key = shared[name]
            if len(key) != 64 or any(c not in "0123456789abcdef" for c in key):
                raise ValueError("Invalid shared layer digest")
            files.append(f'<script type="application/octet-stream" data-size="{size}" '
                         f'data-digest="{digest}" data-archive="{key}" data-share="la"></script>')
        else:
            files.append(payload(data, target.parent if online else None))
    del layers
    replacements = {"@@TERRAIN_NOTICE@@": (BASE.parent/"terrain-notice.html").read_text(encoding="utf-8"),
                    "@@WORKER@@":script("../weather/wire.js") + "\n" + script("worker.js"),
                    "@@SIZES@@":str([len(code)] + [size for _, size, _ in pins]),
                    "@@VIEW@@":regional_view(online, script),
                    "@@ACCESS@@":REGION_CONNECT if online else "'none'"}
    for key, value in replacements.items():
        if content.count(key)!=1:
            raise ValueError(f"Bad template marker {key}")
        content = content.replace(key,value)
    if content.count("@@FILES@@") != 1:
        raise ValueError("Bad template marker @@FILES@@")
    # Keep the offline base64 layers out of repeated Unicode template copies.
    before, after = content.split("@@FILES@@")
    with tempfile.NamedTemporaryFile(dir=target.parent) as fp:
        fp.write(before.encode("utf-8"))
        for i, tag in enumerate(files):
            if i:
                fp.write(b"\n")
            fp.write(tag.encode("ascii"))
        fp.write(regional_worker(online).encode("utf-8"))
        fp.write(after.encode("utf-8"))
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
