"""Regression checks and optional single-sheet benchmark, with no output files.

Run with the survey Python environment and worktree on PYTHONPATH:
    python -B test_spectrum.py
    python -B test_spectrum.py --bench /path/to/inputs Buffalo SpanishWest

The original sampler and optimized sampler use identical decoded inputs.
"""

import sys
import unittest

import numpy as np

if __package__:
    from . import spectrum as sp
else:
    import spectrum as sp


def reference(rgb, nir, east, north, dx, dy, x0, y0, step):
    """Original receiver-major algorithm, including byte to signed promotion."""
    h, w = nir.shape
    out = np.zeros((len(east), 9), "u1")
    for k in range(0, len(east), 16384):
        q = slice(k, k + 16384)
        i = np.floor((east[q, None] + dx - x0) / step).astype("i4").clip(0, w - 1)
        j = np.floor(h - (north[q, None] + dy - y0) / step).astype("i4").clip(0, h - 1)
        cc = np.concatenate((rgb[j, i], nir[j, i, None]), axis=2)
        r, g, b, f = np.moveaxis(cc.astype("i2"), 2, 0)
        clear = (f > 21) & (r + g + b > 151)
        green = (f - r) * 100 > 24 * (f + r)
        pool = (b > r + 25) & (g > r + 19) & (f < g - 11) & (b > 80)
        solid = clear & ~green & ~pool
        neutral = (abs(r - g) < 18) & (abs(g - b) < 19) & (abs(r - b) < 22)
        out[q, :4] = np.partition(cc, 4, axis=1)[:, 4]
        out[q, 4:] = np.column_stack(
            [
                m.sum(1)
                for m in (
                    green & clear,
                    pool,
                    solid & neutral,
                    solid & (r > b + 24) & (r > g + 4),
                    clear,
                )
            ]
        )
    return out.astype("i2").T


class SpectrumTests(unittest.TestCase):
    def same(self, args, batches):
        expected = reference(*args)
        for batch in batches:
            actual = sp.sample(*args, batch=batch)
            self.assertEqual(actual.dtype, np.dtype("i2"))
            self.assertEqual(actual.strides, expected.strides)
            np.testing.assert_array_equal(actual, expected)

    def test_median_all_binary_orders(self):
        # A min/max network commutes with every monotone threshold, so these
        # 512 cases also cover every ordering (including ties) of byte inputs.
        bits = ((np.arange(512) >> np.arange(9)[:, None]) & 1).astype("u1")
        np.testing.assert_array_equal(sp._median9(bits), bits.sum(0) >= 5)

    def test_edges_and_tails(self):
        rng = np.random.default_rng(720)
        pixels = rng.integers(0, 256, (17, 23, 4), dtype="u1")
        dx, dy = rng.uniform(-1.7, 1.7, (2, 9))
        dx[4] = dy[4] = 0
        for step in (0.6, 1.0, 1.25):
            x0, y0 = 656820, 3996770

            def edges(origin, length, step=step):
                line = origin + np.arange(-2, length + 3) * step
                return np.concatenate(
                    (np.nextafter(line, -np.inf), line, np.nextafter(line, np.inf))
                )

            x, y = np.meshgrid(edges(x0, 23), edges(y0, 17))
            for n in (0, 1, x.size):
                args = (
                    pixels[::-1, :, :3],
                    pixels[::-1, :, 3],
                    x.ravel()[:n],
                    y.ravel()[:n],
                    dx,
                    dy,
                    x0,
                    y0,
                    step,
                )
                self.same(args, (79, 16384))

    def test_strict_cutoffs(self):
        # Include NDVI equality (red 57, NIR 93), brightness, pool, neutral
        # and warm cutoffs, the two byte extremes and one-step neighbours.
        centers = np.array(
            [
                [57, 62, 65, 93],
                [50, 50, 51, 21],
                [50, 50, 51, 35],
                [55, 75, 81, 63],
                [54, 74, 80, 53],
                [54, 73, 81, 53],
                [98, 80, 92, 64],
                [94, 81, 100, 71],
                [103, 95, 81, 70],
                [101, 97, 76, 64],
                [101, 96, 77, 60],
                [0] * 4,
                [255] * 4,
            ]
        )
        offsets = np.indices((3,) * 4).reshape(4, -1).T - 1
        cc = np.clip(centers[:, None] + offsets, 0, 255).astype("u1").reshape(1, -1, 4)
        n = cc.shape[1]
        args = (
            cc[:, :, :3],
            cc[:, :, 3],
            np.arange(n) + 0.5,
            np.full(n, 0.5),
            np.zeros(9),
            np.zeros(9),
            0,
            0,
            1,
        )
        self.same(args, (1, 128, 16384))

    def test_multiple_batches(self):
        rng = np.random.default_rng(123)
        rgb = rng.integers(0, 256, (64, 96, 3), dtype="u1")
        nir = rng.integers(0, 256, (64, 96), dtype="u1")
        args = (
            rgb,
            nir,
            rng.uniform(-3, 99, 32769),
            rng.uniform(-2, 65, 32769),
            *rng.uniform(-2, 2, (2, 9)),
            0,
            0,
            1.0,
        )
        self.same(args, (8192, 16384))
        with self.assertRaises(ValueError):
            sp.sample(*args, batch=0)
        with self.assertRaises(ValueError):
            sp.sample(rgb, nir[1:], *args[2:])


