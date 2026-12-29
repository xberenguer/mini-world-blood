#!/usr/bin/env python3
"""Assemble the allow-listed numerical observations outside the source tree."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'web'))
from observations import REGIONAL_PINS

NOTICE = ROOT / "docs/world/OBSERVATION-SOURCES.md"


def pack(folder, output):
    if (folder.is_symlink() or not folder.is_dir() or folder.resolve().is_relative_to(ROOT)
            or output.exists() or output.is_symlink() or output.resolve().is_relative_to(ROOT)):
        raise ValueError("Use an external input directory and fresh external destination")
    with tempfile.NamedTemporaryFile(dir=output.parent) as stage:
        with ZipFile(stage, "w") as z:
            def add(name, data):
                item = ZipInfo(name, (2024, 2, 5, 0, 0, 0))
                item.create_system = 3
                item.external_attr = 0o100644 << 16
                z.writestr(item, data, ZIP_DEFLATED, compresslevel=6)

            for name, size, digest in REGIONAL_PINS:
                path = folder / name
                if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
                    raise ValueError(f"Invalid file or length for {name}")
                raw = path.read_bytes()
                if sha256(raw).hexdigest() != digest:
                    raise ValueError(f"Unexpected hash for {name}")
                add(name, raw)
            if NOTICE.is_symlink() or not NOTICE.is_file():
                raise ValueError("Missing release notes")
            add("SOURCES.md", NOTICE.read_bytes())
        stage.flush()
        os.link(stage.name, output)
    data = output.read_bytes()
    print(output.name, len(data), sha256(data).hexdigest())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    pack(args.directory, args.output)
