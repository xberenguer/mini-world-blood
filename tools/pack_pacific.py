"""Pack pinned NASA Blue Marble base RGB, registered to the EAR1 survey."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct

import numpy as np
from pack_sphere import crc32c

# Jan, Apr, Jul, Oct 2004. Each file is the unmodified 2,048 x 1,536
# window starting at (2752, 2560) of the 21,600 x 10,800 base map.
PINS = {
    '01': 'f2f65af7bb8c8a2551c7b3021f58f58c455e969369e95285cf484a3bea4dbf11',
    '04': '4f82abb03aa41d96f8b264394ba4c3204501aefd94c012e41b888cdd30817bc6',
    '07': '6e2bfb32f553a58d16ad288e717d95011acef3de9c3dfc9837377ac92edcc463',
    '10': '359938b96d534257879f2a19a2e4d023fdc0ac151c76a349f756b97015153151',
}


def pack(folder, night):
    months = []
    for month, digest in PINS.items():
        path = folder / f'2004-{month}.npy'
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Unreviewed input {path}')
        a = np.load(path, allow_pickle=False, mmap_mode='r')
        if a.dtype != np.uint8 or a.shape != (1536, 2048, 3):
            raise ValueError(f'Invalid grid {path}')
        months.append(a)
    if sha256(night.read_bytes()).hexdigest() != 'fd0ba6407164e7856eb03cf14c2ca9fea71371e4022fc0849834d5cced79f075':
        raise ValueError('Unreviewed regional night observation')
    light = np.load(night, allow_pickle=False, mmap_mode='r')
    if light.dtype != np.dtype('<f4') or light.shape != (1536, 2048) or not np.isfinite(light).all():
        raise ValueError('Invalid radiance grid')
    # Match mojave_night's response to radiance and low background.
    # The high byte holds only the measured night contribution.
    def display(a):
        code = np.rint(28.0 * np.log1p(np.maximum(0, a.astype(np.float64))))
        return np.rint(255 * np.clip((code - 11) / 113, 0, 1)**2).astype('u1')

    # BGR makes a 32-bit little-endian read and mask sufficient. The
    # final triplet ends immediately before the separate night byte.
    raw = bytearray(struct.pack('<4s7I', b'PAC2', 2048, 1536, 2752, 2560, 60, 2004, 13))
    for y in range(0, 1536, 64):
        block = np.empty((64, 2048, 13), dtype='u1')
        for i, month in enumerate(months):
            block[:,:,3*i:3*i+3] = month[y:y+64,:,::-1]
        block[:,:,12] = display(light[y:y+64])
        raw.extend(block.tobytes())
    checksum = crc32c(raw)
    raw.extend(struct.pack('<I', checksum))
    print(f'PAC2 {checksum:#010x} {len(raw)} bytes SHA256 {sha256(raw).hexdigest()}')
    return raw


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', type=Path)
    ap.add_argument('night', type=Path)
    ap.add_argument('output', type=Path)
    args = ap.parse_args()
    data = pack(args.folder, args.night)
    with args.output.open('xb') as f:
        f.write(data)
