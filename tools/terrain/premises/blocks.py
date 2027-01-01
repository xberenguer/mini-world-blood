"""Incremental native Vegas materials. Reuse only a checked pair of VPR1 plates.

The survey inputs and packed plates stay local. Each new region owns its
registered samples only. Traffic, light and water remain separate passes.
"""

import argparse
import importlib
import json
import struct
from pathlib import Path

import google_crc32c
import numpy as np

from .blocksun import Footprints
from .layers import (
    HEIGHT,
    LEFT,
    MAX_PLATE,
    NC,
    RECORD,
    STAMP,
    TOP,
    WIDTH,
    Layer,
    Survey,
    city,
)

SHEETS = ("city", "rim")
SECTIONS = (
    "silverton",
    "freight",
    "centennial",
    "springmountain",
    "districts",
    "valley",
    "tropicanamarket",
    "silvercampus",
    "durangoresort",
    "spanishrange",
    "southwest",
    "jones",
    "linqdeck",
    "losee",
    "centennialshops",
    "plaza",
    "prologis",
    "outershops",
    "southranch",
    "aviation",
    "airporteast",
    "citygaps",
    "airportindustry",
    "construction",
    "stallion",
    "southfront",
    "collegelot",
    "redridge",
    "jamespark",
    "boulderhomes",
    "boulevard",
    "riosteps",
    "steele",
    "winterwood",
    "kelch",
    "club36",
    "monterey",
    "unlvcourts",
    "echo1055",
    "apronstudy",
    "airfront",
    "westparks",
    "ballfields",
    "parkingrows",
    "terminalgates",
    "churchcourts",
    "westhomes",
    "parishlots",
    "spanishhomes",
    "westblocks",
    "backyards",
    "mesapools",
    "poolfill",
    "fieldwork",
    "fieldnotes",
    "solarparks",
    "earl",
    "yardlinks",
    "gridyards",
    "interchanges",
    "homejunction",
    "mojave",
    "mojavecampus",
    "diamondgrass",
)


