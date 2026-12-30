"""Build a seekable, deterministic ZIP of approved LA material classifications.

The browser reads individual stored entries directly from the selected File.
Native users can extract this same ZIP into their prepared survey directory.
"""

import argparse
from hashlib import sha256
import os
from pathlib import Path
import tempfile
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from la_detail import SIZE as DETAIL, reviewed
from pack_la_grain import SIZE as MATERIAL, DIGEST as FINE

ROOT = Path(__file__).resolve().parents[1]
NAME = "la-material.bin"


def records():
    locks = reviewed()
    if len(locks) != 149:
        raise ValueError("Incomplete 2 m edition")
    yield NAME, MATERIAL, FINE
    for index in sorted(locks):
        yield f"la-detail-{index}.bin", DETAIL, locks[index][1]


def archive(source, dest):
    if (source.resolve().is_relative_to(ROOT) or dest.resolve().is_relative_to(ROOT)
            or source.is_symlink() or not source.is_dir() or dest.is_symlink() or dest.exists()):
        raise ValueError("Choose an external source and a new archive outside Git")
    with tempfile.TemporaryDirectory(dir=dest.parent) as work:
        temp = Path(work) / "materials.zip"
        with ZipFile(temp, "x", compression=ZIP_STORED, allowZip64=False) as z:
            for name, length, digest in records():
                p = source / name
                if p.is_symlink() or not p.is_file() or p.stat().st_size != length:
                    raise ValueError(f"Missing or invalid {name}")
                raw = p.read_bytes()
                if len(raw) != length or sha256(raw).hexdigest() != digest:
                    raise ValueError(f"Unexpected edition of {name}")
                info = ZipInfo(name, (2026, 12, 30, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                z.writestr(info, raw)
                del raw
        check(temp)
        os.link(temp, dest)


def check(source):
    offset = 0
    pins = list(records())
    with ZipFile(source) as z:
        if z.namelist() != [name for name, _, _ in pins] or z.comment:
            raise ValueError("Unexpected terrain index")
        for name, length, digest in pins:
            item = z.getinfo(name)
            if (item.header_offset != offset or item.extra or item.flag_bits or
                    item.compress_type != ZIP_STORED or item.compress_size != length or
                    item.file_size != length or sha256(z.read(item)).hexdigest() != digest):
                raise ValueError(f"Incorrect terrain entry {name}")
            offset += 30 + len(name) + length
    if source.stat().st_size != offset + 22 + sum(46+len(k) for k, _, _ in pins):
        raise ValueError("Wrong archive size")
    digest = sha256()
    with source.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("--output", type=Path, help="If omitted verify an existing archive")
    args = cli.parse_args()
    if args.output is not None:
        archive(args.source, args.output)
    else:
        print(check(args.source))
