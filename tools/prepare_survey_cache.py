"""Build disposable Linux caches from a prepared, inactive map directory."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RIDGE = "ridge-mead-v1.bin"
EARTH = "earth-joined-v1.bin"
# Only publish the exact two editions supported by survey.blood.
EXPECTED = {
    RIDGE: "03b046532ef5bae62bd8f918aafd2a530f7e5d6d20b81e4becd418714c4ca34c",
    EARTH: "3f8aa77f1bc705f04e5427fbe2ab43231ca1e4c93a2dac04a0b7cda38d1db0c9",
}
SIZES = {"mead.bin": 461204, "ridge.bin": 8195*10755*4,
         "earth.bin": 58321092, "earth-relief.bin": 58320068}

# Compile against the renderer's own validation and shoreline implementation.
MAIN = """pub fn main() needs {std.sys.Stdio,std.sys.Fs} fails {std.sys.IoError} {
    let bytes=std.sys.Fs.read_regular_bounded_nofollow("ridge.bin",RIDGE_GRID)?
    if bytes.view_of().len()!=RIDGE_GRID || std.hash.crc32c(bytes.view_of())!=RIDGE_GRID_CRC {return}
    let data=std.bytes.Bytes.into_vec(move bytes)
    if !mead_load(mut data) || std.hash.crc32c(data)!=0x0c4658d5 {return}
    std.sys.Stdio.write_out(data)?
}"""


def build(tmp):
    shutil.copyfile(ROOT / "package.blood", tmp / "package.blood")
    shutil.copytree(ROOT / "src", tmp / "src")
    main = tmp / "src/main.blood"
    text, n = re.subn(r"^pub fn main\(\).*?^\}", MAIN, main.read_text(),
                      flags=re.MULTILINE | re.DOTALL)
    if n != 1:
        raise ValueError("Cannot locate the renderer entry point")
    main.write_text(text)
    exe = tmp / "shore"
    subprocess.run(["blood", "build", "--release", "-o", str(exe)], cwd=tmp, check=True)
    return exe


def clone(source, target):
    subprocess.run(["cp", "--reflink=auto", "--", source, target], check=True)
    target.chmod(0o600)


def prepare(root, tmp):
    exe = build(tmp)
    clone(root / "ridge.bin", tmp / RIDGE)
    # Keep unchanged extents shared on filesystems supporting reflinks.
    with (tmp / RIDGE).open("r+b", buffering=0) as out, subprocess.Popen(
            [exe], cwd=root, stdout=subprocess.PIPE) as proc:
        size = SIZES["ridge.bin"]
        for offset in range(0, size, 16384):
            length = min(16384, size - offset)
            block = proc.stdout.read(length)
            if len(block) != length:
                raise ValueError("Incomplete or incompatible shoreline")
            if block != out.read(length):
                out.seek(offset)
                if out.write(block) != length:
                    raise OSError("Incomplete cache write")
        if proc.stdout.read(1) or proc.wait() != 0:
            raise ValueError("Invalid shoreline output")
        os.fsync(out.fileno())
    clone(root / "earth.bin", tmp / EARTH)
    with (tmp / EARTH).open("ab") as out, (root / "earth-relief.bin").open("rb") as relief:
        shutil.copyfileobj(relief, out, 1048576)
        out.flush()
        os.fsync(out.fileno())
    for name, expected in EXPECTED.items():
        with (tmp / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Unsupported input edition for {name}")
    for name in EXPECTED:
        os.link(tmp / name, root / name)  # Never overwrite an existing cache.
        print(name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staging_dir", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    root = args.staging_dir.resolve(strict=True)
    if args.staging_dir.is_symlink() or root == (root.parent.parent / "Current").resolve():
        parser.error("Use a separate inactive staging directory")
    for name, size in SIZES.items():
        path = root / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
            parser.error(f"Missing or incompatible input {name}")
    for name in EXPECTED:
        if os.path.lexists(root / name):
            parser.error(f"Output already exists {name}")
    with tempfile.TemporaryDirectory(dir=root, prefix=".prepare-survey-") as directory:
        prepare(root, Path(directory))


if __name__ == "__main__":
    main()
