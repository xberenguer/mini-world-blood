"""Lake Mead optical material. Offline only. No survey pixels in Git.

Contains modified Copernicus Sentinel data (2026). First run mead.py
fetch/build. Then fetch the blue band and prepare the paired material.

    python -B tools/terrain/mead_colour.py fetch CACHE
    python -B tools/terrain/mead_colour.py build CACHE ridge.bin mead.bin mead-colour.bin

No change to water labels, vegetation, roads or artificial light. BGRA
bytes at the existing ridge knots with 255 meaning full weight. West to
east across signed x=8192..13824 by four, then y=-9728..-3842 by two.
"""
import argparse
import hashlib
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
import mead
from registration import UTM, cache_array, lon_lat, read_array, regular, require, staged

BLUE = {
    ("PA", 10): "dc88f6f1301320cacf689ca4ad54a0271fa434b4dc92d6c6ab9f156a72e4d295",
    ("PA", 15): "469f7b78aed5ab5febb192b2db5a662794cec1a432dea1da1d99c13803dc270c",
    ("PA", 22): "9736b0554666cf7b833ebe3f905603f8007e4f54d3a1723dee370e4d8b454435",
    ("PA", 25): "441adabc6b7d80a4a063b412cc5b1bfba74cb34c36311a14d537709964ea4494",
    ("PV", 10): "5e6d53230cf93493c6c53b2647293c55643162558221b4b65d5262a85309f1c3",
    ("PV", 15): "e0fbb7444a067f93505758406d7b0e95f0f111246841287c4ff3dd37a934bd5b",
    ("PV", 22): "9025c1d9d35c478ddc65030ff89f9ab3009b97eaeeb74d3fe4439af494b2b497",
    ("PV", 25): "a627b483ec347dd207ba15d6d4032906bc2f4e857fba05b78671e85970a3cbd6",
    ("QA", 10): "93726f58731fc2f9677346510f7f9e69dede85d2048ccafcddb5fbc7fe5e5c03",
    ("QA", 15): "3ad1ce2283a3b6e2d940e06d539cc41fa4fc2ef20a7a8cbed144853d58a84646",
    ("QA", 22): "1eedf9aad4b398d758adb05d0c79c8df385c4e7d67cb34a149f5342b7fdca105",
    ("QA", 25): "b29318569db704a8599ce3ac3717c0e1967101b683427bc58d003d3c221fb423",
}
DAYS = tuple(mead.DATES)
SHAPE = (mead.STOP - mead.ROW, mead.RELIEF[1] - mead.COL - 1)
EDITION = "41b5536dca371fca9d4cdd3c8061bcf2f130c10caea44cf1a888e29cb8ab6316"


def blue(root, fetch=False):
    result = {}
    for (code, day), digest in BLUE.items():
        path = root / f"{code}-blue-{day}.npy"
        box = mead.WINDOWS[code]
        size = mead.sentinel.dimensions(box)
        if fetch:
            cache_array(path, size, "<i2", digest, lambda: mead.collect(code, day, ["B02"], box)[0])
        else:
            result[code, day] = read_array(path, size, "<i2", digest)
    return result


