"""Offline second look at ambiguous north Strip roofs. See docs/STRIPROOFS.md."""
import argparse
from collections import Counter, defaultdict
import hashlib
import os
from pathlib import Path

import numpy as np
import shapely as sh

from . import east_naip, roof_tones, strip_roofs as sr

CSV_SHA256 = "a8c8a9a211244c5dc36426e2e6f327a88ca159be286e4593af02571ba24bc888"
CLUB = sh.box(674, -547.5, 1106.5, -316.5)
REVIEW = {"unstable", "too few samples"}
SHIFTS = np.array([(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)], dtype="i4")


def interior(ring, inset):
    core = sh.buffer(ring, -inset / sr.STEP, quad_segs=1)
    if sh.is_empty(core):
        return np.empty((0, 2), dtype="i4")
    a, b, c, d = sh.bounds(core).astype(int)
    v, u = np.mgrid[b:d + 1, a:c + 1]
    inside = sh.contains_xy(core, u, v)
    return np.column_stack((u[inside], v[inside]))


def median(rgb):
    return np.floor(np.median(rgb, axis=0) + .5).astype("i4")


def mode(rgb):
    """Seek a bright majority using multiple seeds, without averaging two finishes."""
    light = rgb @ [1, 2, 1]
    order = light.argsort(kind="stable")
    best = None
    for decile in (5, 6, 7, 8):
        lo = (decile - 1) * len(rgb) // 10
        hi = (decile + 1) * len(rgb) // 10
        seed = median(rgb[order[lo:hi]])
        for _ in range(6):
            good = np.abs(rgb - seed).max(axis=1) <= 22
            if not good.any():
                break
            center = median(rgb[good])
            if np.array_equal(center, seed):
                # A darker majority cannot displace a well-supported sunlit face.
                if 100 * (light > seed @ [1, 2, 1] + 100).sum() > 15 * len(light):
                    break
                score = (int(good.sum()), int(seed @ [1, 2, 1]))
                if best is None or score > best[0]:
                    best = score, seed, good
                break
            seed = center
    return None if best is None else best[1:]


