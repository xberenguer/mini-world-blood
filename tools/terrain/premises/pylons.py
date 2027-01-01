"""Two individually measured Clark B22 signs at their real scale.

Project the material in metric space. A sub-glyph logo can contribute
a warm edge. It never becomes an overlaid icon or floating label.
"""

import numpy as np

from ..south_district.grid import world


def post(layer, east, north, dx, dy, span, top, base, kind):
    x, y = world(east, north)
    ax, ay = world(east + dx, north + dy)
    a, b = ax - x, ay - y
    u, v = np.meshgrid(
        np.arange(round(x) - 6, round(x) + 7), np.arange(round(y) - 10, round(y) + 2)
    )
    u, v = u.ravel(), v.ravel()
    day = np.zeros((len(u), 3))
    night = day.copy()
    count = np.zeros(len(u))
    for i in (np.arange(12) + 0.5) / 12 - 0.5:
        d = (u + i - x) / a
        for j in (np.arange(12) + 0.5) / 12 - 0.5:
            z = (y + d * b - v - j) / 0.275
            if kind == "arrow":
                pier = (abs(d) < 1) & (z < base)
                box = (abs(d) < 6.65) & (z >= base) & (z < 21.1)
                line = 21.7 + (d + 8.6) * 0.21
                gold = (
                    ((d > -7) & (d < 6.9) & (abs(z - line) < 0.88))
                    | ((d < -4.85) & (abs(z - 21.95) < 0.57 * (d + 8.7)))
                    | ((d > 5.6) & (d < 7.4) & (z > 21.1))
                )
                mark = (
                    box
                    & (abs(d) < 5.55)
                    & ((abs(z - 17) < 0.44) | (abs(z - 19) < 0.44))
                )
            elif kind == "arches":
                pier = (abs(abs(d) - 1.6) < 0.36) & (z < base)
                box = (abs(d) < 2) & (z >= base) & (z < 7.7)
                gold = (
                    (abs(d) < 1.95)
                    & (z >= 7.7)
                    & (z <= 10.5 - 1.27 * (abs(d) - 0.97) ** 2)
                )
                mark = box & (z < 6.55)
            else:
                pier = abs(d) < span / 2
                box = np.zeros(len(u), bool)
                gold = abs(z - (top - 3.1 * (d / (span / 2)) ** 2)) < 0.53
                mark = box
                pier &= False
            active = (box | pier | gold) & (abs(d) < span / 2) & (z >= 0) & (z <= top)
            c = np.tile([201, 190, 165], (len(u), 1))
            c[box] = [175, 53, 44]
            c[mark] = [205, 191, 159]
            c[gold] = [233, 177, 48]
            low = c * [0.24, 0.25, 0.28]
            low[box] = [110, 38, 35]
            low[mark] = [128, 110, 86]
            low[gold] = [170, 122, 31]
            day[active] += c[active]
            night[active] += low[active]
            count += active
    from .layers import paint

    scale = np.maximum(1, count[:, None])
    return layer.add(
        u,
        v,
        paint(day / scale),
        paint(night / scale),
        np.rint(count * 243 / 144).astype(int),
        round(top * 0.55),
    )


def install(layer):
    return [
        post(layer, 663678, 3996725.4, 0.976, 0.219, 17.3, 25.7, 15, "arrow"),
        post(layer, 665958.1, 4001476.7, 0.184, -0.983, 4.1, 10.5, 1.7, "arches"),
        *[
            post(layer, e, n, 0.41, 0.91, 15.5, 8.1, 5, "wing")
            for e, n in [(665976.5, 4001496.7), (665994.7, 4001488.3)]
        ],
    ]
