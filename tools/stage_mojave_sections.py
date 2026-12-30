"""Plan or produce the measured 10 m coverage in bounded, restartable stages.

No network without --download. See docs/world/MOJAVE10.md for budgets.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from time import monotonic

import numpy as np

import mojave_page_sources as source
import mojave_sections as sections
from pack_mojave_fine import external, write_new


def filename(root, chunk):
    name, off, n, digest = chunk
    return root/f'{name}-{off}-{n}.bin'


class Sweep(source.Session):
    def __init__(self, cache, heads, black, download, temporary):
        super().__init__(cache, heads, black, download)
        self.temporary = temporary

    def range_data(self, chunk):
        name, off, n, digest = chunk
        path = filename(self.cache, chunk)
        if not path.exists():
            path = filename(self.temporary, chunk)
        return source.checked(path, n, digest)

    def fetch(self, chunk):
        # Persistent caches are read-only. Only a new, private temporary
        # directory contains files that can be retired during this sweep.
        name, off, n, digest = chunk
        if filename(self.cache, chunk).exists():
            self.range_data(chunk)
            return 0
        if not self.download:
            raise ValueError('missing range, run with --download to allow network')
        rec = self.items[name]
        raw = source.sheets.fetch(source.sheet_url(rec)+'.tif', digest, off, n, rec['size'])
        write_new(filename(self.temporary, chunk), raw)
        return n


def run(args, tmp):
    if sha256(source.sheets.MANIFEST.read_bytes()).hexdigest() != sections.VERSION:
        raise ValueError('source manifest edition differs')
    session = Sweep(args.cache, args.metadata, args.black, args.download, tmp)
    rectangles = [tuple(args.rect)] if args.rect else sections.grid()
    pending = []
    stored = 0
    for rect in rectangles:
        if args.output and (args.output/sections.name(rect)).exists():
            sections.read(args.output, rect)
            stored += (args.output/sections.name(rect)).stat().st_size
        else:
            pending.append(rect)
    if args.count is not None:
        if args.count < 1:
            raise ValueError('count must be positive')
        pending = pending[:args.count]
    groups = sections.plan(session, pending)
    jobs = list(sections.schedule(groups))
    missing = sum(chunk[2] for _, start, _, _ in jobs for chunk in start
                  if not filename(args.cache, chunk).exists())
    peak = max((n for _, _, _, n in jobs), default=0)
    print(f'{len(jobs)} pending, {stored} held, {missing} new source bytes, {peak} peak source bytes', flush=True)
    if not args.output or not jobs:
        return
    if missing > args.source_limit or peak > args.cache_limit:
        raise ValueError('range or cache budget exceeded')
    if missing and not args.download:
        raise ValueError('insufficient local sources')

    def cost(chunks):
        return sum(q[2] for q in chunks if not filename(args.cache, q).exists())

    acquired = 0
    future = None
    start_time = monotonic()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for step, (rect, start, stop, live) in enumerate(jobs, 1):
            if future is None:
                if shutil.disk_usage(tmp).free < args.reserve+cost(start)+sections.LIMIT:
                    raise ValueError('free disk reserve reached, completed sections retained')
                future = pool.map(session.fetch, start)
            acquired += sum(future)
            future = None
            # Overlap at most one further section with CPU work. Share the
            # same bounded workers and account for the transient high mark.
            room = shutil.disk_usage(tmp).free-args.reserve-sections.LIMIT
            if room < 0:
                raise ValueError('free disk reserve reached, completed sections retained')
            if step < len(jobs):
                upcoming = jobs[step][1]
                budget = cost(upcoming)
                if live+budget <= args.cache_limit and budget <= room:
                    future = pool.map(session.fetch, upcoming)
            z = sections.mosaic(session, rect)
            raw = sections.section(z, rect)
            if not np.array_equal(sections.unpack(raw, rect), z):
                raise ValueError('lossy section transfer')
            if stored+len(raw) > args.output_limit:
                raise ValueError('output budget exceeded')
            if shutil.disk_usage(tmp).free < args.reserve+len(raw):
                raise ValueError('free disk reserve reached, completed sections retained')
            path = args.output/sections.name(rect)
            write_new(path, raw)
            if not np.array_equal(sections.read(args.output, rect), z):
                raise ValueError('stored file differs')
            stored += len(raw)
            for chunk in stop:
                filename(tmp, chunk).unlink(missing_ok=True)
            print(f'{step}/{len(jobs)} {path.name} {len(raw)} {sha256(raw).hexdigest()} '
                  f'held {stored} acquired {acquired} seconds {monotonic()-start_time:.1f}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--metadata', type=Path)
    parser.add_argument('--black', type=Path)
    parser.add_argument('--download', action='store_true')
    parser.add_argument('--rect', type=int, nargs=4, metavar=('COL', 'ROW', 'WIDTH', 'HEIGHT'))
    parser.add_argument('--output', type=Path)
    parser.add_argument('--workers', type=int, choices=[1, 2, 3], default=2)
    parser.add_argument('--count', type=int, help='stop after this many new sections')
    parser.add_argument('--source-limit', type=int, default=160*1024**2)
    parser.add_argument('--cache-limit', type=int, default=220*1024**2)
    parser.add_argument('--output-limit', type=int, default=780*1024**2)
    parser.add_argument('--reserve', type=int, default=3*1024**3, help='free bytes to preserve')
    args = parser.parse_args()
    if args.output:
        external(args.output).mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=args.output) as tmp:
        run(args, Path(tmp))


if __name__ == '__main__':
    main()
