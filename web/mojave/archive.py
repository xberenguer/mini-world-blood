"""Package the optional MJM1 or MJL1 release with its notices. Never publish or fetch."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
COVER_SIZE = 98_304_080
COVER_DIGEST = "94ef34b94bcae3c81578042150a353f9f01a57cbd8d8cec25e4955167f8bac8a"
SIZE = 98_304_064
DIGEST = "6d24a27e6290408c2f397837aea1c060271733c2e08d050962108759488702f9"


def entry(name):
    # No local filenames, machine timestamps, user IDs or platform metadata.
    info = ZipInfo(name, (2026, 12, 30, 0, 0, 0))
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    info.compress_type = ZIP_DEFLATED
    return info


def archive(material, output, cover=False):
    size, expected = (COVER_SIZE, COVER_DIGEST) if cover else (SIZE, DIGEST)
    kind = "MJL1" if cover else "MJM1"
    filename = "mojave-cover.bin" if cover else "mojave-material.bin"
    guide_name = "MOJAVECOVER.md" if cover else "MOJAVEMATERIAL.md"
    if output.exists() or output.is_symlink():
        raise FileExistsError("Choose a new archive name")
    if output.resolve().is_relative_to(ROOT):
        raise ValueError("Choose a directory outside the source checkout")
    if material.is_symlink() or not material.is_file() or material.stat().st_size != size:
        raise ValueError(f"Expected the regular {size:,}-byte {kind} file")
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        result = Path(temp) / "bundle.zip"
        with ZipFile(result, "x") as bundle:
            digest = sha256()
            with material.open("rb") as source, bundle.open(entry(filename), "w") as dest:
                for block in iter(lambda: source.read(1 << 20), b""):
                    digest.update(block)
                    dest.write(block)
            if digest.hexdigest() != expected:
                raise ValueError(f"{kind} does not match the verified release")
            docs = ROOT / "docs" / "world"
            bundle.writestr(entry("MOJAVE-NOTICE.md"), (docs / "MOJAVE-NOTICE.md").read_bytes())
            if cover:
                notice = "MOJAVECOVER-NOTICE.md"
                bundle.writestr(entry(notice), (docs / notice).read_bytes())
            guide = (docs / guide_name).read_text(encoding="utf-8")
            # Keep the notice local. Other files remain in the source tree.
            base = "https://github.com/xberenguer/mini-world-blood/blob/main/"
            guide = guide.replace("](../../", "](" + base)
            for name in ("MOJAVEPACK.md", "MOJAVERELIEF.md", "MOJAVEWEATHER.md"):
                guide = guide.replace("](" + name, "](" + base + "docs/world/" + name)
            if cover:
                guide = guide.replace("](MOJAVEMATERIAL.md", "](" + base + "docs/world/MOJAVEMATERIAL.md")
            bundle.writestr(entry(guide_name), guide.encode("utf-8"))
        os.link(result, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("material", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cover", action="store_true", help="Package the optional MJL1 index")
    args = parser.parse_args()
    archive(args.material, args.output, args.cover)
