"""Generate or compare the ordinary-week Vegas VLF1 residual by lane."""

import argparse
import gc
import os
from hashlib import sha256
from io import BytesIO
from pathlib import Path

if __name__ == "__main__":
    for name in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "BLIS_NUM_THREADS",
    ):
        os.environ[name] = "1"

import numpy as np

from ...valley_roads import crc32c
from .inputs import ROOT, SOURCES, inputs
from .lanes import FlowDay, first_class
from .model import apply_sunset, model, sunset_profiles
from .residential import compare
from .stations import city, home_proxy, survey, vfc, vfo

RAW_BYTES = 684380
RAW_CRC = 0x3FF7E114
RAW_SHA = "7dd44e061c01cdb8e33280f5598ecb6008b831c8586c08dd125b628e6a5b43db"
PENDING = (150575, 150576, 165359, 165360, 165361, 165362)


def raw_payload(columns):
    """Internal arrays begin at lane one. Never export the NPZ sentinel."""
    rates = columns["keep_ppm"]
    if (
        rates.shape != (171095,)
        or rates.dtype.kind not in "ui"
        or rates.min() < 0
        or rates.max() > 1_000_000
    ):
        raise ValueError("Expected 171095 integer rates in parts per million")
    held = np.flatnonzero(columns["zero_reason"] == "pending_access") + 1
    if tuple(held) != PENDING or np.any(rates[held - 1]):
        raise ValueError("Unexpected pending access IDs")
    payload = rates.astype("<u4", copy=False).tobytes()
    if (
        len(payload) != RAW_BYTES
        or crc32c(payload) != RAW_CRC
        or sha256(payload).hexdigest() != RAW_SHA
    ):
        raise ValueError("Residual calculation differs from the reviewed Blood edition")
    return payload


def generate(args):
    """Use zero-based internal arrays. Reserve entry 0 only at export."""
    files = inputs(args)
    stock = home_proxy(files)
    lanes = FlowDay(args.packets)
    first_class(lanes, files)
    regional = vfo(files)
    urban = city(files)
    plans = sunset_profiles(files)
    apply_sunset(urban, plans)
    fleets = [regional, urban, city(files, True), vfc(regional, files)]
    sites = survey(lanes, files, fleets[:3])
    if len(sites) != 828 or sum(s.complete for s in sites) != 720:
        raise ValueError("Recheck oriented cross-sections for this edition")
    local = compare(lanes, files, regional)
    result = model(lanes, sites, fleets, stock, local, plans)
    rates = result["keep_ppm"]
    print("rank,paths,zero,protected,expected_starts,expected_miles,mean_active")
    for rank in range(1, 8):
        mask = lanes.rank == rank
        values = [
            round(v[mask] @ rates[mask] / 1e6)
            for v in (lanes.lane_load, lanes.expected_miles, lanes.v6_active)
        ]
        print(
            rank,
            mask.sum(),
            (rates[mask] == 0).sum(),
            result["protected"][mask].sum(),
            *values,
            sep=",",
        )
    return result


def verify(source, columns):
    with np.load(source, allow_pickle=False) as received:
        if sorted(received.files) != sorted(columns):
            raise ValueError("Unexpected archive columns")
        for key, expected in columns.items():
            actual = received[key]
            if (
                actual.shape != (len(expected) + 1,)
                or actual.dtype != expected.dtype
                or actual[0]
                or not np.array_equal(actual[1:], expected)
            ):
                raise ValueError("Mismatch in " + key)
            del actual


def write(path, columns):
    # Materialize one typed column at a time. Publish only a complete
    # compressed archive whose contents compare with the calculation.
    from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for key, value in columns.items():
            info = ZipInfo(key + ".npy")
            info.compress_type = ZIP_DEFLATED
            with archive.open(info, "w") as stream:
                np.save(
                    stream,
                    np.concatenate((np.zeros(1, value.dtype), value)),
                    allow_pickle=False,
                )
    buffer.seek(0)
    verify(buffer, columns)
    with path.open("xb") as stream:
        stream.write(buffer.getbuffer())


def main():
    if not __debug__:
        raise RuntimeError("Run the generator with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packets", type=Path, required=True)
    for name in SOURCES:
        parser.add_argument("--" + name, type=Path, required=True)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--output", type=Path, help="new NPZ path outside the checkout")
    action.add_argument(
        "--verify", type=Path, help="verify an existing NPZ, including reasons"
    )
    parser.add_argument(
        "--raw-output",
        type=Path,
        help="new headerless little-endian uint32 ppm file without NPZ index zero",
    )
    args = parser.parse_args()
    destinations = [p for p in (args.output, args.raw_output) if p]
    if len({p.resolve() for p in destinations}) != len(destinations):
        parser.error("Choose distinct paths for the archive and runtime output")
    for path in destinations:
        if path.resolve().is_relative_to(ROOT):
            parser.error("Keep numerical output outside the checkout")
        if path.exists() or path.is_symlink() or not path.parent.is_dir():
            parser.error(f"Choose a new output path in an existing directory: {path}")
    columns = generate(args)
    gc.collect()
    payload = raw_payload(columns)
    print(f"Raw bytes {len(payload)} CRC32C {RAW_CRC:#010x} SHA-256 {RAW_SHA}")
    print("Pending access lane IDs", *PENDING)
    if args.verify:
        verify(args.verify, columns)
        print("All lane arrays match")
    if args.output:
        write(args.output, columns)
    if args.raw_output:
        with args.raw_output.open("xb") as stream:
            stream.write(payload)


if __name__ == "__main__":
    main()
