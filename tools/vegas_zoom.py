"""One Linux zoom tap. Shared by Vegas Places and the keyboard helper."""
import fcntl
import os
import stat
import struct
import sys
import time

NAME = "vegas-ascii.zoom"
MAX_BYTES = 4 + 4096 * 8
ACTIONS = {"0": 0, "+": 1, "-": 2}


def packet(raw, key, now):
    """Retain the complete three-second history for the reader in zoomkeys.blood."""
    if key not in ACTIONS or not 0 < now < (1 << 62):
        raise ValueError("Invalid zoom tap.")
    data = bytearray(b"ZK2\0")
    if raw is not None:
        if not 12 <= len(raw) <= MAX_BYTES or raw[:4] != data or len(raw) % 8 != 4:
            raise ValueError("Unrecognized zoom queue.")
        last = 0
        for (word,) in struct.iter_unpack("<Q", raw[4:]):
            at = word >> 2
            if at <= last or at >= now or word & 3 == 3:
                raise ValueError("Invalid zoom queue.")
            last = at
            if now - at < 3_000_000_000:
                data.extend(struct.pack("<Q", word))
    if len(data) == MAX_BYTES:
        raise OSError("Zoom queue full. Try again in a moment.")
    data.extend(struct.pack("<Q", (now << 2) | ACTIONS[key]))
    return data


def private(fd, directory=False):
    info = os.fstat(fd)
    kind = stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    if not kind or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise OSError("Zoom needs a private desktop session.")


def publish(root, key):
    if not root.startswith("/") or key not in ACTIONS:
        raise ValueError("Open Vegas Places in your desktop session.")
    safe = os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
    directory = os.open(root, os.O_DIRECTORY | safe | os.O_RDONLY)
    try:
        private(directory, True)
        lock = os.open(NAME + ".lock", os.O_RDWR | os.O_CREAT | safe, 0o600, dir_fd=directory)
        try:
            private(lock)
            fcntl.flock(lock, fcntl.LOCK_EX)
            try:
                fd = os.open(NAME, os.O_RDONLY | safe, dir_fd=directory)
            except FileNotFoundError:
                raw = None
            else:
                with os.fdopen(fd, "rb", buffering=0) as source:
                    private(fd)
                    raw = source.read(MAX_BYTES + 1)
            data = packet(raw, key, time.monotonic_ns())
            tmp = "." + NAME + "." + os.urandom(12).hex()
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | safe, 0o600, dir_fd=directory)
            try:
                with os.fdopen(fd, "wb") as out:
                    out.write(data)
                os.replace(tmp, NAME, src_dir_fd=directory, dst_dir_fd=directory)
            except BaseException:
                os.unlink(tmp, dir_fd=directory)
                raise
        finally:
            os.close(lock)
    finally:
        os.close(directory)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ACTIONS:
        raise SystemExit("Usage: vegas_zoom.py +|-|0")
    try:
        publish(os.environ.get("XDG_RUNTIME_DIR", ""), sys.argv[1])
    except (OSError, ValueError) as error:
        sys.exit(str(error))
