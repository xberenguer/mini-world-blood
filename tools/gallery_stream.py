"""Stream FFmpeg's RGBA PAM output to the existing Blood glyph verifier."""
from pathlib import Path
import subprocess
import sys


def verify(stream, gallery, width, height, frames):
    # gallery_verify checks every header and pixel. Keep its 128 MiB limit
    # and the previous batch boundaries, including a short last batch.
    if not (5 <= width <= 2560 and 7 <= height <= 1652 and frames > 0):
        raise ValueError("Invalid gallery dimensions")
    batch = 120 * 1024 * 1024 // (width * height * 4)
    header = (f"P7\nWIDTH {width}\nHEIGHT {height}\nDEPTH 4\nMAXVAL 255\n"
              "TUPLTYPE RGB_ALPHA\nENDHDR\n").encode("ascii")
    size = len(header) + width * height * 4
    path = Path("decoded.pam")
    for first in range(0, frames, batch):
        count = min(batch, frames - first)
        remaining = size * count
        with path.open("xb") as out:
            while remaining:
                data = stream.read(min(remaining, 1024 * 1024))
                if not data:
                    raise ValueError(f"Incomplete gallery batch at frame {first}")
                out.write(data)
                remaining -= len(data)
        subprocess.run([gallery, "--verify", str(width), str(height), str(count)], check=True)
        path.unlink()
    if stream.read(1):
        raise ValueError("Unexpected bytes after final gallery frame")


if __name__ == "__main__":
    verify(sys.stdin.buffer, sys.argv[1], *map(int, sys.argv[2:]))
