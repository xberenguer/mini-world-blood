"""Rebuild or check the small Flamingo Wash run list without writing any files.

python3 -IB tools/terrain/frias/wash.py nevada-latest.osm.pbf SURVEY [--emit]
SURVEY contains the checked neutral south.bin and sun.bin. Only pyosmium
and the standard library are required. Geometry © OpenStreetMap contributors,
ODbL 1.0, Nevada 2026-12-26. See docs/FLAMINGOWASH.md.
"""
import argparse
from collections import defaultdict
import hashlib
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import northgolf as grid

WASH, SOUTH, NORTH, PARK = 1460865483, 144461368, 847804476, 27503738
PINS = {
    'south.bin': '2252f0a94d3d844aafe24ea0a8e00d451679caa0c2e57d9bca5fcc198047a3fe',
    'sun.bin': 'f20f3d95814a825a1114339e27ed5f7f9ca82f6e1fa15fcaab0ead93f0054fdf',
}
AREA = 3456 * 1536


def check(path, digest):
    with path.open('rb') as f:
        grid.require(hashlib.file_digest(f, 'sha256').hexdigest() == digest, path.name)


def rings(pbf):
    import osmium as osm

    check(pbf, grid.PINS['nevada-latest.osm.pbf'])
    pool = osm.io.ThreadPool(1)
    tags = osm.filter.TagFilter(('natural', 'water'), ('leisure', 'park'), ('landuse', 'residential'))
    refs = {}
    for w in osm.FileProcessor(pbf, osm.osm.WAY, thread_pool=pool).with_filter(tags):
        if w.id not in (WASH, SOUTH, NORTH, PARK):
            continue
        grid.require(w.is_closed() and w.id not in refs, w.id)
        if w.id == WASH:
            grid.require(w.tags.get('natural') == 'water' and w.tags.get('water') == 'stream'
                         and w.tags.get('intermittent') == 'yes' and 'tunnel' not in w.tags
                         and w.tags.get('layer', '0') == '0', 'Open intermittent reach')
        elif w.id == PARK:
            grid.require(w.tags.get('leisure') == 'park', w.id)
        else:
            grid.require(w.tags.get('landuse') == 'residential', w.id)
        refs[w.id] = [n.ref for n in w.nodes]
    grid.require(len(refs) == 4, 'Rings')
    wanted = {n for ids in refs.values() for n in ids}
    # A sparse set avoids indexing the full range of Nevada node IDs.
    nodes = {}
    for node in osm.FileProcessor(pbf, osm.osm.NODE, thread_pool=pool):
        if node.id in wanted:
            nodes[node.id] = grid.project(node.location)
            if len(nodes) == len(wanted):
                break
    return {w: [nodes[n] for n in ids] for w, ids in refs.items()}


def footprint(ways):
    # Three bits per tap, TL/TR/BL/BR. Zero denotes wash. Distinguish both
    # banks, park and bare ground even when several occur in a single cell.
    mask, codes = defaultdict(int), {}
    for key, bit in grid.taps(ways[WASH]):
        x, y = grid.world(key)
        if x >= -99 and y < 1536:
            mask[x, y] |= bit
    grid.require((len(mask), sum(m.bit_count() for m in mask.values())) == (1671, 6372), 'South cut')
    for p, bits in mask.items():
        codes[p] = [0 if bits & (1 << i) else 4 for i in range(4)]
    for code, way in enumerate((SOUTH, NORTH, PARK), 1):
        for key, bit in grid.taps(ways[way]):
            p = grid.world(key)
            if p in codes:
                tap = bit.bit_length() - 1
                grid.require(codes[p][tap] == 4, 'Overlapping bank')
                codes[p][tap] = code
    return codes