def benchmark(root, names):
    import gc
    import json
    import time
    from pathlib import Path
    from statistics import median

    from PIL import Image

    from tools.terrain.premises import districtsurvey as ds

    specs = json.loads(Path(ds.__file__).with_name("westblocks.txt").read_text())

    def compare(title, old, new):
        times = [[], []]
        for repeat in range(3):
            results = [None, None]
            for k in (0, 1) if repeat % 2 == 0 else (1, 0):
                start = time.process_time()
                results[k] = (old, new)[k]()
                times[k].append(time.process_time() - start)
            a, b = results
            if a.dtype != b.dtype or a.strides != b.strides or not np.array_equal(a, b):
                raise AssertionError(f"{title} mismatch")
            del results, a, b
        t0, t1 = map(median, times)
        print(
            f"{title} exact, median CPU {t0:.4f}s -> {t1:.4f}s ({t0 / t1:.2f}x)",
            flush=True,
        )

    def one(name):
        geo = ds.Geometry(name, specs[name])
        print(f"{name} {len(geo.x)} receivers", flush=True)
        compare(
            "checked PNG to result",
            lambda: sp.spectrum(geo, root, sampler=reference),
            lambda: geo.spectrum(root),
        )
        x0, y0, _, _, step = geo.spec["region"]
        cx, cy = np.mean(geo.x), np.mean(geo.y)
        v, u = np.mgrid[-1:2, -1:2].reshape(2, 9) / 3
        e, n = ds.utm(cx, cy)
        du, dv = ds.utm(cx + u, cy + v)

        def read(band):
            path = ds.checked(root / f"{name}-{band}.png", geo.spec[band])
            with Image.open(path) as src:
                return np.asarray(src)

        args = (read("rgb"), read("nir"), geo.e, geo.n, du - e, dv - n, x0, y0, step)
        compare("numeric only", lambda: reference(*args), lambda: sp.sample(*args))

    root = Path(root)
    for name in names or ("Buffalo", "SpanishWest"):
        one(name)
        gc.collect()
    # Linux ru_maxrss can include the previous executable's peak across exec.
    # VmHWM is for this process image, including imports and both algorithms.
    if sys.platform.startswith("linux") and Path("/proc/self/status").is_file():
        lines = Path("/proc/self/status").read_text().splitlines()
        peak = next(int(row.split()[1]) for row in lines if row.startswith("VmHWM:"))
        print(f"peak RSS {peak / 1024:.1f} MiB")
    elif sys.platform == "darwin":
        import resource

        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(f"peak RSS {peak / 1048576:.1f} MiB")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--bench"] and len(sys.argv) >= 3:
        benchmark(sys.argv[2], sys.argv[3:])
    else:
        unittest.main()
