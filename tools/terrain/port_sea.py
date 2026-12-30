"""Bake a coarse water-color response from NOAA's non-navigational GIS depth bands.

See PORTTRAFFIC.md for sources, terms and the 2026-12-30 UTC extraction. Keep
the source, charts and working data outside the repository. This output contains
only unitless tint coefficients, neither elevations nor soundings.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from pyproj import Transformer
import shapely as sh

# Shared EPSG:32611 city coordinates, with 64 optical probes per anchor.
WEST, SOUTH, STEP = -55296, -50688, 768
COLS, ROWS = 88, 72
UTM = Transformer.from_crs(4326, 32611, always_xy=True)
WINDOW = (-118.82, 33.60, -118.10, 34.08)


def response(low, high):
    """Mean shallow-water tint across the whole interval, no point depth inferred."""
    if not (math.isfinite(low) and math.isfinite(high) and low < high):
        raise ValueError("Invalid depth interval")
    if high <= 0:
        return 0.0
    a = max(low, 0.0)
    # Artistic falloff in metres. This is not a local optical measurement.
    return 13.0*(math.exp(-a/13.0)-math.exp(-high/13.0))/(high-a)


def probes():
    offsets = (np.arange(8)-3.5)*(STEP/8)
    east = WEST+STEP*np.arange(COLS)
    north = SOUTH+STEP*np.arange(ROWS)
    x = (east[:, None]+offsets).ravel()+385288
    y = (north[:, None]+offsets).ravel()+3768814
    return x, y


def layer(path, x, y):
    data = json.loads(path.read_bytes())
    if data.get("exceededTransferLimit") or not data.get("features"):
        raise ValueError("Incomplete NOAA query")
    print(path.name, len(data["features"]), "areas")
    result = np.zeros((len(y), len(x)))
    window = sh.box(*WINDOW)
    for f in data["features"]:
        p = f["properties"]
        if p.get("VERDAT") is not None:
            raise ValueError("Check the local vertical datum before refreshing")
        gain = response(p["DRVAL1"], p["DRVAL2"])
        if gain <= 0:
            continue
        geom = sh.from_geojson(json.dumps(f["geometry"]))
        poly = sh.transform(sh.intersection(sh.make_valid(geom), window), UTM.transform, interleaved=False)
        if poly.is_empty:
            continue
        e, n, last_e, last_n = poly.bounds
        left, right = x.searchsorted((e, last_e))
        low, high = y.searchsorted((n, last_n))
        if right == left or high == low:
            continue
        sh.prepare(poly)
        inside = sh.contains_xy(poly, x[None, left:right], y[low:high, None])
        current = result[low:high, left:right]
        # At shared chart boundaries keep a deterministic result even
        # when the upstream service changes feature order.
        np.maximum(current, gain, out=current, where=inside)
    return result


def levels(harbor, approach):
    # Only fill holes in the more detailed service. Aggregating over
    # water rather than dry probes avoids treating land as deep water.
    values = np.where(harbor > 0, harbor, approach).reshape(ROWS, 8, COLS, 8)
    counts = (values > 0).sum(axis=(1, 3))
    mean = values.sum(axis=(1, 3))/np.maximum(counts, 1)
    return np.where(counts < 3, 0, 1+np.rint(mean*14)).astype(np.uint32)


def generate(harbor, approach):
    x, y = probes()
    h = layer(harbor, x, y)
    a = layer(approach, x, y)
    colors = levels(h, a)
    print(int((colors > 0).sum()), "supported tints of", colors.size)
    shifts = np.arange(8, dtype=np.uint32)*4
    words = np.bitwise_or.reduce(colors.reshape(-1, 8) << shifts, axis=1)
    lines = ["namespace projector", "",
             "// Water color coefficients fitted to NOAA Office of Coast Survey depth bands.",
             "// Illustration only. Never use for navigation. See tools/terrain/PORTTRAFFIC.md.",
             f"priv fn port_sea_data()->[u32;{len(words)}] {{", "    ["]
    for i in range(0, len(words), 8):
        lines.append("        "+",".join(f"0x{n:08x}" for n in words[i:i+8])+",")
    lines.extend(["    ]", "}", ""])
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("harbor", type=Path)
    parser.add_argument("approach", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    output = Path(__file__).resolve().parents[2]/"src/porttrafficdepth.blood"
    result = generate(args.harbor, args.approach)
    if args.write:
        output.write_text(result)
    elif result != output.read_text():
        raise SystemExit("Color profile differs. Check coverage, units, dates and sources first.")
