"""Rebuild individual 2 m LA land-material tiles. Never save the USDA imagery."""
import argparse
import hashlib
import io
import json
import os
import re
from pathlib import Path
import struct
import tempfile
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from la_basin_sources import AIR, USDA, pins, verify
from pack_la_grain import BASE, NORTH, WEST
from pack_sphere import crc32c

TILE = 8000
N = 4000
SIZE = 4500068
HERE = Path(__file__).resolve()
MANIFEST = HERE.with_name("la_detail_inputs.txt")


def tiles():
    """North-first IDs. Keep the 16 km parent mosaic order exactly."""
    for name, (_, _, ids) in pins().items():
        m = AIR.fullmatch(name)
        if not m:
            continue
        x, y = map(int, m.groups())
        for e in (x, x+TILE):
            for n in (y, y+TILE):
                index = (NORTH-n-TILE)//TILE*16 + (e-WEST)//TILE
                if not (0 <= index < 192 and 1 <= len(ids) <= 20):
                    raise ValueError("Unexpected basin tile")
                yield index, (e, n, ids)


def sample_url(e, n, ids):
    rule = dict(mosaicMethod="esriMosaicLockRaster", lockRasterIds=ids)
    params = dict(bbox=f"{e},{n},{e+TILE},{n+TILE}", bboxSR=32611, imageSR=32611,
                  size="4000,4000", format="jpg", compressionQuality=90, bandIds="0,1,2",
                  mosaicRule=json.dumps(rule, separators=(",", ":")),
                  interpolation="RSP_BilinearInterpolation", adjustAspectRatio="false", f="image")
    return USDA + "?" + urlencode(params)


def sample(spec):
    from PIL import Image
    req = Request(sample_url(*spec), headers={"User-Agent": "MiniWorldTerrain/1.0 (geographic analysis)"})
    with urlopen(req, timeout=150) as response:
        data = response.read(25000001)
    if not data or len(data) > 25000000:
        raise ValueError("Invalid window length")
    pic = Image.open(io.BytesIO(data))
    if pic.format != "JPEG" or pic.mode != "RGB" or pic.size != (N, N):
        raise ValueError("Invalid 2 m window")
    pic.load()
    return pic, hashlib.sha256(data).hexdigest()


