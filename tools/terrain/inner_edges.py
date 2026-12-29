"""Check registered walls and interiors in five placements per footprint."""
import numpy as np
import shapely as sh

from . import east_blocks, east_edges, east_naip, roof_tones


def color_match(scores, cores, codes, strength, imbalance, corroborated, which):
    """Require a localized roof color, two wall runs and independent evidence.

    Multiple neighboring houses can share a color. Reject any second passing
    placement in the same window. Apply the identical rule to each control.
    """
    q = np.rint(scores * 10000).astype("i8")
    _, edge, sides, _, contrast = q[:, which].T
    others = np.sort(np.delete(q[:, :, 4], which, axis=1), axis=1)
    pair = others[:, 1] + others[:, 2]
    good = corroborated & cores[:, which] & (codes[:, which] != 0)
    good &= np.count_nonzero(codes, axis=1) == 1
    good &= (strength[:, which] >= 35) & (imbalance[:, which] <= 65)
    good &= (sides >= 20000) & (edge >= 3000) & (contrast >= 400000)
    return good & (10 * contrast >= 6 * pair)


def measure(image, local, select):
    """Use only the opposite half of each window to locate a test outline."""
    shifts = roof_tones.alignment(image, local, .9)
    if shifts is None:
        return None
    shapes = local[select]
    shifts = shifts[select]
    n = len(shapes)
    mask = roof_tones.unobstructed(image)
    cores = np.zeros((n, 5), bool)
    codes = np.zeros((n, 5), "u1")
    strength = np.zeros((n, 5), "i4")
    imbalance = np.zeros((n, 5), "i4")
    scores = np.zeros((n, 5, 5))
    for i, delta in enumerate(((0, 0), *east_edges.CONTROL)):
        offsets = shifts + delta
        for offset in np.unique(offsets, axis=0):
            same = (offsets == offset).all(axis=1)
            if i == 0:
                cores[same, 0], scores[same] = east_edges.verify(image, shapes[same], offset)
            else:
                cores[same, i] = east_edges.interiors(image, shapes[same], offset)
        _, rgb, codes[:, i] = roof_tones.classify(image, mask, shapes, .9, offsets)
        strength[:, i], imbalance[:, i] = roof_tones.boundaries(image, shapes, .9, offsets, rgb)
        if i == 0:
            color = rgb
    return dict(cores=cores, scores=scores, codes=codes, strength=strength, imbalance=imbalance, color=color)


def windows(metric, selected, sources):
    """Preserve catalog order in each plate and require a complete search margin."""
    ids = np.full(len(metric), -1, "i4")
    ids[selected] = np.arange(len(selected))
    if len(np.unique(selected)) != len(selected):
        raise ValueError("Repeated observation target")
    query = sh.STRtree(metric)
    for folder, key, pins in sources:
        _, x, y, w, h = key
        box = sh.box(x + 18.9, y + 18.9, x + w * .9 - 18.9, y + h * .9 - 18.9)
        members = np.sort(query.query(box, predicate="contains"))
        keep = ids[members] >= 0
        if np.any(keep):
            yield folder, key, pins, ids[members[keep]], roof_tones.position(metric[members], key, .9), keep


def observations(metric, selected, sources):
    for folder, key, pins, ids, local, choose in windows(metric, selected, sources):
        image = east_naip.observation(folder, key, pins)
        yield ids, measure(image, local, choose)


def evidence(corroborated, observations):
    """Use the first aligned observation and reject contradictory colors."""
    n = len(corroborated)
    seen = np.zeros(n, bool)
    aligned = np.zeros(n, bool)
    clean = np.zeros(n, bool)
    code = np.zeros(n, "u1")
    low = np.full((n, 3), 255, "i4")
    high = np.zeros((n, 3), "i4")
    quality = np.zeros(n)
    edge = np.zeros((n, 5), bool)
    painted = np.zeros((n, 5), bool)
    used = count = 0
    for ids, result in observations:
        count += 1
        seen[ids] = True
        if result is None:
            continue
        used += 1
        first = ~aligned[ids]
        aligned[ids] = True
        take = ids[first]
        cores, scores, codes = result["cores"], result["scores"], result["codes"]
        clean[take] = cores[first, 0]
        code[take] = codes[first, 0]
        quality[take] = scores[first, 0, 0]
        for i in range(5):
            match = cores[:, i] & east_blocks.supported(scores, i)
            more = color_match(scores, cores, codes, result["strength"], result["imbalance"],
                               corroborated[ids], i)
            edge[take, i] = match[first]
            painted[take, i] = (more & ~match)[first]
        measured = codes[:, 0] > 0
        review = ids[measured]
        rgb = result["color"][measured]
        low[review] = np.minimum(low[review], rgb)
        high[review] = np.maximum(high[review], rgb)
    contrast = (high - low).max(axis=1) > 24
    code[contrast] = 0
    painted[contrast, 0] = False
    print("Aligned windows", used, "of", count, "inconsistent colors", contrast.sum())
    print("Wall support at source and four displaced controls", *edge.sum(axis=0))
    print("Additional color support at source and controls", *painted.sum(axis=0))
    return seen, aligned, clean, edge[:, 0], painted[:, 0], quality, code
