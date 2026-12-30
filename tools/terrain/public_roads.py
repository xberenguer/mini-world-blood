"""Install or check the optional public OPP2 and VUC1 road pair on macOS/Linux."""
import argparse
from contextlib import contextmanager
import hashlib
import http.client
import os
from pathlib import Path
import secrets
import stat
import sys
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request


TAG = "vegas-public-roads-20261230"
BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/" + TAG
FILES = {
    "opposite.bin": (98712, "51816881557f0e04d6271df279627398b8ee37e7cd1438959a87ff83e12472d9"),
    "city-traffic.bin": (395348, "ef65531bd7ab5f3e82076a0c96ebc55434e39dc20eafebf6581b79c519eef6af"),
}


class ReleaseRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        url = urlsplit(newurl)
        if url.scheme != "https" or url.netloc not in {
                "github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com"}:
            raise ValueError("Unexpected release redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def checked(name, data):
    size, digest = FILES[name]
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected size or SHA-256 for {name}")
    return data


def download(name):
    size = FILES[name][0]
    request = Request(f"{BASE}/{name}", headers={"User-Agent": "mini-world-public-roads/1"})
    opener = build_opener(ReleaseRedirect())
    for attempt in range(3):
        try:
            with opener.open(request, timeout=30) as response:
                if response.status != 200:
                    raise ValueError(f"Unexpected HTTP status for {name}")
                return checked(name, response.read(size+1))
        except HTTPError as exc:
            if exc.fp is not None:
                exc.close()
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise ValueError(f"Download of {name} failed (HTTP {exc.code})") from None
        except (OSError, http.client.HTTPException):
            if attempt == 2:
                raise ValueError(f"Could not download {name} after three attempts") from None
        time.sleep(1 << attempt)


@contextmanager
def directory(path):
    # Pin each component and use dir_fd for all subsequent work. macOS
    # spells its temporary roots /var and /tmp as aliases of /private/*.
    path = Path(path)
    parts = path.parts
    if sys.platform == "darwin" and len(parts) > 2 and parts[:2] in (("/", "var"), ("/", "tmp")):
        path = Path("/private", *parts[1:])
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    folder = os.open(path.anchor or ".", flags)
    try:
        for part in path.parts[1 if path.anchor else 0:]:
            sub = os.open(part, flags, dir_fd=folder)
            os.close(folder)
            folder = sub
        yield folder
    finally:
        os.close(folder)


def inspect(folder, name):
    try:
        return os.stat(name, dir_fd=folder, follow_symlinks=False)
    except FileNotFoundError:
        return None


def read_pair(folder):
    records = {name: inspect(folder, name) for name in FILES}
    if all(entry is None for entry in records.values()):
        return {}
    if any(entry is None for entry in records.values()):
        raise ValueError("Partial road pair. Use a separate prepared directory.")
    data = {}
    for name, record in records.items():
        if not stat.S_ISREG(record.st_mode):
            raise ValueError(f"Expected a regular file for {name}")
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
        with os.fdopen(fd, "rb") as stream:
            if not os.path.samestat(record, os.fstat(fd)):
                raise ValueError(f"{name} changed during inspection")
            data[name] = checked(name, stream.read(FILES[name][0]+1))
    return data


def publish(folder, data):
    # Both downloads have already passed the pins. Flush both new files
    # before exposing either name. Hard links fail if another writer won.
    staged = {}
    linked = {}
    done = False
    try:
        for name in FILES:
            temp = ".public-roads-" + secrets.token_hex(12)
            fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=folder)
            with os.fdopen(fd, "wb") as out:
                staged[name] = (temp, os.fstat(fd))
                out.write(data[name])
                out.flush()
                os.fsync(fd)
        for name, (temp, record) in staged.items():
            os.link(temp, name, src_dir_fd=folder, dst_dir_fd=folder, follow_symlinks=False)
            linked[name] = record
        if read_pair(folder) != data:
            raise ValueError("Target changed during installation")
        done = True
    finally:
        cleanup = {} if done else linked
        cleanup.update(staged.values())
        for name, record in cleanup.items():
            current = inspect(folder, name)
            if current is not None and os.path.samestat(record, current):
                os.unlink(name, dir_fd=folder)


def install(target, source=None, verify=False):
    with directory(target) as folder:
        if read_pair(folder):
            return "Verified existing OPP2 and VUC1. No changes."
        if verify:
            raise ValueError("Missing both public road files")
        if source is None:
            data = {name: download(name) for name in FILES}
        else:
            with directory(source) as origin:
                data = read_pair(origin)
            if not data:
                raise ValueError("Source directory has no public road files")
        publish(folder, data)
        return "Installed and verified OPP2 and VUC1."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opts = parser.add_mutually_exclusive_group()
    opts.add_argument("--verify", action="store_true", help="check both files offline without writing")
    opts.add_argument("--source", type=Path, help="copy both files from this local directory offline")
    parser.add_argument("target", type=Path, help="existing data directory outside Git")
    args = parser.parse_args()
    try:
        print(install(args.target, args.source, args.verify))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Public roads: {exc}\n")


if __name__ == "__main__":
    main()
