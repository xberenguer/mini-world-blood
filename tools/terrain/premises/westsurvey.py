r"""Reproduce the 20 registered west Las Vegas panels outside the checkout.

This command verifies all 80 existing files offline without writes.

    python -m tools.terrain.premises.westsurvey /private/west

To fill gaps, supply the pinned local Nevada OSM extract and Overture
building ranges (December 2026). Only --fetch permits missing USDA PNG requests.

    python -m tools.terrain.premises.westsurvey /private/west --fetch \
        --nevada /private/nevada-latest.osm.pbf --ranges /private/surface/ranges

Omit both archive options if the per-panel vector clips already exist.
Only rebuilding missing clips requires PyArrow and the local archive readers.
No automatic vector downloads or replacement of existing files. RGB and
NIR pins cover the exact PNG bytes. Vector pins cover uncompressed JSONL
so a different gzip timestamp or compression level is harmless.
"""

import argparse
import gzip
import hashlib
import json
import os
import re
import shutil
import tempfile
import zlib
from contextlib import ExitStack
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

from PIL import Image

from ..south_district import sources
from . import westblocks

MODES = {"rgb": "RGB", "nir": "L"}
PNG_LIMIT = 36 << 20
VECTOR_LIMIT = 8 << 20
VECTOR_MARGIN = 70
# EPSG:32611 rectangles checked against the May 16, 2024 NAIP footprints.
# Sort panel names only. The source IDs and names must stay in descending
# order of intersection area, including the four-way joins.
REGISTRATION = "23dde08c11682729f080c2f850834d45ceb38f192eeb14043d5d0d9e50c1307d"


def panels():
    # sheets() checks origin, size, metre spacing and unique UTM ownership.
    specs, owners = westblocks.sheets()
    if owners != {(i, j) for i in range(-3, 2) for j in range(-2, 2)}:
        raise ValueError("Incomplete west survey grid")
    plan = []
    for name, spec in sorted(specs.items()):
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", name):
            raise ValueError("Invalid panel name")
        plan.append([name, spec["ij"], spec["region"], list(spec["sources"].items())])
        for kind in (*MODES, "osm", "overture"):
            digest = spec.get(kind)
            if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
                raise ValueError(f"Invalid {kind} pin for {name}")
    encoded = json.dumps(plan, separators=(",", ":")).encode()
    if hashlib.sha256(encoded).hexdigest() != REGISTRATION:
        raise ValueError("West panel bounds or NAIP mosaic order changed")
    return specs


def raster_url(spec, band):
    x, y, width, height, step = spec["region"]
    ids = list(map(int, spec["sources"]))
    base = sources.naip_url(
        (ids[0], x, y, width, height), MODES[band] == "RGB", step=step
    )
    parts = urlsplit(base)
    query = dict(parse_qsl(parts.query, strict_parsing=True))
    rule = {"mosaicMethod": "esriMosaicLockRaster", "lockRasterIds": ids}
    query["mosaicRule"] = json.dumps(rule, separators=(",", ":"))
    return parts._replace(query=urlencode(query)).geturl()


def vector_window(spec):
    import shapely as sh

    x, y, width, height, step = spec["region"]
    pad = VECTOR_MARGIN
    return sh.box(x - pad, y - pad, x + width * step + pad, y + height * step + pad)


def check(path, kind, spec):
    limit = PNG_LIMIT if kind in MODES else VECTOR_LIMIT
    if path.is_symlink() or not path.is_file() or not 0 < path.stat().st_size <= limit:
        raise ValueError(f"Missing or invalid survey file {path.name}")
    if kind in MODES:
        sources.verified(path, pins={path.name: spec[kind]})
        with Image.open(path) as image:
            if (
                image.format != "PNG"
                or image.size != tuple(spec["region"][2:4])
                or image.mode != MODES[kind]
            ):
                raise ValueError(f"Incorrect raster registration for {path.name}")
            image.verify()
    else:
        try:
            with gzip.open(path, "rb") as stream:
                data = stream.read(VECTOR_LIMIT + 1)
        except (gzip.BadGzipFile, EOFError, zlib.error) as error:
            raise ValueError(f"Damaged vector clip {path.name}") from error
        if (
            not 0 < len(data) <= VECTOR_LIMIT
            or hashlib.sha256(data).hexdigest() != spec[kind]
        ):
            raise ValueError(f"Vector edition mismatch for {path.name}")


def reserve(root):
    if shutil.disk_usage(root).free < (8 << 30) + (100 << 20):
        raise OSError("Insufficient free space for another survey window")


def clip(root, kind, missing, archive):
    # Keep PyArrow and the large local readers out of normal verification.
    import pyarrow as pa

    from . import local

    pa.set_cpu_count(1)
    pa.set_io_thread_count(1)
    extract = local.records if kind == "osm" else local.outlines
    windows = {name: vector_window(spec) for name, (spec, _) in missing.items()}
    reserve(root)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        with ExitStack() as stack:
            handles = {
                name: stack.enter_context(
                    gzip.open(
                        Path(tmp) / path.name, "wt", encoding="utf-8", compresslevel=3
                    )
                )
                for name, (_, path) in missing.items()
            }
            extract(windows, archive, handles)
        for spec, path in missing.values():
            check(Path(tmp) / path.name, kind, spec)
        for _, path in missing.values():
            os.link(Path(tmp) / path.name, path)


def prepare(root, *, fetch=False, nevada=None, ranges=None):
    if root.is_symlink() or root.resolve().is_relative_to(sources.ROOT):
        raise ValueError("Keep the west survey outside the checkout")
    specs = panels()
    archives = {"overture": ranges, "osm": nevada}
    missing = {kind: {} for kind in (*archives, *MODES)}
    # Check the whole existing set before allowing any new acquisition.
    for kind, gaps in missing.items():
        suffix = "png" if kind in MODES else "jsonl.gz"
        for name, spec in specs.items():
            path = root / f"{name}-{kind}.{suffix}"
            if path.is_symlink() or path.exists():
                check(path, kind, spec)
            else:
                gaps[name] = spec, path
        allowed = fetch if kind in MODES else archives[kind] is not None
        if gaps and not allowed:
            raise ValueError(
                f"Missing {len(gaps)} {kind} inputs starting at {next(iter(gaps))}"
            )
    if any(missing.values()):
        root.mkdir(parents=True, exist_ok=True)
    for kind, archive in archives.items():
        if missing[kind]:
            clip(root, kind, missing[kind], archive)
    for band in MODES:
        for spec, path in missing[band].values():
            reserve(root)
            sources.obtain(
                path,
                raster_url(spec, band),
                fetch,
                PNG_LIMIT,
                pins={path.name: spec[band]},
            )
            check(path, band, spec)
    return len(specs)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("directory", type=Path)
    parser.add_argument("--nevada", type=Path, help="Existing Nevada OSM PBF")
    parser.add_argument("--ranges", type=Path, help="Existing Overture building ranges")
    parser.add_argument(
        "--fetch", action="store_true", help="Fetch missing NAIP rasters only"
    )
    args = parser.parse_args()
    n = prepare(
        args.directory, fetch=args.fetch, nevada=args.nevada, ranges=args.ranges
    )
    print(f"Verified {n} west panels, {2 * n} NAIP rasters and {2 * n} vector clips")


if __name__ == "__main__":
    main()
