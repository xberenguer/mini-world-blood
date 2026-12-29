"""Build indexed VPM1 tone masks from the verified seven-sheet pavement survey."""
import argparse
import hashlib
import os
from pathlib import Path

import numpy as np

from . import check_pavement as check, east_mask, inner_mask, lots
from . import pavement_mask as guard, pavement_tones as tones


def encode(index, codes):
    """Emit exactly one sample bit for each nonzero tone in each 8x8 group."""
    if (codes.ndim != 1 or codes.shape != index.shape or codes.dtype != np.uint8 or
            index.dtype.kind not in "iu" or np.any(codes > 3) or
            np.any(index < 0) or np.any(index >= check.WIDTH * check.HEIGHT) or
            np.any(index[1:] <= index[:-1])):
        raise ValueError("Invalid or unsorted pavement samples")
    selected = codes != 0
    y, x = np.divmod(index[selected].astype("i4"), check.WIDTH)
    section = y // 64 * check.COLS + x // 64
    sub = y % 64 // 8 * 8 + x % 64 // 8
    tap = y % 8 * 8 + x % 8
    key = (section * 3 + codes[selected] - 1) * 64 + sub
    order = np.argsort(key)
    key = key[order]
    first = np.flatnonzero(np.diff(key, prepend=-1))
    bits = np.left_shift(np.uint64(1), tap[order].astype("u8"))
    words = np.bitwise_or.reduceat(bits, first).astype("<u8")
    groups = key[first]
    ids = groups // 192
    opened = np.unique(ids)
    ends = np.searchsorted(ids, opened + 1)
    occupied = np.zeros((check.COLS * check.ROWS, 3), "<u8")
    np.bitwise_or.at(occupied, (ids, groups // 64 % 3),
                     np.left_shift(np.uint64(1), (groups % 64).astype("u8")))
    result = bytearray(check.START)
    counts = np.bincount(codes, minlength=4)[1:]
    check.HEADER.pack_into(result, 0, *check.PREFIX, len(opened), len(words), counts.sum(), *counts)
    start = 0
    for slot, end in zip(opened, ends):
        check.ENTRY.pack_into(result, check.HEADER.size + 4 * int(slot), len(result))
        result.extend(occupied[slot].tobytes())
        result.extend(words[start:end].tobytes())
        start = end
    return bytes(result)


def assignment(study):
    values = study.consensus()
    supported = np.count_nonzero(values)
    near = np.array([(y + dy - check.TOP) * check.WIDTH + x + dx - check.LEFT
                     for x, y in check.PROBES for dy in (0, 1) for dx in (0, 1)])
    values[np.isin(study.index, near)] = 0
    voted = np.count_nonzero(values)
    code, rejected, solo = tones.coherent(study.index, values, (check.HEIGHT, check.WIDTH))
    print("Agreement, protected, sharp changes, singletons", supported, supported - voted,
          rejected, solo)
    return code


# Per-channel medians of the final classes, in unshaded survey light.
RGB = np.array(((0, 0, 0), (82, 90, 93), (118, 121, 118), (150, 149, 141)), "i4")


def report(study, code, tags):
    use = code > 0
    index = study.index
    print("Aligned, considered, withheld", study.aligned, study.windows, 1)
    print("Eligible, in window, aligned, inside, clean, stable", len(index),
          *study.visits.sum(axis=0), np.count_nonzero(study.median))
    print("Control count, aligned and displaced passes", *study.tests)
    print("Assigned, no lamp spill, solar restorations", use.sum(),
          np.count_nonzero(tags[use] < 128), np.count_nonzero(tags[use] & 64))
    print("Area, eligible, accepted, dark, medium, pale")
    x = index % check.WIDTH + check.LEFT
    y = index // check.WIDTH + check.TOP
    for name, l, t, w, h in (*inner_mask.SHEETS, ("camera 7226 1408", 3613, 704, 1280, 832)):
        within = (x >= l) & (x < l + w) & (y >= t) & (y < t + h)
        counts = np.bincount(code[within], minlength=4)[1:]
        print(name, within.sum(), counts.sum(), *counts)
    day = guard.DAY[tags & 63]
    for label, values in (("withheld", study.held), ("repeat", study.repeat)):
        near = use & (values > 0)
        pairs = code[near] * 4 + tones.classes(values[near])
        counts = np.bincount(pairs, minlength=16).reshape(4, 4)
        print(label, "comparisons, exact classes", near.sum(), np.trace(counts))
        print(counts[1:, 1:])
        for name, rgb in (("original", day[near]), ("classified", RGB[code[near]])):
            light = (rgb @ [1, 2, 1] + 2) // 4
            print(name, "mean absolute brightness error", round(np.mean(np.abs(light - values[near])), 3))
    for key in (1, 2, 3):
        median = np.median(study.rgb[code == key], axis=0)
        if not np.array_equal(median, RGB[key]):
            raise ValueError("Unexpected class medians")
    for weight in (0, 128, 192, 256):
        blend = (day[use] * (256 - weight) + RGB[code[use]] * weight + 128) // 256
        err = np.abs(blend - study.rgb[use])
        print("Survey weight / 256, absolute RGB error, p90 worst", weight,
              round(err.mean(), 3), np.quantile(err.max(axis=1), .9))


def build(sites, photos, output):
    east_mask.private_output(output)
    lots.checked(sites, *check.SITES)
    tags = np.fromfile(sites, "u1")
    index = np.flatnonzero(tags).astype("i4")
    study = tones.survey(index, photos)
    code = assignment(study)
    report(study, code, tags[index])
    raw = encode(index, code)
    if ((len(raw), hashlib.sha256(raw).hexdigest()) != check.EDITION or
            check.pins.crc32c(raw) != check.CRC):
        raise ValueError("Different VPM1 edition")
    decoded = np.frombuffer(check.inspect(raw, tags), "u1")
    if not np.array_equal(decoded[index], code):
        raise ValueError("Tone masks did not round trip")
    with output.open("xb") as stream:
        stream.write(raw)
    print("Prepared VPM1", *check.EDITION, f"{check.CRC:08x}")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("sites", "photos", "output"):
        parser.add_argument(key, type=Path)
    build(**vars(parser.parse_args()))
