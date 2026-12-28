"""Prepare the two optional numeric terrain grids in a separate working directory."""
import argparse
import os
from pathlib import Path
from zipfile import BadZipFile

import rasterio as rio
import requests

import climate
import observations
import relief
import sentinel
from pins import OUTPUTS
from registration import folder, verify


def fetch(root, layers):
    with requests.Session() as session, rio.Env(
            GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_TIMEOUT="60",
            GDAL_HTTP_CONNECTTIMEOUT="16", GDAL_HTTP_MAX_RETRY="2", GDAL_HTTP_RETRY_DELAY="2",
            GDAL_HTTP_MULTIRANGE="SERIAL", GDAL_NUM_THREADS="1", GDAL_CACHEMAX=64000000):
        session.trust_env = False
        if "ground" in layers:
            relief.fetch(root, session)
        if "sentinel" in layers:
            sentinel.fetch(root)
        if "night" in layers:
            observations.fetch_night(root, session)
        if "modis" in layers:
            observations.fetch_modis(root, session)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("fetch", "ridge", "season", "verify"):
        cmd = commands.add_parser(name)
        cmd.add_argument("directory", type=Path)
        if name == "fetch":
            cmd.add_argument("--only", choices=("ground", "sentinel", "night", "modis"))
    args = parser.parse_args()
    try:
        root = folder(args.directory, create=args.command == "fetch")
        if args.command == "fetch":
            fetch(root, [args.only] if args.only else ("ground", "sentinel", "night", "modis"))
        elif args.command == "ridge":
            relief.build(root)
        elif args.command == "season":
            climate.build(root)
        else:
            for name in OUTPUTS:
                verify(root / name)
    except (ValueError, OSError, BadZipFile, rio.errors.RasterioError) as exc:
        parser.exit(1, f"Terrain preparation stopped. {exc}\n")


if __name__ == "__main__":
    main()
