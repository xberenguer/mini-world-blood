"""Validate shared MJZ1 terrain borders and produce release checks outside Git."""
import argparse
from hashlib import sha256
from pathlib import Path
import zlib

import numpy as np

from mojave_page_sources import origin
from mojave_sections import (HEADER, LIMIT, VERSION, grid, name,
                             pages, unpack, HALO, CELLS, wide)
from pack_mojave_fine import write_new
from pack_sphere import crc32c


def voids(key, centre, classes):
    """Independently classify missing 10 m centres. Keep class zero unknown."""
    r, c = np.nonzero(centre == wide.VOID)
    if not len(r):
        return 0, 0, 0
    west, north = origin(*key)
    cover = classes(west+5+10*c, north-5-10*r)
    return (int(np.sum(cover == 80)), int(np.sum(cover == 0)),
            int(np.sum((cover != 80) & (cover != 0))))


def inventory(folder, partial=False, previous=None, pilot=None, inspect=None):
    """Verify compressed bytes and elevation checksums, then compare borders."""
    rows, heights, edges = {}, {}, {}
    prior = {}
    if previous is not None:
        for line in previous.read_text().splitlines():
            if line and not line.startswith('#'):
                key, length, digest, packed, inflated, *_ = line.split()
                prior[key, int(length), digest] = int(packed, 16), int(inflated, 16)
    for rect in grid():
        key = name(rect)
        path = folder/key
        if partial and not path.exists() and not path.is_symlink():
            continue
        if path.is_symlink() or not path.is_file() or path.stat().st_size > LIMIT:
            raise ValueError(f'absent, link or oversized {key}')
        raw = path.read_bytes()
        z = unpack(raw, rect)
        digest = sha256(raw).hexdigest()
        known = prior.get((key, len(raw), digest))
        if known:
            packed, inflated = known
        else:
            packed = crc32c(raw)
            inflated = crc32c(zlib.decompress(raw[HEADER.size:]))
        i, j, w, h = rect
        for side, peer in [(z[:, :2*HALO], (i-w, j)), (z[:2*HALO], (i, j-h))]:
            other = edges.get((peer, (i, j)))
            if other and sha256(side.tobytes()).digest() != other:
                raise ValueError(f'height mismatch on border of {key} with {peer}')
        edges[(i, j), (i+w, j)] = sha256(z[:, -2*HALO:].tobytes()).digest()
        edges[(i, j), (i, j+h)] = sha256(z[-2*HALO:].tobytes()).digest()
        for address, tile in pages(z, rect):
            if pilot and address in pilot and sha256(tile.tobytes()).digest() != pilot[address]:
                raise ValueError(f'pilot mismatch at {address}')
            centre = tile[HALO:-HALO, HALO:-HALO]
            heights[address] = int(np.sum(centre != wide.VOID))
            if inspect is not None:
                inspect(address, centre)
        inside = z[HALO:-HALO, HALO:-HALO]
        valid = inside[inside != wide.VOID]
        lo, hi = (int(valid.min()), int(valid.max())) if valid.size else ('-', '-')
        rows[key] = (len(raw), digest, packed, inflated, raw[32:64].hex(), len(valid), lo, hi)
    if not rows:
        raise ValueError('empty stage directory')
    return rows, heights


def release(rows):
    checks = ['# USGS 3DEP MJZ1. See docs/world/MOJAVE10.md.',
              '# Source manifest SHA-256 '+VERSION,
              '# File bytes SHA256 CRC32C(file) CRC32C(planes) SHA256(heights) count min_qm max_qm']
    pins = ['namespace projector', '',
            '// Public 10 m Mojave stages in geographic order. Byte length, CRC32C of',
            '// file and inflated byte planes. See tools/check_mojave_sections.py.',
            'const MJZ_PINS:[(u32,u32,u32);240]=[']
    for rect in grid():
        key = name(rect)
        if key in rows:
            length, digest, packed, inflated, surface, valid, lo, hi = rows[key]
            checks.append(f'{key} {length} {digest} {packed:08x} {inflated:08x} {surface} {valid} {lo} {hi}')
            pins.append(f'    ({length}u32,0x{packed:08x}u32,0x{inflated:08x}u32),')
        else:
            pins.append('    (0u32,0u32,0u32),')
    pins[-1] = pins[-1][:-1]
    pins.append(']')
    return ('\n'.join(checks)+'\n').encode('ascii'), ('\n'.join(pins)+'\n').encode('ascii')


