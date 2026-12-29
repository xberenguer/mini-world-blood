"""Classify registered VLT1 and VLB1 spans with the measured roof palette."""
import argparse
import hashlib
import os
from pathlib import Path

import numpy as np
import shapely as sh

from . import check_roof_colors as check, east_clearance, east_edges, east_mask, east_naip
from . import lots, rim_audit, rim_blocks, rim_mask, roof_source, roof_tones as tones

STATUS = ("outside observation", "no registration", "too few samples",
          "obstructed", "unstable", "unsupported edge", "outside palette",
          "accepted", "conflicting observations")


def registration(city, pbf, microsoft, ranges, streets, east_map, east_images, mask, photos):
    """Recover the exact owners. A seed or a shared top row is insufficient."""
    lots.checked(pbf, *east_mask.PBF[1:])
    lots.checked(mask, *rim_mask.MASK)
    field = np.memmap(mask, mode="r", dtype="u1").reshape(-1, 1024, 1024)
    known = rim_blocks.reproduce(city, microsoft, ranges, streets, east_map, east_images)
    new, heights, _ = rim_blocks.survey(city, pbf, ranges, streets, field, photos, known)
    extra = rim_blocks.verify(city, streets, field, known, new, heights)
    homes, blocks, _, previous = known
    outer = previous[1][1]
    for raw, pin in ((outer, check.VLT), (extra, check.VLB)):
        if (len(raw), hashlib.sha256(raw).hexdigest()) != pin:
            raise ValueError("Unexpected input for the roof registration")
    return (homes, outer), (np.concatenate((blocks, new)), extra)


def owners(rings, data):
    """Re-run the half-open conversion and check every released span in order."""
    index, y, x, end = lots.spans(*sh.get_coordinates(rings, return_index=True))
    tile = y // 256 * 128 + x // 256
    order = np.lexsort((x, y, tile))
    sx, sy, width, _ = east_clearance.spans(data)
    if (not np.array_equal(x[order], sx) or not np.array_equal(y[order], sy) or
            not np.array_equal((end - x)[order], width)):
        raise ValueError("Mismatched span registration")
    if np.any(np.bincount(index, minlength=len(rings)) == 0):
        raise ValueError("Unregistered roof")
    return index[order]


class Review:
    """Choose the first passing observation at the finest registered scale."""

    def __init__(self, n):
        self.status = np.zeros(n, "u1")
        self.step = np.zeros(n, "u1")
        self.code = np.zeros(n, "u1")
        self.rgb = np.zeros((n, 3), "i4")
        self.low = np.full((n, 3), 255, "i4")
        self.high = np.zeros((n, 3), "i4")
        self.counts = np.zeros(n, "i4")
        self.controls = np.zeros(3, "i4")
        self.paired = np.full(n, -1, "i4")

    def observe(self, dm, ids, stage, rgb, code):
        # A coarse pass cannot rescue a failure in an aligned finer window.
        # It can still expose inconsistent observations of the same roof.
        matched = stage == 7
        if dm == 18:
            compare = matched & (self.step[ids] == 9) & (self.code[ids] != 0)
            tested = ids[compare]
            delta = np.abs(self.rgb[tested] - rgb[compare]).max(axis=1)
            self.paired[tested] = np.maximum(self.paired[tested], delta)
        self.counts[ids[matched]] += 1
        self.low[ids[matched]] = np.minimum(self.low[ids[matched]], rgb[matched])
        self.high[ids[matched]] = np.maximum(self.high[ids[matched]], rgb[matched])
        previous = self.step[ids]
        if np.any(previous > dm):
            raise ValueError("Use fine observations before coarse")
        choose = (self.status[ids] < stage) & ((previous == 0) | (previous == dm))
        take = ids[choose]
        self.step[take] = dm
        self.status[take] = stage[choose]
        self.rgb[take] = rgb[choose]
        self.code[take] = code[choose]

    def evaluate(self, ids, dm, image, local):
        self.status[ids] = np.maximum(self.status[ids], 1)
        step = dm / 10
        offsets = tones.alignment(image, local, step)
        if offsets is None:
            return False
        mask = tones.unobstructed(image)
        stage, rgb, code = tones.classify(image, mask, local, step, offsets)
        self.observe(dm, ids, stage, rgb, code)
        # Displaced controls never affect the selected colors. Count tests,
        # including repeated evaluations in overlapping windows.
        test = ids % 8 == 0
        if test.any():
            shift = (7, 5) if dm == 9 else (4, 3)
            away = tones.classify(image, mask, local[test], step, offsets[test] + shift)
            self.controls += (test.sum(), (stage[test] == 7).sum(), (away[0] == 7).sum())
        return True

    def finish(self):
        conflict = (self.status == 7) & ((self.high - self.low).max(axis=1) > 24)
        self.status[conflict] = 8
        self.code[conflict] = 0
        if not np.array_equal(self.code != 0, self.status == 7):
            raise ValueError("Inconsistent coverage status")

    def report(self, centers, first):
        regions, _ = rim_audit.positions(centers)
        matched = self.code != 0
        print("Regional counts", *rim_audit.REGIONS)
        for i, name in enumerate(STATUS):
            print(name, *np.bincount(regions[self.status == i], minlength=len(rim_audit.REGIONS)))
        for label, section in (("VLT1", slice(None, first)), ("VLB1", slice(first, None))):
            print(label, "roof counts 0 through 15", *np.bincount(self.code[section], minlength=16))
        print("At 0.9 m and 1.8 m", *((self.step[matched] == dm).sum() for dm in (9, 18)))
        print("Repeated positive observations", (self.counts > 1).sum())
        print("Control trials, aligned and displaced matches", *self.controls)
        compared = self.paired[self.paired >= 0]
        if compared.size:
            print("Both scales matched, count and P50 P90 P99 of largest difference",
                  len(compared), *np.percentile(compared, (50, 90, 99)))
        if matched.any():
            err = np.abs(self.rgb[matched] - tones.RGB[self.code[matched]])
            quantiles = np.percentile(err.max(axis=1), (50, 90, 99, 100))
            print(f"Mean absolute RGB error {err.mean():.2f}, largest-channel P50 P90 P99 max", *quantiles)


