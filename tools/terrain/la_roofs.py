"""Build LAM1 material observations in LAB1 solid order, offline."""
import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
from pathlib import Path
import struct

from affine import Affine
import numpy as np
from rasterio.features import rasterize
from scipy import ndimage
from scipy.signal import correlate
import shapely as sh

if __package__:
    from . import check_la_roofs
    from . import check_la_buildings as lab
    from . import la_buildings, la_cover_sources, la_registration, la_sources
else:
    import check_la_roofs
    import check_la_buildings as lab
    import la_buildings
    import la_cover_sources
    import la_registration
    import la_sources

DISTRICTS = ((la_sources.CIVIC, lab.CITY), (la_sources.ECHO, lab.PARK),
             (la_sources.SOUTH, lab.SOUTH))


@dataclass(frozen=True)
class Layer:
    district: str
    building: int
    ordinal: int
    count: int
    height: int
    dx: int
    dy: int
    score: int


def bands(folder):
    # A common 2 m grid with cell centers at -4749 + n*2 local metres.
    core = la_cover_sources.bands(folder)
    south = la_cover_sources.bands(folder, la_cover_sources.SOUTH)
    if not np.array_equal(core[:625, 750:1375], south[1375:, 1375:]):
        raise ValueError("Base and extension observations disagree at the join")
    data = np.zeros((4500, 3375, 4), np.uint8)
    data[1375:, 625:] = core
    data[:2000, :2000] = south
    if np.count_nonzero(data[:, :, 3]) != 10515625:
        raise ValueError("Incomplete material survey")
    return data


def bodies(packs):
    for district, edition in DISTRICTS:
        data = lab.verified(packs / district.filename, edition)
        for i, group in enumerate(lab.decode(data, edition)):
            yield district.folder, i, group


def prior(east, height):
    """Cross-track displacement in metres, fitted on this dated survey.

    These are empirical edge-alignment parameters. Do not interpret
    them as flight telemetry. No reliable prior on the far east edge.
    """
    if east < -2850:
        return (east + 3897) * height / (5500 - height)
    if east < 1400:
        return (east + 490) * height / (4900 - height)
    return 0.