def unpack(path, sheet):
    """Recover the original Layer records including the additive material bit."""
    start = 32 + (NC + 1) * 4
    if path.stat().st_size > MAX_PLATE:
        raise ValueError("Invalid material plate length")
    buf = path.read_bytes()
    if not start + 4 <= len(buf) <= MAX_PLATE:
        raise ValueError("Invalid material plate length")
    count = struct.unpack_from("<I", buf, 16)[0]
    if (
        struct.unpack_from("<4s7I", buf)
        != (b"VPR1", STAMP, sheet, NC, count, WIDTH, HEIGHT, RECORD.itemsize)
        or len(buf) != start + count * RECORD.itemsize + 4
        or google_crc32c.value(buf[:-4])
        != struct.unpack_from("<I", buf, len(buf) - 4)[0]
    ):
        raise ValueError("Unregistered or damaged material plate")
    edges = np.frombuffer(buf, "<u4", NC + 1, 32)
    spans = np.diff(edges.astype("i8"))
    if edges[0] or edges[-1] != count or np.any((spans < 0) | (spans > 65536)):
        raise ValueError("Inconsistent tile directory")
    table = np.frombuffer(buf, RECORD, count, start).copy()
    del buf, edges
    index = np.repeat(np.arange(NC, dtype="<u4"), spans)
    previous = -1
    for start in range(0, count, 262144):
        part = table[start : start + 262144]
        tiles = index[start : start + 262144]
        coord = part["key"] & 65535
        alpha = (part["key"] >> 16) & 255
        rise = part["key"] >> 24
        x = LEFT + ((tiles % 128) * 256 + coord % 256).astype("i4")
        y = TOP + ((tiles // 128) * 256 + coord // 256).astype("i4")
        part["key"] = (tiles << 16) | coord
        if (
            np.any(part["key"][1:] <= part["key"][:-1])
            or np.any(city(x, y) != (sheet == 0))
            or np.any(alpha == 0)
            or np.any((rise & 127) > 40)
            or np.any((rise >= 128) & (part["night"] != 0))
            or np.any((part["day"] | part["night"]) > 0xFFFFFF)
        ):
            raise ValueError("Invalid address, height or color in material plate")
        part["day"] |= alpha << 24
        part["night"] |= rise << 24
        if int(part["key"][0]) <= previous:
            raise ValueError("Non-increasing material plate addresses")
        previous = int(part["key"][-1])
    return table


def prior(source):
    layer = Layer()
    for i, name in enumerate(SHEETS):
        layer.parts[i].append(unpack(source / ("premises-" + name + ".bin"), i))
    return layer


def bake(source, inputs, output, selected, *, all_gridyards=False):
    if source.resolve() == output.resolve():
        raise ValueError("Build in a separate directory")
    if len(set(selected)) != len(selected) or not set(selected) <= set(SECTIONS):
        raise ValueError("Unknown or duplicate region")
    layer, survey = prior(source), Survey(source)
    result = {}
    relief = Footprints()
    relief.restore(source, survey.sun)
    west = Footprints(west=True)
    west.restore(source, survey.west[0])
    for name in selected:
        layer.relief = (
            relief
            if name
            in {
                "jones",
                "southwest",
                "prologis",
                "southranch",
                "airportindustry",
                "construction",
                "stallion",
                "southfront",
                "boulderhomes",
                "boulevard",
                "steele",
                "riosteps",
                "echo1055",
                "churchcourts",
            }
            else None
        )
        if name == "collegelot":
            layer.relief = west
        if name in ("citygaps", "westhomes"):
            # West-grid schools and SUN1 medical/parking sites choose
            # their caster grid from their geographic location.
            layer.relief = (west, relief)
        before = [len(parts) for parts in layer.parts]
        section = importlib.import_module("." + name, __package__)
        root = inputs / name
        if name == "gridyards" and all_gridyards:
            report = section.add(
                layer, survey, root, names=list(section.eligible(root))
            )
        else:
            report = section.add(layer, survey, root)
        if name == "prologis":
            from .prologis import jewel_clearance

            relief.cleared(jewel_clearance(survey, inputs / name)["sun"])
        if name == "southranch":
            from .southranch import spa_clearance

            relief.cleared(spa_clearance(survey, inputs / name)["sun"])
        bounds = []
        for i, pieces in enumerate(layer.parts):
            new = pieces[before[i] :]
            if not new:
                continue
            keys = np.unique(np.concatenate(new)["key"])
            if len(keys) == 0:
                continue
            x = LEFT + ((keys >> 16) % 128 * 256 + keys % 256).astype("i4")
            y = TOP + ((keys >> 16) // 128 * 256 + (keys >> 8) % 256).astype("i4")
            bounds.append(
                {
                    "sheet": SHEETS[i],
                    "count": len(keys),
                    "previous": int(np.isin(keys, pieces[0]["key"]).sum()),
                    "window": [int(x.min()), int(y.min()), int(x.max()), int(y.max())],
                    "camera": [round(x.mean() * 2 - 1280), round(y.mean() * 2 - 832)],
                }
            )
        result[name] = {"survey": report, "plates": bounds}
    output.mkdir(exist_ok=True, parents=True)
    result["total"] = layer.finish(output)
    if relief.raised or relief.removed or relief.cover:
        result["relief"] = relief.write(survey.sun, output)
    if west.raised or west.cover:
        result["west"] = west.write(survey.west[0], output)
    if "southranch" in selected or (source / "premises-ranch.bin").exists():
        from .southranch import write_ranch

        result["ranch"] = write_ranch(survey, inputs / "southranch", output)
    for i, sheet in enumerate(SHEETS):
        packed = unpack(output / ("premises-" + sheet + ".bin"), i)
        if len(packed) != result["total"][sheet]:
            raise ValueError("Native plate did not round trip")
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("source", "inputs", "output"):
        p.add_argument(arg, type=Path)
    p.add_argument(
        "--all-gridyards",
        action="store_true",
        help="Process every eligible neighborhood panel in the gridyards section",
    )
    p.add_argument("--regions", choices=SECTIONS, nargs="+", default=SECTIONS)
    args = p.parse_args()
    print(
        json.dumps(
            bake(
                args.source,
                args.inputs,
                args.output,
                args.regions,
                all_gridyards=args.all_gridyards,
            ),
            indent=2,
            default=int,
        )
    )


if __name__ == "__main__":
    main()
