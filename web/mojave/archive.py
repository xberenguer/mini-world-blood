"""Package the optional MJM1 release with its notices. Never publish or fetch."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
SIZE = 98_304_064
DIGEST = "6d24a27e6290408c2f397837aea1c060271733c2e08d050962108759488702f9"


def entry(name):
    # No local filenames, machine timestamps, user IDs or platform metadata.
    info = ZipInfo(name, (2026, 12, 30, 0, 0, 0))
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    info.compress_type = ZIP_DEFLATED
    return info


def archive(material, output):
    if output.exists() or output.is_symlink():
        raise FileExistsError("Choose a new archive name")
    if output.resolve().is_relative_to(ROOT):
        raise ValueError("Choose a directory outside the source checkout")
    if material.is_symlink() or not material.is_file() or material.stat().st_size != SIZE:
        raise ValueError("Expected the regular 98,304,064-byte MJM1 file")
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        result = Path(temp) / "bundle.zip"
        with ZipFile(result, "x") as bundle:
            digest = sha256()
            with material.open("rb") as source, bundle.open(entry("mojave-material.bin"), "w") as dest:
                for block in iter(lambda: source.read(1 << 20), b""):
                    digest.update(block)
                    dest.write(block)
            if digest.hexdigest() != DIGEST:
                raise ValueError("MJM1 does not match the verified release")
            docs = ROOT / "docs" / "world"
            bundle.writestr(entry("MOJAVE-NOTICE.md"), (docs / "MOJAVE-NOTICE.md").read_bytes())
            guide = (docs / "MOJAVEMATERIAL.md").read_text(encoding="utf-8")
            # Keep the notice local. Other files remain in the source tree.
            base = "https://github.com/xberenguer/mini-world-blood/blob/main/"
            guide = guide.replace("](../../", "](" + base)
            for name in ("MOJAVEPACK.md", "MOJAVERELIEF.md", "MOJAVEWEATHER.md"):
                guide = guide.replace("](" + name, "](" + base + "docs/world/" + name)
            bundle.writestr(entry("MOJAVEMATERIAL.md"), guide.encode("utf-8"))
        os.link(result, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("material", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    archive(args.material, args.output)
