"""Losslessly compact large Pages stills after the ASCII gallery check."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


# Finer search helps large, detailed city crops. The night frames and
# small animations rarely benefit. Never transcode an animation here.
MINIMUM = 1_600_000


def frame(file, ffmpeg):
    # Keep the dimensions with the samples. PAM includes all four channels.
    raw = subprocess.run([ffmpeg, "-nostdin", "-loglevel", "error", "-xerror",
                          "-i", str(file), "-frames:v", "2", "-pix_fmt", "rgba",
                          "-c:v", "pam", "-f", "image2pipe", "-"],
                         stdout=subprocess.PIPE, check=True).stdout
    match = re.match(rb"P7\nWIDTH (\d+)\nHEIGHT (\d+)\nDEPTH 4\nMAXVAL 255\n"
                     rb"TUPLTYPE RGB_ALPHA\nENDHDR\n", raw)
    if not match:
        raise ValueError(f"Unreadable frame {file.name}")
    width, height = map(int, match.groups())
    if not (0 < width <= 2560 and 0 < height <= 1664 and
            width % 5 == height % 7 == 0 and
            len(raw) == match.end() + width * height * 4):
        raise ValueError(f"Expected one full-cell poster in {file.name}")
    return hashlib.sha256(raw).digest()


def compact(file, ffmpeg):
    if file.is_symlink() or not file.is_file():
        raise ValueError(f"Expected a regular file at {file.name}")
    size = file.stat().st_size
    if size < MINIMUM:
        return 0
    with TemporaryDirectory(dir=file.parent) as work:
        candidate = Path(work) / "poster.webp"
        subprocess.run([ffmpeg, "-nostdin", "-loglevel", "error", "-xerror",
                        "-i", str(file), "-frames:v", "1", "-c:v", "libwebp",
                        "-lossless", "1", "-quality", "100", "-compression_level", "6",
                        "-pix_fmt", "bgra", str(candidate)], check=True)
        saved = size - candidate.stat().st_size
        if saved <= 0:
            return 0
        if frame(file, ffmpeg) != frame(candidate, ffmpeg):
            raise ValueError(f"Changed gallery pixels at {file.name}")
        candidate.replace(file)
        print(f"{file.name} saved {saved:,} bytes", flush=True)
        return saved


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("gallery", type=Path)
    args.add_argument("--jobs", type=int, default=2, choices=range(1, 5))
    options = args.parse_args()
    folder = options.gallery
    if folder.is_symlink() or not folder.is_dir():
        args.error("Expected the freshly verified Pages gallery")
    ffmpeg = os.environ.get("FFMPEG", "ffmpeg")
    files = sorted(folder.glob("*.webp"))
    if not files:
        args.error("Missing Pages stills")
    with ThreadPoolExecutor(max_workers=options.jobs) as pool:
        changes = list(pool.map(lambda path: compact(path, ffmpeg), files))
    print(f"Verified {sum(n > 0 for n in changes)} smaller lossless posters, "
          f"saved {sum(changes):,} bytes. GIFs untouched.")


if __name__ == "__main__":
    main()