def review(shapes, sources):
    """Check the complete locked survey. Only numeric codes leave the bake."""
    metric = np.concatenate([east_edges.metric(shapes[i:i + 16000])
                             for i in range(0, len(shapes), 16000)])
    tree = sh.STRtree(metric)
    result = Review(len(metric))
    aligned = 0
    total = 0
    for folder, dm, key, pins in sources:
        total += 1
        step = dm / 10
        _, x, y, w, h = key
        box = sh.box(x + 18.9, y + 18.9, x + w * step - 18.9, y + h * step - 18.9)
        ids = np.sort(tree.query(box, predicate="contains"))
        image = east_naip.observation(folder, key, pins)
        if not len(ids):
            continue
        local = tones.position(metric[ids], key, step)
        aligned += result.evaluate(ids, dm, image, local)
    result.finish()
    print(f"{aligned} of {total} windows aligned with eligible outlines")
    return result


def pack(codes):
    if codes.ndim != 1 or codes.dtype.kind not in "iu" or np.any((codes < 0) | (codes > 15)):
        raise ValueError("Expected four-bit class numbers")
    out = codes[::2].astype("u1")
    high = codes[1::2].astype("u1")
    out[:len(high)] |= high << 4
    return out.tobytes()


def encode(classes, maps):
    """Encode in VLT1 order, followed by a separate VLB1 nibble array."""
    if tuple(map(len, maps)) != check.SPANS or tuple(map(len, classes)) != check.SHAPES:
        raise ValueError("Unexpected class layout")
    blocks = [code[index] for code, index in zip(classes, maps)]
    painted = tuple(np.count_nonzero(row) for row in blocks)
    counts = tuple(np.count_nonzero(row) for row in classes)
    header = check.HEADER.pack(*check.PREFIX, *painted, *check.SHAPES, *counts)
    data = header + b"".join(map(pack, blocks))
    check.inspect(data, painted, counts)
    print("Colored spans", *painted, "colored roofs", *counts)
    return data


def build(city, pbf, microsoft, ranges, streets, east_map, east_images, mask, photos, extra, output):
    east_mask.private_output(output)
    layers = registration(city, pbf, microsoft, ranges, streets, east_map, east_images, mask, photos)
    index = tuple(owners(*layer) for layer in layers)
    shapes = np.concatenate([geometry for geometry, _ in layers])
    sources = roof_source.survey(east_images, photos, extra)
    field = review(shapes, sources)
    first = len(layers[0][0])
    field.report(sh.get_coordinates(sh.centroid(shapes)), first)
    raw = encode((field.code[:first], field.code[first:]), index)
    pin = len(raw), hashlib.sha256(raw).hexdigest()
    if pin != check.VRC or check.crc32c(raw) != check.CRC:
        raise ValueError(f"Unexpected VRC1 registration {pin}")
    with output.open("xb") as stream:
        stream.write(raw)
    print(*pin)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("city", "pbf", "microsoft", "ranges", "streets", "east_map",
                     "east_images", "mask", "photos", "extra", "output"):
        parser.add_argument(argument, type=Path)
    build(**vars(parser.parse_args()))
