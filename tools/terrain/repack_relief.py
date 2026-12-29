"""Optional Pages-only d3 pass after verifying the d2b1 pair."""

import argparse
from pathlib import Path

import repack_basin as basin
import repack_ridge as ridge
from stage import regular


ARCHIVE = "ridge-d3.bin.gz"
FLAG = 'data-relief="d3b1"'
TOOL = Path(__file__).resolve().with_suffix(".mjs")


def rewrite(doc, old_bytes, new_bytes):
    if doc.count(" " + basin.FLAG) != 1 or doc.count("data-region=") != 1:
        raise ValueError("Need a d2b1 regional release")
    # Apply the same rounded-up size delta used in the two preceding passes.
    page = ridge.rewrite(doc.replace(" " + basin.FLAG, ""), old_bytes, new_bytes)
    return page.replace(ridge.FLAG, FLAG)


def repack(folder):
    regular(folder / basin.ARCHIVE)
    basin.publish_verified(folder, source=ridge.ARCHIVE, archive=ARCHIVE, tool=TOOL,
                           size=ridge.SIZE, digest=ridge.DIGEST, update=rewrite, label="Relief",
                           node_flags=("--max-old-space-size=32", "--max-semi-space-size=2"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    repack(parser.parse_args().site)