def compare(rows, registered, pins, partial):
    manifest, emitted = release(rows)
    if partial:
        approved = {line for line in registered.splitlines() if not line.startswith(b'#')}
        actual = {line for line in manifest.splitlines() if not line.startswith(b'#')}
        if not actual.issubset(approved):
            raise ValueError('unregistered section or changed local bytes')
    elif manifest != registered or emitted != pins:
        raise ValueError('section register differs from the release')


def pilot_pages(path):
    from pack_mojave_pages import directory, decode, PROOF_SHA
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PROOF_SHA:
        raise ValueError('unexpected pilot file')
    return {key: sha256(decode(raw[lo:hi]).tobytes()).digest()
            for key, (lo, hi) in directory(raw).items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--partial', action='store_true')
    parser.add_argument('--previous', type=Path, help='prior verified local cache of CRCs')
    parser.add_argument('--pilot', type=Path, help='verify earlier MJT1 proof overlaps')
    parser.add_argument('--output', type=Path, help='new directory for digest text and Blood constants')
    parser.add_argument('--worldcover', type=Path, help='inspect 10 m voids against original ESA tiles')
    parser.add_argument('--report', type=Path, help='optional directory with MJV1, MJF2 and i15-land.bin')
    args = parser.parse_args()
    pilot = pilot_pages(args.pilot) if args.pilot else None
    status = {}
    inspect = None
    if args.worldcover:
        from check_mojave_pages import classes
        read = classes(args.worldcover)

        def inspect(key, data):
            status[key] = voids(key, data, read)

    rows, heights = inventory(args.folder, args.partial, args.previous, pilot, inspect)
    n = sum(heights.values())
    print(f'{len(rows)} sections, {len(heights)} pages, {n} of {len(heights)*CELLS**2} valid heights')
    print(f'{sum(v[0] for v in rows.values())} bytes, {n/10000:.4f} km2 measured')
    if pilot:
        print(f'{len(set(heights) & set(pilot))} exact pilot pages')
    if status:
        water, unknown, other = map(sum, zip(*status.values()))
        print(f'10 m void centres on 2021 water {water}, unknown {unknown}, other {other}')
        if n+water+unknown+other != len(heights)*CELLS**2:
            raise ValueError('unclassified void counts')
    manifest, pins = release(rows)
    if args.output:
        from pack_mojave_fine import external
        external(args.output).mkdir(parents=True)
        write_new(args.output/'mojave_10m_sections.txt', manifest)
        write_new(args.output/'mojavesectionpins.blood', pins)
    else:
        root = Path(__file__).resolve().parents[1]
        compare(rows, (root/'tools/mojave_10m_sections.txt').read_bytes(),
                (root/'src/mojavesectionpins.blood').read_bytes(), args.partial)
    if args.report:
        import csv
        import io
        from check_mojave_pages import coverage
        report, _ = coverage(args.report, pages=heights)
        selected = [r for r in report if r['valid10'] != '']
        outside = [r for r in selected if r['drive_m2'] == 0]
        print(f"{len(outside)} pages outside drive containing {sum(r['valid10'] for r in outside)} valid sites")
        road = [r for r in selected if r['drive_m2'] > 0]
        if all(r['valid10'] == CELLS**2 for r in road):
            drive = sum(r['drive_m2'] for r in road)
            print(f'{drive} m2 on drive footprint and {n*100-drive} m2 away from it')
        if status:
            for r in report:
                key = (r['col'], r['row'])
                r['void10_water'], r['void10_unknown'], r['void10_other'] = status.get(key, ('', '', ''))
        if args.output:
            out = io.StringIO()
            writer = csv.DictWriter(out, fieldnames=report[0], lineterminator='\n')
            writer.writeheader()
            writer.writerows(report)
            write_new(args.output/'coverage.csv', out.getvalue().encode('ascii'))


if __name__ == '__main__':
    main()
