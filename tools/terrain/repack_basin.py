"""Publish the b1 browser transport only after the d2 relief and gallery checks."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile

from export import SURVEY
import repack_ridge as ridge
from stage import regular, site_revision

NAME, SIZE, DIGEST = next(item for item in SURVEY if item[0] == "basin.bin")
ARCHIVE = "basin-b1.bin.gz"
FLAG = 'data-relief="d2b1"'
TOOL = Path(__file__).resolve().with_suffix(".mjs")
WEB = TOOL.parents[2] / "web"


def rewrite(doc, old_bytes, new_bytes):
    if doc.count(" " + ridge.FLAG) != 1 or doc.count("data-region=") != 1:
        raise ValueError("Need a d2 regional release")
    # Reuse d2's strict consent label check and conservative MB rounding.
    page = ridge.rewrite(doc.replace(" " + ridge.FLAG, ""), old_bytes, new_bytes)
    return page.replace(ridge.FLAG, FLAG)


def publish_verified(folder, *, source, archive, tool, size, digest, update, label, node_flags=()):
    """Only install a worker-verified replacement in its matching site."""
    old = regular(folder / source)
    new = folder / archive
    if new.exists() or new.is_symlink():
        raise FileExistsError(new)
    index = regular(folder / "index.html")
    doc = index.read_text()
    revision = site_revision(folder)
    if (doc.count(f'data-build="{revision}"') != 1 or
            doc.count(f'&amp;build={revision}"') != 1 or
            any(regular(folder / file).read_bytes() != regular(WEB / file).read_bytes()
                for file in ("worker.js", "view.js"))):
        raise ValueError("Rebuild the matching worker and viewer before packing")
    with tempfile.TemporaryDirectory(dir=folder) as root:
        data = Path(root) / "encoded.gz"
        cmd = ["node", *node_flags, tool, old, data, str(size), digest]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode:
            raise ValueError(f"{label} packing failed\n" + result.stderr)
        a, b = old.stat().st_size, data.stat().st_size
        page = Path(root) / "page"
        page.write_text(update(doc, a, b))
        os.link(data, new)
        try:
            os.replace(page, index)
        except OSError:
            new.unlink()
            raise
        old.unlink()
        print(f"Verified {size:,} decoded bytes. Saved {a - b:,} bytes on the wire.")


def repack(folder):
    publish_verified(folder, source=NAME + ".gz", archive=ARCHIVE, tool=TOOL,
                     size=SIZE, digest=DIGEST, update=rewrite, label="Basin")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    repack(parser.parse_args().site)
