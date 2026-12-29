"""Fetch the pinned, public USDA NAIP windows for offline verification only."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np
import shapely as sh

from . import east_edges as edges
from .east_mask import ROOT


SERVICE = ("https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/"
           "naip/conus_naip/ImageServer/exportImage")
INVENTORY = Path(__file__).with_name("east_naip.txt")
# Survey date 2024-05-16. No default mosaic, current-year fallback or basemap.
RASTERS = {126215, 126216, 126217, 126218, 126219, 126221}


def windows():
    rows = {}
    for line in INVENTORY.read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        raster, x, y, w, h, rgb, rsha, nir, nsha = line.split()
        key = tuple(map(int, (raster, x, y, w, h)))
        size = key[3:]
        if (key[0] not in RASTERS or key in rows or not 665000 <= key[1] <= 680000 or
                not 3985000 <= key[2] <= 4000000 or min(size) < 42 or max(size) > 2048):
            raise ValueError("Unexpected NAIP window")
        pins = ((int(rgb), rsha), (int(nir), nsha))
        for length, digest in pins:
            if not 0 < length <= 10 << 20 or len(bytes.fromhex(digest)) != 32:
                raise ValueError("Invalid NAIP pin")
        rows[key] = pins
    if len(rows) != 42 or sum(w * h for _, _, _, w, h in rows) != 64888100:
        raise ValueError("Incomplete east survey")
    return rows


def url(key, color, *, step=edges.STEP):
    raster, x, y, w, h = key
    region = f"{x:.2f},{y:.2f},{x + w * step:.2f},{y + h * step:.2f}"
    rule = dict(mosaicMethod="esriMosaicLockRaster", lockRasterIds=[raster])
    query = dict(bbox=region, bboxSR=32611, imageSR=32611, size=f"{w},{h}",
                 format="png24" if color else "png", bandIds="0,1,2" if color else "3",
                 mosaicRule=json.dumps(rule, separators=(",", ":")),
                 interpolation="RSP_BilinearInterpolation", adjustAspectRatio="false", f="image")
    return SERVICE + "?" + urlencode(query)


def read(folder, key, color, pin, fetch=False, *, step=edges.STEP):
    length, digest = pin
    path = folder / ("-".join(map(str, key)) + ("-rgb.png" if color else "-nir.png"))
    if path.is_symlink():
        raise ValueError("Expected a regular NAIP window")
    acquire = fetch and not path.exists()
    if acquire:
        req = Request(url(key, color, step=step), headers={
            "User-Agent": "MiniWorldTerrain/1.0 (numerical footprint review)"})
        with urlopen(req, timeout=75) as src:
            data = src.read(length + 1)
    else:
        if not path.is_file() or path.stat().st_size != length:
            raise ValueError(f"Prepare pinned NAIP window {path.name}")
        data = path.read_bytes()
    if len(data) != length or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected NAIP edition {path.name}")
    if acquire:
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
            tmp.write(data)
        try:
            os.link(tmp.name, path)
        finally:
            Path(tmp.name).unlink()
        time.sleep(1)
    return data


def fetch(folder):
    if folder.is_symlink() or folder.resolve().is_relative_to(ROOT):
        raise ValueError("Keep the verification cache outside Git")
    folder.mkdir(exist_ok=True, parents=True)
    count = 0
    for key, (rgb, nir) in windows().items():
        count += len(read(folder, key, True, rgb, fetch=True))
        count += len(read(folder, key, False, nir, fetch=True))
    print(f"{count:,} bytes verified, USDA NAIP 2024-05-16")


def observation(folder, key, pins):
    from PIL import Image
    result = np.empty((key[4], key[3], 4), dtype="u1")
    for color, pin in zip((True, False), pins):
        data = read(folder, key, color, pin)
        with Image.open(io.BytesIO(data)) as photo:
            if photo.size != key[3:] or photo.mode != ("RGB" if color else "L"):
                raise ValueError("Unexpected NAIP band dimensions")
            if color:
                result[:, :, :3] = np.asarray(photo)
            else:
                result[:, :, 3] = np.asarray(photo)
    return result


def contained(bounds, key):
    # Complete rings plus the most distant control, edge and alignment tap.
    _, x, y, w, h = key
    a, b, c, d = bounds.T
    margin = 21 * edges.STEP
    return ((a >= x + margin) & (b >= y + margin) &
            (c < x + w * edges.STEP - margin) & (d < y + h * edges.STEP - margin))


def evidence(folder, test, reference, *, registry=None, observed=None):
    candidates = edges.metric(test)
    # Bound temporary coordinate arrays on a valley-wide control set.
    anchors = (edges.metric(reference) if len(reference) <= 32768 else
               np.concatenate([edges.metric(reference[i:i + 32768])
                               for i in range(0, len(reference), 32768)]))
    bounds, controls = sh.bounds(candidates), sh.bounds(anchors)
    seen = np.zeros(len(test), dtype=bool)
    clean = np.zeros(len(test), dtype=bool)
    scores = np.zeros((len(test), 5, 5))
    used = 0
    survey = windows() if registry is None else registry
    for key, pins in survey.items():
        raw = observation(folder, key, pins)
        _, x, y, _, h = key
        chosen = np.flatnonzero(contained(bounds, key) & ~seen)
        if not len(chosen):
            continue
        top = y + h * edges.STEP
        others = anchors[contained(controls, key)]
        offset = edges.registration(raw, edges.local(others, x, top))
        if offset is None:
            continue
        clean[chosen], scores[chosen] = edges.verify(
            raw, edges.local(candidates[chosen], x, top), offset)
        seen[chosen] = True
        used += 1
    print(f"{used} aligned windows, {seen.sum()} checked, {clean.sum()} clear cores")
    if observed is not None:
        observed[:] = seen
    return clean, scores


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    fetch(parser.parse_args().folder)