def classify(rgb, land):
    """Encode four relative strengths at 2 m and a range at 8 m.

    Remove each patch mean. Do not treat static deep shadows as black
    paint or burn bright roofs into the land. A flat patch can stay flat.
    """
    import numpy as np
    if rgb.ndim != 3 or rgb.shape[2] != 3 or tuple(4*i for i in land.shape) != rgb.shape[:2]:
        raise ValueError("Unexpected 8 m mask shape")
    if rgb.shape[1] % 8 or rgb.dtype != np.uint8 or land.dtype != np.bool_:
        raise ValueError("Invalid material block")
    r, g, b = np.moveaxis(rgb.astype(np.int16), 2, 0)
    y = (2*r + 5*g + b + 4)//8
    h, w = land.shape
    cells = y.reshape(h, 4, w, 4)
    mean = (cells.sum(axis=(1,3), dtype=np.int32)+8)//16
    residual = cells - mean[:,None,:,None]
    # The mean absolute deviation gives a robust local contrast ceiling.
    amplitude = np.abs(residual).sum(axis=(1,3), dtype=np.int32)
    gain = np.minimum(15, (amplitude + 20)//50)
    gain[~land | (mean >= 245)] = 0
    limit = gain[:,None,:,None]*3
    q = ((residual < -limit).astype(np.uint8) +
         (residual < 0).astype(np.uint8) +
         (residual > limit).astype(np.uint8)*3)
    # Decode 0 as light, 1 as shade, 2 as darker, 3 as brighter.
    q *= gain[:,None,:,None] != 0
    q = q.reshape(h*4, w, 4)
    packed = q[:,:,0] | q[:,:,1]<<2 | q[:,:,2]<<4 | q[:,:,3]<<6
    ranges = (gain[:,::2] | gain[:,1::2]<<4).astype(np.uint8)
    return packed.tobytes(), ranges.tobytes(), int(np.count_nonzero(gain))


def mask(basin, index):
    import numpy as np
    raw = np.memmap(basin, dtype="<u2", shape=(3000, 4000), mode="r", offset=64)
    top, left = index//16*250, index%16*250
    return ((raw[top:top+250, left:left+250] >> 12) != 8).repeat(4, 0).repeat(4, 1)


def encode(index, spec, pic, land):
    import numpy as np
    if not 0 <= index < 192 or land.shape != (1000,1000) or pic.size != (N,N):
        raise ValueError("Inconsistent detail dimensions")
    e, n, ids = spec
    out = bytearray(struct.pack("<4s15I", b"LAD2", SIZE, 32611, e, n+TILE,
                                N, N, 2, 8, 2024, 0x09fe2c4c, index, 0, 0, 0, 0))
    ends = bytearray()
    observed = 0
    for y in range(0, N, 200):
        rgb = np.asarray(pic.crop((0,y,N,y+200)))
        signs, amplitude, active = classify(rgb, land[y//4:(y+200)//4,:])
        out.extend(signs)
        ends.extend(amplitude)
        observed += active
    out.extend(ends)
    crc = crc32c(out)
    out.extend(struct.pack("<I",crc))
    if len(out) != SIZE:
        raise ValueError("Inconsistent encoded size")
    return out, crc, observed


def product(index, spec, basin, folder, lock):
    if folder.resolve().is_relative_to(HERE.parents[1]):
        raise ValueError("Keep survey data outside Git")
    dest = folder / f"la-detail-{index}.bin"
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(dest)
    land = mask(basin, index)
    if not land.any():
        return None
    pic, digest = sample(spec)
    if digest != lock[0]:
        raise ValueError("Different imagery edition")
    data, crc, sites = encode(index, spec, pic, land)
    sha = hashlib.sha256(data).hexdigest()
    row = (digest, sha, f"{crc:08x}", str(int(land.sum())), str(sites))
    if tuple(lock) != row:
        raise ValueError("Different classifications or coverage")
    with tempfile.NamedTemporaryFile(dir=folder) as f:
        f.write(data)
        f.flush()
        os.link(f.name, dest)
    return row


def reviewed():
    result = {}
    for line in MANIFEST.read_text(encoding="ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        i, a, b, crc, valid, sites = line.split()
        k = int(i)
        if (not 0 <= k < 192 or k in result or
                not all(re.fullmatch("[0-9a-f]{64}", x) for x in (a, b)) or
                not re.fullmatch("[0-9a-f]{8}", crc) or int(crc, 16) == 0 or
                not 0 <= int(sites) <= int(valid) <= 1000000 or int(valid) == 0):
            raise ValueError("Invalid tile pin")
        result[k] = a, b, crc, valid, sites
    if len(result) != 149 or sum(int(t[3]) for t in result.values()) != 135736432:
        raise ValueError("Incomplete land coverage")
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("basin", type=Path)
    cli.add_argument("folder", type=Path)
    cli.add_argument("tile", type=int, nargs="*")
    cli.add_argument("--download", action="store_true")
    a = cli.parse_args()
    verify(a.basin, BASE)
    source, locks = dict(tiles()), reviewed()
    order = a.tile or sorted(locks)
    if any(k not in locks or k not in source for k in order):
        cli.error("A tile has no reviewed land observations")
    if a.folder.resolve().is_relative_to(HERE.parents[1]):
        cli.error("Keep survey data outside Git")
    for k in order:
        out = a.folder / f"la-detail-{k}.bin"
        if a.download and not out.exists():
            a.folder.mkdir(mode=0o700, parents=True, exist_ok=True)
            product(k, source[k], a.basin, a.folder, locks[k])
        verify(out, (SIZE, locks[k][1], ()))
        print("verified", k, flush=True)


if __name__ == "__main__":
    main()
