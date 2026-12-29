"""Compact, separately versioned desktop terrain. No fabricated MODIS observations."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct

import numpy as np
from pack_mojave import pack_band, manifest
from pack_sphere import crc32c

# The raw float radiance grid is an independently resampled acquisition.
# Check the final night bytes separately against the official LA window.
LIGHT = '2376d0babca438f3ab310839ebd4c8a283c72a2118980f222a96925defdaf6a2'
LA = '89443fbb47bee1f0040f53239f054f8b29df8b528f6406ce1a77de422b5d17d6'

def pack(height, cover, night, local):
    pins, _ = manifest()
    layers = []
    for file, kind, rest, digest in ((height, '<i2', (), pins['height']),
                                     (cover, 'u1', (11,), pins['cover']),
                                     (night, '<f4', (), LIGHT)):
        a = np.load(file, allow_pickle=False, mmap_mode='r')
        if a.shape != (1600, 1920) + rest or a.dtype != np.dtype(kind) or not a.flags.c_contiguous:
            raise ValueError('Invalid terrain layer')
        if sha256(a).hexdigest() != digest:
            raise ValueError(f'Unreviewed input {file}')
        layers.append(a)
    raw = bytearray(struct.pack('<8I', 0x31434a4d, 5, 1920, 1600, 200, 32611, 320000, 4032000))
    empty = np.zeros((12, 64, 1920), dtype=np.uint8)
    for row in range(0, 1600, 64):
        bands = [a[row:row+64] for a in layers]
        chunk = pack_band(*bands, empty, empty, empty[0], empty[0])
        # Only the independently measured 5-byte prefix. Keep it in raster order.
        raster = np.frombuffer(chunk, 'u1').reshape(30,64,64,24).transpose(1,0,2,3)
        raw.extend(raster[..., :5].tobytes())
    la = local.read_bytes()
    if sha256(la).hexdigest() != LA:
        raise ValueError('Unrecognized local LA survey')
    records = np.frombuffer(raw,'u1',offset=32).reshape(1600,1920,5)
    official = np.frombuffer(la[32:-4],'u1').reshape(96,96,24)
    # Original pixel centres E=375700, N=3778500 relative to 320100/4031900.
    if not np.array_equal(records[1267:1363,278:374,:], official[...,:5]):
        raise ValueError('Registration mismatch against LA controls')
    del records
    checksum = crc32c(raw)
    print('CRC32C',hex(checksum),'all 9216 LA ground samples agree')
    raw.extend(struct.pack('<I', checksum))
    print('SHA-256',sha256(raw).hexdigest())
    return raw

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('height','cover','night','local','output'):
        ap.add_argument(name, type=Path)
    args = ap.parse_args()
    data = pack(args.height, args.cover, args.night, args.local)
    with args.output.open('xb') as f:
        f.write(data)