def mid(profile, valid):
    # Input shape is (passes, bands, observations). At least two clear
    # dates needed by each caller. Do not promote single sun glints.
    stack = np.sort(np.where(valid[:, None], profile, 30000), axis=0)
    n = np.maximum(1, np.sum(valid, axis=0))
    i = np.arange(len(n))
    return .5 * (stack[(n-1)//2, :, i] + stack[n//2, :, i]).astype('f4')


def spectrum(z, wet):
    # SCL, red, green, blue and near infrared in 1/10000 reflectance.
    # Contrast to red and NIR is much more repeatable across dates
    # than brightness. A 10 m footprint can contain boats or land.
    scl, red, green, blue, nir = z.transpose(1, 0, 2)
    observed = (z[:, 1:].min(axis=1) > -1000) & (z[:, 1:].max(axis=1) < 10000)
    clear = observed & (scl >= 4) & (scl <= 6)
    water = clear & wet & (nir < 165) & (red < 330)
    land = clear & ~wet & (nir > 525) & (green > 280) & (red > 400) & (blue > 120)
    bands = mid(z[:, 1:], water | land)
    bands[(water | land).sum(axis=0) < 2] = 0
    return bands


def stack(cut, wet, eligible, source, b02):
    bands = np.zeros((4, *wet.shape), 'f4')
    for row0 in range(0, len(cut), 64):
        i, j = np.nonzero(eligible[row0:row0+64])
        if not len(i):
            continue
        i += row0
        e, n = UTM.transform(*lon_lat(8192 + 4*j, -9728 + 2*i))
        for code, (west, south, east, north) in mead.WINDOWS.items():
            idx = (e >= west) & (e < east) & (n > south) & (n <= north)
            if not idx.any():
                continue
            r = ((north - n[idx]) // 10).astype('i4')
            c = ((e[idx] - west) // 10).astype('i4')
            x, y = i[idx], j[idx]
            z = np.empty((4, 5, len(r)), 'i4')
            for k, day in enumerate(DAYS):
                t = source[code, day][:4, r, c]
                z[k] = t[0], t[3], t[2], b02[code, day][r, c], t[1]
            bands[:, x, y] = spectrum(z, wet[x, y]).T
    return bands


def ramp(q):
    t = np.clip(q, 0, 1)
    return t*t*(3-2*t)


def blend(z, usable, sigma, default):
    # Never bleed a dry sample into a wet one. Extend only smoothly
    # varying water colour under piers and along mixed shore pixels.
    blur = lambda q: gaussian_filter(q, (sigma / 7.4, sigma / 10.38), mode='nearest')
    w = blur(usable.astype('f4'))
    return np.where(w > .03, blur(z * usable) / np.maximum(.03, w), default)


def pack(out, hit, r, g, b, strength):
    for index, val in enumerate((b, g, r, strength)):
        out[..., index][hit] = np.rint(np.clip(val[hit], 0, 255)).astype('u1')


def reservoir(out, wet, bank, bands, weight):
    r, g, b, nir = bands
    usable = wet & (np.any(bands != 0, axis=0))
    green = blend(g - nir, usable, 30, 116)
    blue = blend(b - r, usable, 38, 60)
    sediment = ramp((green - 82) / 220)
    depth_colour = ramp((blue + 8) / 180)
    # The distance to a dry sample is a proxy for a pale bottom. Use
    # a short continuous rolloff. This is not a measured depth field.
    shallow = np.exp(-bank/(17 + 22*sediment)) * (.48 + .52*sediment)
    tint = blend(r - nir, usable, 45, 10)
    pack(out, wet, 14 + 23*sediment + 52*shallow + np.clip(tint*.08, -4, 4),
         49 + 35*sediment + 8*depth_colour + 65*shallow,
         79 + 17*sediment + 22*depth_colour + 18*shallow, 255*weight)


def mineral(out, kind, dz, bank, bands, weight):
    r, g, b, nir = bands
    # Low-slope nonvegetated surfaces only. Preserve seasonal plants,
    # omit cloud shadows, and avoid acquiring a fixed directional cast.
    dry = ((kind == 5) | (kind == 1) | (kind == 2)) & (r > 400)
    bare = 1-ramp(((nir-r)/np.maximum(nir+r, 5) - .075) / .15)
    slope = 1-ramp((dz - .035)/.14)
    eligible = dry & (slope > 0) & (bare > 0)
    # Restrict value variation to broad returns, with individual
    # mineral hues carried by ratios independent of overall brightness.
    level = blend(.42*r+.46*g+.12*b, eligible & (dz < .10), 18, 1700)
    value = np.clip(np.sqrt(np.maximum(level, 0))*3.75 + 34, 126, 238)
    iron = np.clip((r-g)/np.maximum(g, 5), -.05, .48)
    sand = np.clip((g-b)/np.maximum(g, 5), -.06, .42)
    confidence = (1-ramp((bank-300)/650)) * slope * bare
    pack(out, eligible & (confidence > 0), value*(1.02+.53*iron),
         value*(1.005-.08*iron), value*(.99-.67*sand), 218*weight*confidence)


def material(cut, change, source, b02):
    cut = cut[:, :-1]
    cls = ((cut >> 16) & 15).astype('u1')
    cls[change[:, :-1] != 0] = 5
    # Match the additional steep shoulder controls in meadshore.blood.
    for i in (26428395, 26436589, 26436590, 26444783, 26444784, 26444785,
              26452979, 26452980, 26461174, 26461175, 26469369, 26477563,
              26477564, 26485759, 26493954, 26559512):
        r, c = divmod(i, mead.RELIEF[1])
        p = r - mead.ROW, c - mead.COL
        require(cls[p] == 7 and (cut[p] & 65535) >= 3500, "Changed access road")
        cls[p] = 5
    wet = cls == 7
    z = (cut & 65535).astype('f4') / 10
    slope = np.hypot(*np.gradient(z, 7.4, 10.38))
    water = distance_transform_edt(wet, sampling=(7.4, 10.38)).astype('f4')
    bank = distance_transform_edt(~wet, sampling=(7.4, 10.38)).astype('f4')
    keep = (z < 470) & (bank < 950)
    bands = stack(cut, wet, keep, source, b02)
    out = np.zeros((*SHAPE, 4), 'u1')
    # The eastern edge coincides with the last visible grid column.
    y, x = np.ogrid[:SHAPE[0], :SHAPE[1]]
    weight = ramp(np.minimum(np.minimum(y, len(cut)-1-y)/48, x/36).astype('f4')) * (1-ramp((z-435)/35))
    reservoir(out, wet, water, bands, weight)
    mineral(out, cls, slope, bank, bands, weight)
    out[out[..., 3] == 0] = 0
    print("Wet and dry knots", *(np.count_nonzero((out[..., 3] != 0) & goal)
                                 for goal in [wet, ~wet]), flush=True)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest='action', required=True)
    cmd.add_parser('fetch').add_argument('root', type=Path)
    job = cmd.add_parser('build')
    for key in ('root', 'survey', 'mask', 'output'):
        job.add_argument(key, type=Path)
    args = parser.parse_args()
    if args.action == "fetch":
        blue(args.root, True)
        return
    regular(args.mask, 461204)
    payload = args.mask.read_bytes()
    require(hashlib.sha256(payload).hexdigest() == mead.MASK_SHA, "Unexpected shoreline")
    cut = mead.survey(args.survey)
    out = material(cut, mead.decode(cut, payload), mead.measurements(args.root), blue(args.root))
    digest = hashlib.sha256(out).hexdigest()
    print("mead-colour", out.nbytes, digest)
    require(digest == EDITION, "Unexpected material survey")
    with staged(args.output) as target:
        target.write_bytes(out.tobytes())


if __name__ == '__main__':
    main()
