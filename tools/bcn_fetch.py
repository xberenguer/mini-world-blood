"""Fetch the exact public geographic inputs for Barcelona, never artwork or game code."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha1, sha256
import http.client
import json
from pathlib import Path
import re
import threading
import time
from urllib.request import Request, urlopen

from bcn_pack import REVISION
from bcn_terrain import fetch_cover

SELECTION = re.compile(r"public/data/(?:cells/-?\d+_-?\d+|outline|port/(?:berths|quay-fingers)|land|woods|streets|transit/(?:bus|net|buspath))\.json")
MANIFEST = "dd4b5c1335c2976de2623325a5b7d3b04871bf6af97b37c754de42a9257a9a8b"
HEADERS = {"User-Agent": "Mini-World-Blood-Barcelona-Geography"}
LOCAL = threading.local()


def select(tree):
    if tree["sha"] != REVISION or tree["truncated"]:
        raise ValueError("incomplete reference tree")
    files = sorted((p["path"], p["size"], p["sha"]) for p in tree["tree"]
                   if p["type"] == "blob" and SELECTION.fullmatch(p["path"]))
    digest = sha256(json.dumps(files, separators=(",", ":")).encode()).hexdigest()
    if digest != MANIFEST:
        raise ValueError("unexpected reference manifest")
    return files


def receive(root, entry):
    name, size, pin = entry
    target = root / name
    if not target.resolve().is_relative_to(root) or target.is_symlink():
        raise ValueError("unexpected geographic path")
    target.parent.mkdir(exist_ok=True, parents=True)
    for attempt in range(4):
        try:
            if target.exists():
                if not target.is_file() or target.stat().st_size != size:
                    raise ValueError(f"existing file has unexpected size {name}")
                raw = target.read_bytes()
            else:
                if not getattr(LOCAL, "client", None):
                    LOCAL.client = http.client.HTTPSConnection("raw.githubusercontent.com", timeout=40)
                client = LOCAL.client
                client.request("GET", f"/jcllobet/volta/{REVISION}/{name}", headers=HEADERS)
                with client.getresponse() as response:
                    if response.status != 200:
                        raise OSError(f"{response.status} while reading {name}")
                    raw = response.read(size+1)
            # Match the blob hashes in the SHA-256 pinned reference list.
            if len(raw) != size or sha1(b"blob %d\0" % size + raw).hexdigest() != pin:
                raise ValueError(f"changed survey file {name}")
            if not target.exists():
                with target.open("xb") as out:
                    out.write(raw)
            return size
        except (http.client.HTTPException, OSError):
            if getattr(LOCAL, "client", None):
                LOCAL.client.close()
                LOCAL.client = None
            if attempt == 3:
                raise
            time.sleep(1 << attempt)


def fetch(root):
    root = Path(root).resolve()
    if root.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("select an input directory outside the checkout")
    url = f"https://api.github.com/repos/jcllobet/volta/git/trees/{REVISION}?recursive=1"
    with urlopen(Request(url, headers=HEADERS), timeout=45) as response:
        files = select(json.loads(response.read(4 * 1024**2)))
    with ThreadPoolExecutor(max_workers=4) as pool:
        total = sum(pool.map(lambda entry: receive(root, entry), files))
    cover = root / "terrain/icgc-2024.png"
    if not cover.resolve().is_relative_to(root) or cover.is_symlink():
        raise ValueError("unexpected terrain path")
    if not cover.exists():
        fetch_cover(cover)
    print(f"Verified {len(files)} public inputs, {total:,} bytes, plus the ICGC cover layer")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    fetch(parser.parse_args().directory)