def consensus(image, clear, ring, offset, small):
    """Measure only the 2.1 m inset. Test the same cluster after four one-pixel shifts."""
    xy = interior(ring, 2.1)
    if len(xy) < (8 if small else 23):
        return None
    x, y = (xy[None, :, :] + offset + SHIFTS[:, None, :]).transpose(2, 0, 1)
    estimates = []
    support = []
    for j, (u, v) in enumerate(zip(x, y)):
        valid = clear[v, u]
        if valid.sum() * 100 < len(xy) * (75 if j == 0 else 55):
            return None
        rgb = image[v[valid], u[valid], :3].astype("i4")
        result = mode(rgb)
        if result is None:
            return None
        color, member = result
        estimates.append(color)
        support.append(int(100 * member.sum() // len(xy)))
        if j == 0:
            ref = color
            hit = xy[valid][member]
            mid = xy.mean(axis=0)
            quadrant = (hit[:, 0] >= mid[0]) + 2 * (hit[:, 1] >= mid[1])
            sectors = int((np.bincount(quadrant) >= (1 if small else 3)).sum())
            brighter = int(100 * (((rgb - ref) @ [1, 2, 1]) > 100).sum() // len(rgb))
            q = np.percentile(rgb[member], [25, 75], axis=0)
            scatter = int(np.ceil((q[1] - q[0]).max()))
            dominance = int(100 * len(hit) // len(rgb))
    shift = int(np.abs(np.asarray(estimates) - ref).max())
    shell = 100
    corroborating = 0
    if small:
        # The surrounding band may corroborate the deep core, never supply RGB.
        band = interior(ring, 1.5)
        band = band[~sh.contains_xy(sh.buffer(ring, -2.1 / sr.STEP, quad_segs=1), *band.T)]
        if len(band) < 10:
            return None
        u, v = (band + offset).T
        ok = clear[v, u] & (np.abs(image[v, u, :3] - ref).max(axis=1) <= 22)
        corroborating = int(ok.sum())
        shell = int(100 * ok.sum() // len(band))
    return ref, dict(n=len(xy), count=len(hit), dominance=dominance, support=support[0],
                     worst=min(support), shift=shift, scatter=scatter, brighter=brighter,
                     sectors=sectors, shell=shell, band=corroborating)


def close_edges(image, ring, offset, color):
    """Compare closer edge pairs with four 4.5 m cardinal displacements."""
    moves = np.array([(0, 0), (5, 0), (-5, 0), (0, 5), (0, -5)], dtype="i4")
    line = ring.exterior
    n = int(np.ceil(line.length * sr.STEP / 1.2))
    step = line.length / n
    at = (np.arange(n) + .5) * step

    def xy(d):
        return sh.get_coordinates(sh.line_interpolate_point(line, d))

    forward = xy(at + .25 * step) - xy(at - .25 * step)
    length = np.hypot(*forward.T)
    if np.any(length < 1e-6):
        return -100
    sign = 1 if line.is_ccw else -1
    normal = forward[:, ::-1] * [-1, 1] * sign / length[:, None]
    samples = xy(at) + offset + moves[:, None, :]

    def difference(direction):
        taps = np.rint(samples + direction * normal * (1.25 / sr.STEP))
        x, y = taps.astype("i4").transpose(2, 0, 1)
        return np.abs(image[y, x, :3] - color).max(axis=2)

    near, far = difference(1), difference(-1)
    support = ((near <= 24) & (far >= 30) & (far - near >= 18)).sum(axis=1)
    return int(100 * (support[0] - support[1:].max()) // n)


def anchor(image, ring, offset, color):
    # Sides must agree more closely here than at four nearby false locations.
    moves = np.array([(0, 0), (7, 5), (5, -7), (-7, -5), (-5, 7)], dtype="i4")
    strength, imbalance = roof_tones.boundaries(
        image, np.repeat(ring, len(moves)), sr.STEP, offset + moves,
        np.tile(color, (len(moves), 1)))
    return dict(close_margin=close_edges(image, ring, offset, color),
                edge=int(strength[0]), imbalance=int(imbalance[0]),
                margin=int(strength[0] - strength[1:].max()))

def reliable(color, d, small):
    # Less core area demands stronger spatial and spectral corroboration.
    if (not 400 <= color @ [1, 2, 1] <= 980 or roof_tones.closest(color[None])[1][0] > 27
            or d["shift"] > 8 or d["brighter"] > 12 or d["sectors"] < 3
            or d["imbalance"] > 65 or d["margin"] < 10 or d["close_margin"] <= 0):
        return False
    if not small:
        return (d["count"] >= 16 and d["dominance"] >= 51 and d["support"] >= 45
                and d["worst"] >= 38 and d["scatter"] <= 18 and d["edge"] >= 30)
    if d["n"] < 12:
        if (d["support"] < 100 or d["shell"] < 90 or d["worst"] < 85
                or d["sectors"] < 4 or d["count"] + d["band"] < 19):
            return False
    return (d["count"] >= 8 and d["dominance"] >= 80 and d["support"] >= 75
            and d["worst"] >= 65 and d["scatter"] <= 14
            and d["shell"] >= 75 and d["edge"] >= 40)


def votes(controls, audit, read_image):
    """Re-register with the same controls. Every covering window has a veto."""
    rings = sh.transform(np.array([b.ring for b in controls]), sr.metric)
    bounds = sh.bounds(rings)
    result = defaultdict(list)
    displaced = defaultdict(list)
    for window, key in enumerate(sr.WINDOWS):
        ids = np.flatnonzero(east_naip.contained(bounds, key))
        review = [(i, controls[j].way) for i, j in enumerate(ids)
                  if audit[controls[j].way]["status"] in REVIEW]
        if not review:
            continue
        image = read_image(key)
        shapes = roof_tones.position(rings[ids], key, sr.STEP)
        offsets = roof_tones.alignment(image, shapes, sr.STEP)
        if offsets is None:
            raise ValueError("Unregistered NAIP window")
        clear = roof_tones.unobstructed(image)
        for i, uid in review:
            small = audit[uid]["status"] == "too few samples"
            # Run the complete decision at four deliberately wrong offsets too.
            # Only the registered position can contribute to the companion.
            for j, move in enumerate(5 * SHIFTS):
                offset = offsets[i] + move
                test = consensus(image, clear, shapes[i], offset, small)
                choice = None
                if test is not None:
                    color, stats = test
                    stats.update(anchor(image, shapes[i], offset, color))
                    if reliable(color, stats, small):
                        choice = (color, window, key[0], offset, stats)
                if j == 0:
                    result[uid].append(choice)
                else:
                    displaced[uid, j].append(choice)
    if len(displaced) != 720 or any(combine(v) is not None for v in displaced.values()):
        raise ValueError("Displaced roof controls differ from the reviewed fixture")
    print("Rejected displaced controls", len(displaced))
    return result


def combine(answers):
    if not answers or any(a is None for a in answers):
        return None
    if np.ptp([a[0] for a in answers], axis=0).max() > 5:
        return None
    return answers[0]


def extend(controls, samples, audit, first, read_image):
    revised = {uid: rec.copy() for uid, rec in audit.items()}
    choices = dict(first)
    evidence = {}
    for uid, answers in votes(controls, audit, read_image).items():
        selected = combine(answers)
        if selected is None:
            continue
        if uid in first or uid not in samples or audit[uid]["status"] not in REVIEW:
            raise ValueError("Unexpected recovery candidate")
        color, window, raster, offset, stats = selected
        evidence[uid] = stats
        revised[uid].update(status="accepted", window=window, raster=raster,
                            dx=offset[0], dy=offset[1], r=color[0], g=color[1], b=color[2])
        choices[uid] = np.tile(color, (len(samples[uid]), 1))
    return choices, revised, evidence


def rows(raw):
    return np.frombuffer(raw, "<u4", (len(raw) - 20) // 4, 16).reshape(-1, 2)


def unchanged(base, extended):
    original = rows(base)
    result = rows(extended)
    where = np.searchsorted(result[:, 0], original[:, 0])
    if np.any(where >= len(result)) or not np.array_equal(result[where], original):
        raise ValueError("First-pass roof changed or disappeared")


def counts(controls, samples, revised, evidence, raw):
    club = [b.way for b in controls if CLUB.covers(b.ring)]
    small = [b.way for b in controls if CLUB.covers(b.ring) and b.ring.area < 100]
    for label, group in (("North", list(revised)), ("Country Club", club), ("Under 100", small)):
        print(label, "outlines", len(group), "eligible", sum(i in samples for i in group),
              "accepted", sum(revised[i]["status"] == "accepted" for i in group),
              "recovered", sum(i in evidence for i in group),
              "records", sum(revised[i]["records"] for i in group))
    y, x = np.divmod(rows(raw)[:, 0].astype("i4"), 4224)
    print("Projected samples inside box", int(sh.intersects_xy(CLUB, x - 867, y - 1664).sum()))


def prepare(pbf, city, work):
    if (work.is_symlink() or not work.is_dir()
            or work.resolve().is_relative_to(sr.east_mask.ROOT)):
        raise ValueError("Expected the original private review directory")
    grid = sr.surfaces(city)
    scene = sr.geometry(pbf)
    controls, samples, audit = sr.candidates(scene, grid)

    def read_image(key):
        return east_naip.observation(work / "naip", key, sr.WINDOWS[key])

    first, _ = sr.observations(controls, samples, audit, read_image)
    base = sr.encode(first, samples, audit, grid)
    sr.verify(base, grid)
    if (hashlib.sha256(base).hexdigest() != sr.PACK_SHA256
            or (work / "strip-roofs.bin").read_bytes() != base
            or (work / "strip-roofs.csv").read_bytes() != sr.report(audit)):
        raise ValueError("First-pass replay differs from the original files")

    choices, revised, evidence = extend(controls, samples, audit, first, read_image)
    raw = sr.encode(choices, samples, revised, grid)
    diagnostics = sr.report(revised)
    unchanged(base, raw)
    sr.verify(raw, grid)
    sr.check_streets(raw, grid, scene[3])
    if (hashlib.sha256(raw).hexdigest() != sr.RECOVERY_SHA256
            or hashlib.sha256(diagnostics).hexdigest() != CSV_SHA256):
        raise ValueError("Unreviewed recovery fixture")
    folder = work / "roof2"
    folder.mkdir(mode=0o700, exist_ok=True)
    sr.write_private(folder, raw, diagnostics)
    counts(controls, samples, revised, evidence, raw)
    print("Recovered by original decision", Counter(audit[i]["status"] for i in evidence))
    print("Footer", hex(int.from_bytes(raw[-4:], "little")), "SHA-256", sr.RECOVERY_SHA256)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("pbf", "city", "work"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    prepare(args.pbf, args.city, args.work)


if __name__ == "__main__":
    os.umask(0o077)
    main()
