"""Prepare private, padded metro vector clips from the local pinned sources.

Run as tools.terrain.premises.prefetch or point PYTHONPATH at the project.
The destination must be new or empty. Its manifest is committed only after
every gzip stream has been checked. For a manifest entry spec use
districtsurvey.read(folder, name + "-osm", spec["osm"]) and likewise for
overture. Bounds are [west, south, east, north] in EPSG:32611 metres.
The source readers retain complete ways and buildings, including halo copies.
"""

import argparse
import gzip
import hashlib
import json
import os
import resource
import shutil
import time
from pathlib import Path

STEP, PAD = 2000, 180
LIMIT = 128 * 1024
MIN_FREE = 2 * 1024**3
KINDS = ("osm", "overture")


def selection(rows):
    """Bounds are inclusive on the southwest corner, as in the density grid."""
    result = {}
    for x, y, count in sorted(rows):
        if count < 8 or not (640000 <= x <= 696000 and 3976000 <= y <= 4024000):
            continue
        name = f"Grid{x}_{y}"
        if x % STEP or y % STEP or name in result:
            raise ValueError(f"Unexpected or duplicate density cell {name}")
        result[name] = {
            "bounds": [x - PAD, y - PAD, x + STEP + PAD, y + STEP + PAD],
            "buildings": count,
            "rows": {},
        }
    if not result:
        raise ValueError("No selected density cells")
    return result


def headroom(folder):
    free = shutil.disk_usage(folder).free
    available = next(
        int(row.split()[1]) * 1024
        for row in Path("/proc/meminfo").read_text().splitlines()
        if row.startswith("MemAvailable:")
    )
    print(
        f"Available MiB   RAM {available >> 20}   destination {free >> 20}", flush=True
    )
    if min(available, free) <= MIN_FREE:
        raise SystemExit(
            "Need more than 2 GiB each in MemAvailable and destination free space"
        )


def peak():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


class Clip:
    """A bounded text sink. One gzip member per batch, one file open at once.

    Only the current batch has a deflater. Python gzip, including ds.read,
    joins the members transparently. Update SHA-256 in original row order.
    """

    def __init__(self, path):
        self.path = path
        self.pending = bytearray()
        self.sha = hashlib.sha256()
        self.rows = 0
        self.started = False

    def write(self, text):
        data = text.encode("utf-8")
        self.sha.update(data)
        self.pending.extend(data)
        self.rows += 1
        if len(self.pending) >= LIMIT:
            self.flush()
        return len(text)

    def flush(self):
        if self.pending or not self.started:
            # Also emit a valid empty member for a tile without any hits.
            with self.path.open("ab" if self.started else "xb") as f:
                f.write(gzip.compress(self.pending, compresslevel=3, mtime=0))
            self.pending.clear()
            self.started = True

    def finish(self, spec, kind):
        self.flush()
        spec[kind] = self.sha.hexdigest()
        spec["rows"][kind] = self.rows


def prepare(folder, specs, pbf, ranges):
    import pyarrow as pa
    import shapely as sh

    from tools.terrain.premises import local

    pa.set_cpu_count(1)
    pa.set_io_thread_count(1)
    windows = {key: sh.box(*spec["bounds"]) for key, spec in specs.items()}
    for kind, source, read in (
        ("osm", pbf, local.records),
        ("overture", ranges, local.outlines),
    ):
        start = time.monotonic()
        clips = {key: Clip(folder / f"{key}-{kind}.jsonl.gz") for key in windows}
        print(f"{kind}  {len(clips)} windows", flush=True)
        read(windows, source, clips)
        for key, clip in clips.items():
            clip.finish(specs[key], kind)
        count = sum(c.rows for c in clips.values())
        size = sum(c.path.stat().st_size for c in clips.values())
        print(
            f"{kind}  {count} rows  {size} bytes  {time.monotonic() - start:.1f}s  peak {peak():.1f} MiB",
            flush=True,
        )


def verify(folder, specs):
    """Check even zero-length clips and trailing members of concatenated gzip."""
    for name, spec in specs.items():
        for kind in KINDS:
            digest = hashlib.sha256()
            count = 0
            with gzip.open(folder / f"{name}-{kind}.jsonl.gz", "rb") as f:
                while block := f.read(256 * 1024):
                    digest.update(block)
                    count += block.count(b"\n")
            if count != spec["rows"][kind] or digest.hexdigest() != spec[kind]:
                raise ValueError(f"Bad clip {name}-{kind}")
    print(f"Verified {len(specs) * 2} streams  peak {peak():.1f} MiB", flush=True)


def run(density, pbf, ranges, folder):
    if folder.exists() and any(folder.iterdir()):
        raise ValueError("Output directory is not empty")
    if not (pbf.is_file() and ranges.is_dir()):
        raise ValueError("Missing local source")
    specs = selection(json.loads(density.read_text()))
    headroom(folder if folder.exists() else folder.parent)
    folder.mkdir(mode=0o700, exist_ok=True)
    prepare(folder, specs, pbf, ranges)
    verify(folder, specs)
    tmp = folder / "manifest.pending"
    with tmp.open("x") as f:
        json.dump(specs, f, indent=2)
        f.write("\n")
    tmp.rename(folder / "manifest.json")


def main():
    os.umask(0o077)
    args = argparse.ArgumentParser(description=__doc__)
    for item in ("density", "pbf", "ranges", "output"):
        args.add_argument(item, type=Path)
    opt = args.parse_args()
    run(opt.density, opt.pbf, opt.ranges, opt.output)


if __name__ == "__main__":
    main()