def scores(shape, data, px, py, radius, calibration=False):
    """Signed Sobel agreement around candidate translated roof edges."""
    west, south, east, north = shape.bounds
    x0, y0 = int((west + 4750)//2) - 2, int((south + 4750)//2) - 2
    x1, y1 = int((east + 4750)//2) + 3, int((north + 4750)//2) + 3
    if (x0 + px < radius or y0 + py < radius or x1 + px + radius > data.shape[1]
            or y1 + py + radius > data.shape[0]):
        return None
    crop = data[y0+py-radius:y1+py+radius, x0+px-radius:x1+px+radius]
    if crop[:, :, 3].min() == 0:
        return None
    y, x = np.ogrid[y0:y1, x0:x1]
    dtype = np.float32 if calibration else float
    model = sh.contains_xy(shape, x*2 - 4749, y*2 - 4749).astype(dtype)
    if model.sum() < 12:
        return None
    rgb = crop[:, :, :3].astype(dtype)
    lum = (rgb[:, :, 0] + 2*rgb[:, :, 1] + rgb[:, :, 2]) / 4
    vx, vy = ndimage.sobel(lum, axis=1), ndimage.sobel(lum, axis=0)
    mx, my = ndimage.sobel(model, axis=1), ndimage.sobel(model, axis=0)
    weight = np.maximum(200, np.hypot(vx, vy))
    fit = (correlate(vx/weight, mx, mode="valid", method="fft")
           + correlate(vy/weight, my, mode="valid", method="fft"))
    if calibration:
        return fit / np.hypot(mx, my).sum()
    return np.rint(fit * 1000 / np.hypot(mx, my).sum()).astype(np.int32)


def place(shape, h, data):
    """Keep small roofs near their observed sites, refine taller ones."""
    west, _, east, _ = shape.bounds
    center = (west + east) / 2
    dx = prior(center, h)
    px = round(dx / 2)
    if h < 14 and center < 1400:
        return px, 0, 0
    radius = 1 + int(h * .018) if center < 1400 else min(8, 1 + round(h * .24))
    score = scores(shape, data, px, 0, radius)
    if score is None:
        return px, 0, 0
    y, x = np.mgrid[-radius:radius+1, -radius:radius+1]
    penalty = (((x + px)*2 - dx)/(2.5 + .017*h))**2 + (y*2/(2.5 + .023*h))**2
    ranked = score - np.rint(130 * penalty).astype(np.int32)
    i, j = np.unravel_index(np.argmax(ranked), score.shape)
    return int(px + x[i, j]), int(y[i, j]), int(score[i, j])


def interior(packs, data):
    """Return only samples entirely surrounded by the same roof owner.

    A raised tier claims observations ahead of the lower one. Suppress
    likely wall corridors where a high roof leans away from its plan.
    Skip elongated envelopes that would close a large open courtyard.
    """
    layers, shapes, outlines = [], [], []
    for district, index, group in bodies(packs):
        for j, (height, _, _, _, rings) in enumerate(group):
            shape = la_registration.floorplan(rings)
            dx, dy, score = place(shape, height/10, data)
            layers.append(Layer(district, index, j, len(group), height, dx, dy, score))
            raised = sh.transform(shape, lambda xy: xy + [2*dx, 2*dy])
            outlines.append(raised)
            shapes.append((height, len(layers), raised))
            if height > 250 and abs(dx) + abs(dy) > 2:
                corridor = sh.convex_hull(sh.union(shape, raised))
                if corridor.area < 3*shape.area:
                    shapes.append((height - 1, 0, corridor))
    shapes.sort(key=lambda item: (item[0], item[1]))
    owners = rasterize(((shape, i) for _, i, shape in shapes), out_shape=data.shape[:2],
                       transform=Affine(2, 0, -4750, 0, 2, -4750), dtype="int32")
    high = ndimage.maximum_filter(owners, size=3, mode="constant")
    low = ndimage.minimum_filter(owners, size=3, mode="constant")
    y, x = np.where((high == low) & (owners > 0) & (data[:, :, 3] > 0))
    ids = owners[y, x]
    order = np.argsort(ids, kind="stable")
    offsets = np.r_[0, np.cumsum(np.bincount(ids, minlength=len(layers) + 1)[1:])]
    samples = np.column_stack((x[order], y[order], data[y[order], x[order]])).astype(np.int16)
    # A narrow notch can pass between neighboring sample centers.
    # Require a second, continuous inset of just over one cell.
    keep = np.zeros(len(samples), bool)
    totals = np.zeros(len(layers), np.int32)
    for i, shape in enumerate(outlines):
        section = slice(offsets[i], offsets[i+1])
        p = samples[section]
        if len(p) < 4:
            continue
        inset = sh.buffer(shape, -2.05)
        keep[section] = sh.contains_xy(inset, p[:, 0]*2 - 4749, p[:, 1]*2 - 4749)
        totals[i] = np.count_nonzero(keep[section])
    return layers, samples[keep], np.r_[0, np.cumsum(totals)]


def training(samples):
    """Keep a deterministic fifth of 4 m blocks out of color fitting."""
    x, y, r, g, b, n = samples.T
    lum = (r + 2*g + b)//4
    green = ((n - r)*100 > 11*(n + r)) & (g >= r - 6) & (g > b - 8)
    shade = (lum < 86) | ((lum < 117) & (b >= r + 5) & (n < lum - 3))
    blue = (b >= r + 39) | (n < 61)
    good = ~(green | shade | blue) & (lum < 245)
    hold = ((x.astype(np.int32)//2*137 ^ y.astype(np.int32)//2*53) % 5) == 0
    return lum, good & ~hold


def material(samples, layer):
    """Dominant measured RGB mode with a conservative confidence weight."""
    if len(samples) < 4:
        return 0, "small"
    if layer.height >= 360 and layer.score < 180:
        return 0, "weak edge"
    lum, fit = training(samples)
    n = int(fit.sum())
    if n < 3 or n * 4 < len(samples):
        return 0, "obscured"
    hist = np.bincount(lum[fit]//12, minlength=23)
    peak = np.argmax(np.convolve(hist, [1, 2, 3, 2, 1], mode="same"))*12 + 6
    chosen = fit & (abs(lum - peak) <= 26)
    count = int(chosen.sum())
    if count < 3 or count * 100 < 40 * n:
        return 0, "mixed"
    rgb = samples[:, 2:5]
    center = np.sort(rgb[chosen], axis=0)[count//2]
    mad = int(np.sort(abs(rgb[chosen] - center).sum(1)//3)[count//2])
    scatter = int(abs(rgb[fit] - center).sum()//(3*n))
    if mad > 19 or scatter > 40:
        return 0, "scatter"
    confidence = (73 + min(60, count*3) + 85*count//len(samples)
                  - mad*3 - max(0, scatter - 12)*2)
    if layer.height >= 140:
        confidence += min(37, max(-46, (layer.score - 250)//5))
    elif layer.height > 105:
        confidence -= 10
    if layer.height > 350 and layer.score < 320:
        confidence = min(126, confidence)
    if layer.ordinal + 1 < layer.count:
        confidence -= 20
    if confidence < 62:
        return 0, "uncertain"
    r, g, b = map(int, center)
    return (min(255, confidence) << 24) | (r << 16) | (g << 8) | b, "observed"


def convert(layers, observations, offsets):
    words = []
    counts = Counter()
    for i, layer in enumerate(layers):
        samples = observations[offsets[i]:offsets[i+1]]
        color, reason = material(samples, layer)
        counts[layer.district, reason] += 1
        words.append(color)
    for name in sorted(set(k[0] for k in counts)):
        print(name, {r: n for (d, r), n in counts.items() if d == name})
    return words


def pack(words):
    if len(words) != 38046:
        raise ValueError("A material candidate is required for every LAB1 solid")
    header = struct.pack("<4s15I", b"LAM1", 64 + 4*len(words), 32611, 385288, 3768814,
                         20240506, len(words), 3, 9229, 14580, 14237,
                         0xf4456b4e, 0x270c8438, 0xa9dc2378, 4, 2)
    return header + np.asarray(words, dtype="<u4").tobytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("packs", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        parser.error("Keep numeric packs outside the checkout")
    grid = bands(args.sources)
    raw = pack(convert(*interior(args.packs, grid)))
    if hashlib.sha256(raw).hexdigest() != check_la_roofs.SHA:
        raise ValueError("Review changed LAM1 observations before packaging")
    args.output.mkdir(parents=True, exist_ok=True)
    la_buildings.write_pack(args.output / "la-roofs.bin", raw)
    print("CRC32C", hex(lab.crc32c(raw)))


if __name__ == "__main__":
    main()