def average(values):
    a, b, c, d = values
    return ((a + c) // 2 + (b + d) // 2) // 2


def pond(x, y, codes):
    """Reproduce map_span, water_day and the no-glow water_night endpoint."""
    colors, nights = [], []
    for i, bank in enumerate(codes):
        u, v = 2 * (x + 99) + i % 2, 2 * y + i // 2
        seed = grid.grain(u, v)
        shift = seed % 17 - 8
        if bank == 0:
            # ID % 7 == 0, tag 8. Inverted display RGB before grain.
            base = (47, 77, 71)
            l = (32 * 54 + 104 * 183 + 99 * 19) // 256 + shift
            nights.append((4 + l // 24, 9 + l // 13, 14 + l // 8))
        elif bank == 4:
            base = (210, 181, 158)
            shift = grid.grain(u // 2, v // 2) % 12 + seed % 16 + grid.grain(u // 19, v // 11) % 7 - 16
        else:
            base = (121, 145, 67) if bank == 3 else (189, 164, 147)
            shift += (SOUTH, NORTH, PARK)[bank - 1] % 31 - 15
            if bank == 3:
                shift += grid.grain(u // 4, v // 3) % 29 - 14
        colors.append(tuple(c + shift for c in base))
    light = bytes(max(lo, (6 * average(ch) - bias) // 5)
                  for ch, bias, lo in zip(zip(*colors), (251, 234, 209), (6, 6, 12)))
    dark = bytes(map(average, zip(*nights))) if len(nights) == 4 else b''
    return int.from_bytes(light, 'big'), int.from_bytes(dark, 'big')


def survey(root, mask):
    for name, digest in PINS.items():
        check(root / name, digest)
    samples = {}
    with (root / 'south.bin').open('rb') as src:
        def color(k):
            src.seek(32 + 4 * k)
            return int.from_bytes(src.read(3), 'little')

        for x, y in mask:
            k = 3456 * y + x + 99
            samples[(y + 1664) * 5760 + x + 867] = [color(k), color(k + AREA)]
    with (root / 'sun.bin').open('rb') as src:
        for x, y in mask:
            a, b = x + 867, y + 1664
            src.seek(33 + 2 * ((b // 2) * 2880 + a // 2))
            if not src.read(1)[0] & (1 << (a % 2 + 2 * (b % 2))):
                samples.pop(b * 5760 + a)
        src.seek(grid.SOLAR_BASE)
        for key, old, new in struct.iter_unpack('<III', src.read()[:-4]):
            if key in samples and samples[key][0] == old:
                samples[key][0] = new
    return samples


def runs(root, ways):
    mask = footprint(ways)
    colors = survey(root, mask)
    selected, dark, words = {}, 0, []
    digest = hashlib.sha256()
    for (x, y), codes in sorted(mask.items(), key=lambda item: item[0][::-1]):
        wet, quiet = pond(x, y, codes)
        day, night = colors.get((y + 1664) * 5760 + x + 867, (-1, -1))
        if wet != day:
            continue
        bits = sum(1 << i for i, c in enumerate(codes) if c == 0)
        digest.update(struct.pack('<iiB', x, y, bits))
        dark += quiet == night
        material = sum(c << (3 * i) for i, c in enumerate(codes))
        selected[x, y] = (material, day, night)
        if words and words[-1][1:] == [y, x, material]:
            words[-1][2] += 1
        else:
            words.append([x, y, x + 1, material])
    grid.require(digest.hexdigest() == '5de643463eb3cbbf17986cc9ab0b56a94d1cc7e31160c35f9e2e68305e25da6e',
                 'Approved ground or road and canopy exclusions changed')
    grid.require((len(selected), dark, len(words)) == (1503, 1366, 145), 'Coverage')
    packed = []
    for x, y, end, material in words:
        grid.require(-66 <= x < end <= 42 and 1469 <= y < 1536 and end - x <= 32, 'Span')
        packed.append((((y - 1469) * 128 + x + 66) << 17) | ((end - x - 1) << 12) | material)
    return packed, selected


def emit(words):
    lines = ['namespace projector', '', '// Generated by tools/terrain/frias/wash.py.',
             '// Flamingo Wash and adjoining banks © OpenStreetMap contributors, ODbL 1.0.',
             '// Local row * 128 + column, five bits of length minus one, four three-bit materials.',
             'priv fn frias_runs()->[u32;145] {', '    [']
    for i in range(0, len(words), 8):
        row = ','.join(f'0x{w:08x}' + ('u32' if i + j == 0 else '') for j, w in enumerate(words[i:i+8]))
        lines.append('        ' + row + (',' if i + 8 < len(words) else ''))
    return '\n'.join(lines + ['    ]', '}', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pbf', type=Path)
    parser.add_argument('survey', type=Path)
    parser.add_argument('--emit', action='store_true', help='Print the Blood run list to stdout')
    args = parser.parse_args()
    words, _ = runs(args.survey, rings(args.pbf))
    data = emit(words)
    if args.emit:
        sys.stdout.write(data)
    else:
        target = Path(__file__).resolve().parents[3] / 'src' / 'friaswashruns.blood'
        grid.require(target.read_text() == data, target.name)
        print('Flamingo Wash · 145 runs · 1503 exposed day samples · 1366 quiet nights')
