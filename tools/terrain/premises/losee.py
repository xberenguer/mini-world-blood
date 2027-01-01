"""Craig Road and Losee Road freight yards, native rim material pass.

Survey coordinates are column and row on the registered 0.90 m Craig panel,
UTM 11N from (667577,4013344), increasing east and south. USDA NAIP 2024,
© OpenStreetMap contributors (ODbL), Overture Buildings 2026-12-16.
The parked boxes record a dated arrangement of visible tops, never live
positions, fleet identities, inferred cabs or extra shadow casters.
"""

from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image, ImageDraw
from scipy import ndimage as nd

from ..south_district.grid import utm
from . import districtsurvey as ds
from .districts import grain
from .freight import _finish
from .layers import LEFT, NC, TOP, paint, tile

# Discrete material families. No photographic luminance or acquired shade.
VOID, TAR, WORN, CONCRETE, LIGHT, PAD, BOX, SOIL, OXIDE, BLUE, OCHRE = range(11)
PALETTE = np.array(
    [
        (0, 0, 0),
        (85, 92, 94),
        (114, 123, 123),
        (168, 175, 170),
        (196, 204, 199),
        (209, 202, 183),
        (238, 237, 224),
        (175, 154, 128),
        (174, 102, 80),
        (79, 112, 137),
        (207, 163, 88),
    ],
    dtype="i2",
)


def _courts(draw):
    """Measured edges, including returns at plantings, wall offsets and islands."""

    def area(material, *xy):
        draw.polygon(xy, fill=material)

    # 691142681 / 144182772. Ten separate pads at the Craig service court.
    # The earlier freight trace uses local metres with the 0.031 wall skew.
    def slab(e0, e1, n0, n1):
        pts = [
            (round((1423 + e - 0.031 * n) / 0.9), round((1344 - n) / 0.9))
            for e, n in ((e0, n0), (e0, n1), (e1, n1), (e1, n0))
        ]
        draw.polygon(pts, fill=PAD)

    area(TAR, (1937, 1388), (1992, 1386), (1998, 1537), (1943, 1527))
    for lo, hi in ((-16, -8), (7, 14), (30, 37), (51, 58), (74, 80)):
        slab(324, 336, lo, hi)
    for lo, hi in ((-32, -19), (-6, 7), (21, 34), (48, 61), (75, 88)):
        slab(356, 367, lo, hi)
    # West-facing frontage paving and retail forecourt, way 691142680.
    area(TAR, (1866, 1386), (1895, 1386), (1897, 1522), (1874, 1522), (1866, 1516))
    area(
        WORN,
        (1918, 1309),
        (2013, 1307),
        (2017, 1318),
        (2058, 1317),
        (2058, 1335),
        (1929, 1338),
        (1929, 1359),
        (1919, 1358),
    )
    area(TAR, (1928, 1370), (2058, 1366), (2062, 1383), (1928, 1386))
    area(TAR, (2045, 1386), (2060, 1386), (2064, 1533), (2050, 1534))
    # The east court is lighter, with two long slab strips and a worn spine.
    area(CONCRETE, (2150, 1365), (2201, 1364), (2205, 1530), (2155, 1533))
    area(WORN, (2170, 1366), (2180, 1366), (2186, 1533), (2177, 1533))
    slab(517, 526, -30, 92)
    slab(544, 556, -31, 88)
    area(LIGHT, (2074, 1344), (2274, 1340), (2276, 1354), (2075, 1360))
    area(CONCRETE, (2076, 1535), (2268, 1530), (2267, 1544), (2077, 1548))

    # Short shed and the large trapezoidal court south of those buildings.
    area(WORN, (2028, 1554), (2265, 1555), (2277, 1568), (2144, 1715), (2028, 1717))
    area(TAR, (2029, 1570), (2169, 1570), (2170, 1662), (2135, 1714), (2031, 1715))
    area(WORN, (1888, 1578), (2021, 1578), (2021, 1630), (1888, 1632))
    # Diagonal rail-side sheds, JLG 691142685 and its neighbor 691142686.
    area(
        TAR,
        (2176, 1720),
        (2218, 1664),
        (2291, 1710),
        (2291, 1746),
        (2201, 1701),
        (2187, 1726),
    )
    area(TAR, (2051, 1933), (2163, 1734), (2194, 1752), (2086, 1950))
    area(PAD, (2071, 1940), (2184, 1743), (2197, 1751), (2084, 1948))
    area(TAR, (1907, 2203), (2006, 2020), (2040, 2037), (1938, 2220))
    area(PAD, (1923, 2212), (2025, 2029), (2040, 2037), (1937, 2220))
    area(
        WORN,
        (1947, 1723),
        (2016, 1721),
        (2018, 1742),
        (2063, 1741),
        (2066, 1790),
        (1971, 1829),
        (1949, 1830),
    )
    area(
        SOIL,
        (1989, 1795),
        (2054, 1792),
        (2054, 1839),
        (2044, 1860),
        (1953, 1860),
        (1951, 1834),
        (1989, 1827),
    )
    area(CONCRETE, (1996, 1781), (2038, 1780), (2038, 1790), (1996, 1791))
    area(CONCRETE, (1991, 1811), (2030, 1809), (2030, 1813), (1991, 1815))

    # Berg to Statz. Two opposing dock yards flank the centre parking band.
    area(CONCRETE, (2297, 512), (2669, 505), (2669, 612), (2305, 618))
    area(LIGHT, (2298, 550), (2665, 544), (2665, 568), (2300, 574))
    area(PAD, (2305, 513), (2665, 506), (2666, 522), (2305, 531))
    area(PAD, (2320, 599), (2596, 594), (2596, 609), (2320, 615))
    area(VOID, (2466, 587), (2523, 586), (2524, 610), (2467, 610))
    area(TAR, (2294, 415), (2661, 409), (2666, 423), (2294, 431))
    area(CONCRETE, (2325, 763), (2645, 757), (2646, 782), (2325, 787))
    # Distinct hardstand south of the two sheds. Keep the west parking
    # islands and service buildings out of the loading floor.
    area(
        TAR,
        (2388, 839),
        (2512, 836),
        (2515, 931),
        (2498, 933),
        (2499, 1032),
        (2431, 1034),
        (2431, 949),
        (2342, 949),
        (2342, 930),
        (2389, 929),
    )
    area(TAR, (2311, 984), (2429, 981), (2430, 1034), (2319, 1037))
    area(WORN, (2440, 855), (2492, 854), (2494, 935), (2442, 936))
    area(WORN, (2442, 954), (2493, 953), (2495, 1032), (2444, 1033))
    area(
        TAR,
        (2514, 836),
        (2626, 835),
        (2626, 866),
        (2596, 867),
        (2597, 924),
        (2540, 926),
        (2540, 1031),
        (2517, 1031),
    )

    # Parallel north-south sheds on either side of Lone Mountain Road.
    area(TAR, (2829, 110), (2892, 109), (2896, 334), (2836, 335))
    area(PAD, (2829, 110), (2844, 110), (2850, 332), (2835, 332))
    area(PAD, (2872, 110), (2888, 110), (2893, 331), (2877, 331))
    area(
        TAR,
        (2830, 428),
        (2926, 426),
        (2933, 737),
        (2854, 740),
        (2854, 775),
        (2841, 775),
    )
    area(PAD, (2831, 429), (2846, 429), (2856, 773), (2840, 773))
    area(PAD, (2914, 427), (2928, 427), (2935, 690), (2920, 690))
    area(WORN, (2863, 443), (2887, 442), (2891, 609), (2867, 609))
    # Diagonal yard at 1235105050. Stay on the yard side of the rail line.
    area(
        WORN,
        (2754, 980),
        (2867, 846),
        (2910, 843),
        (2799, 989),
        (2706, 1107),
        (2682, 1091),
        (2774, 995),
    )
    area(PAD, (2707, 1106), (2914, 851), (2927, 861), (2721, 1116))

    # West campus. Pale courts with separate cross-aisles and necks, including
    # the two opposing recesses of 1344408428 and 1344408427.
    area(
        LIGHT,
        (177, 1550),
        (578, 1543),
        (578, 1591),
        (525, 1593),
        (525, 1617),
        (541, 1622),
        (541, 1665),
        (171, 1671),
        (171, 1629),
        (180, 1629),
    )
    area(CONCRETE, (177, 1609), (523, 1603), (523, 1612), (177, 1618))
    area(CONCRETE, (171, 1651), (523, 1646), (523, 1664), (171, 1670))
    area(CONCRETE, (177, 1551), (577, 1544), (577, 1561), (177, 1568))
    area(LIGHT, (615, 1594), (763, 1590), (806, 1630), (806, 1650), (616, 1653))
    area(PAD, (618, 1635), (807, 1632), (807, 1650), (618, 1653))
    area(LIGHT, (223, 1793), (507, 1789), (507, 1848), (225, 1853))
    area(CONCRETE, (224, 1831), (503, 1826), (503, 1848), (225, 1853))
    area(
        LIGHT,
        (227, 1998),
        (503, 1993),
        (503, 2052),
        (551, 2051),
        (551, 2108),
        (198, 2115),
        (198, 2061),
        (227, 2061),
    )
    area(CONCRETE, (228, 2052), (549, 2049), (550, 2059), (228, 2062))
    area(CONCRETE, (199, 2096), (549, 2090), (550, 2109), (199, 2115))
    # Keep the narrow planting strips between these real parking rows.
    for lo, hi in ((591, 609), (618, 638), (646, 669), (678, 702)):
        area(TAR, (lo, 1807), (hi, 1807), (hi, 1917), (lo, 1917))
        area(TAR, (lo, 1931), (hi, 1931), (hi, 2070), (lo, 2070))

    # Southeast yards. Keep the north car park, southern vehicle storage,
    # recess at the middle door group and frontage islands distinct.
    area(TAR, (2650, 1990), (2665, 1970), (2914, 1969), (2922, 1999), (2651, 2005))
    area(PAD, (2654, 1990), (2759, 1988), (2759, 2005), (2654, 2006))
    area(PAD, (2771, 1988), (2859, 1986), (2859, 2002), (2771, 2004))
    area(TAR, (2658, 2117), (2906, 2111), (2907, 2149), (2669, 2153))
    area(PAD, (2660, 2117), (2697, 2116), (2698, 2135), (2660, 2136))
    area(PAD, (2716, 2116), (2778, 2114), (2779, 2132), (2717, 2134))
    area(PAD, (2808, 2113), (2883, 2111), (2884, 2129), (2808, 2131))
    area(TAR, (3030, 1916), (3088, 1915), (3093, 2134), (3037, 2136))
    area(PAD, (3030, 1916), (3046, 1916), (3053, 2110), (3036, 2111))
    area(PAD, (3070, 1965), (3088, 1964), (3093, 2133), (3075, 2133))
    area(TAR, (2844, 2201), (3116, 2196), (3119, 2221), (2845, 2227))
    area(TAR, (2784, 2234), (3123, 2228), (3125, 2272), (2785, 2278))
    area(PAD, (2857, 2258), (2961, 2256), (2961, 2274), (2857, 2277))
    area(PAD, (3015, 2255), (3115, 2254), (3115, 2271), (3015, 2273))
    area(TAR, (2788, 2442), (3159, 2433), (3159, 2476), (2790, 2482))
    area(PAD, (2825, 2440), (3109, 2434), (3109, 2454), (2825, 2460))
    # Roofs and enclosures apparent in the acquisition even where neither
    # mapped building layer fully outlines the site.
    area(
        VOID,
        (2116, 1579),
        (2143, 1578),
        (2144, 1606),
        (2159, 1607),
        (2159, 1633),
        (2145, 1633),
        (2145, 1672),
        (2118, 1672),
    )
    area(VOID, (2185, 1604), (2195, 1591), (2214, 1604), (2202, 1620))
    area(VOID, (2415, 864), (2423, 864), (2424, 921), (2415, 921))


# Station, depth origin, end, observed wall skew, exposed depth, in samples.
# Scan only along these visible N-S or E-W parked rows. Stations are neither
# stall counts nor a repeat interval. The two islands at Berg have a break.
NS = (
    (2296, 513, 2665, -0.018, 17),
    (2303, 554, 2659, -0.018, 17),
    (2319, 599, 2460, -0.018, 16),
    (2527, 595, 2594, -0.018, 16),
    (2327, 764, 2397, -0.018, 16),
    (2532, 760, 2645, -0.018, 16),
    (2335, 1020, 2431, -0.017, 16),
    (185, 1550, 579, -0.017, 17),
    (200, 1653, 508, -0.017, 16),
    (446, 1593, 525, -0.021, 14),
    (618, 1636, 808, -0.019, 16),
    (231, 1835, 495, -0.017, 16),
    (212, 2099, 549, -0.017, 17),
    (2650, 1990, 2759, -0.017, 16),
    (2656, 2118, 2893, -0.017, 16),
    (2900, 2259, 3123, -0.017, 17),
    (2823, 2440, 3111, -0.017, 17),
)
EW = (
    (868, 2449, 925, 0.015, 17),
    (868, 2469, 928, 0.015, 17),
    (952, 2451, 1034, 0.015, 17),
    (952, 2471, 1034, 0.015, 17),
    (838, 2517, 1031, 0.014, 17),
    (848, 2563, 927, 0.017, 17),
    (171, 2875, 207, 0.016, 16),
    (291, 2878, 331, 0.016, 16),
    (446, 2866, 483, 0.017, 17),
    (513, 2876, 576, 0.017, 17),
    (456, 2919, 513, 0.017, 15),
    (546, 2922, 581, 0.017, 15),
    (545, 2834, 599, 0.017, 16),
    (751, 2842, 779, 0.017, 15),
    (1968, 3073, 2136, 0.017, 15),
    (1586, 2101, 1664, 0.017, 15),
)


def _boxes(rgb, nir, plan):
    counts = {"survey_separated": 0, "survey_joined": 0}
    for data, ir, mask, rows in (
        (rgb, nir, plan, NS),
        (rgb.transpose(1, 0, 2), nir.T, plan.T, EW),
    ):
        for start, base, end, skew, depth in rows:
            t = np.arange(start - 2, end + 2)
            edge = base + np.rint((t - start) * skew).astype(int)
            d = edge[:, None] + np.arange(1, depth - 1)
            r, g, b = np.moveaxis(data[d, t[:, None]].astype("i2"), 2, 0)
            bright = (
                (g >= 199)
                & (r >= 190)
                & (b >= 163)
                & (abs(r - b) < 54)
                & (ir[d, t[:, None]] >= 154)
            )
            core = bright.mean(axis=1) >= 0.77
            light = np.median(g, axis=1)
            runs = np.flatnonzero(np.diff(np.r_[False, core, False])).reshape(-1, 2)
            for i, j in runs:
                # Require a drop on both sides, including a distinct break
                # from the slab. Never manufacture a gap in a merged return.
                if i < 2 or j > len(t) - 2 or not 2 <= j - i <= 24:
                    continue
                a, b = light[i - 2 : i].min(), light[j : j + 2].min()
                peak = light[i:j].mean()
                if peak - max(a, b) <= 16 or peak - min(a, b) <= 45:
                    continue
                if j - i > 4 and peak < 223:
                    continue
                v = t[i:j, None]
                u = edge[i:j, None] + np.arange(depth)
                if not mask[u, v].all():
                    continue
                mask[u, v] = BOX
                counts["survey_separated" if j - i <= 4 else "survey_joined"] += 1
    return counts


# Short coloured box rows west of JLG. These are individual centre lines
# from the (1930,1720) crop, with the open slots and changes in orientation
# left in place. Resolve broad colour families only from the top interiors.
COLOURED = (
    (36, 4, 36, 17),
    (40, 5, 40, 16),
    (52, 4, 52, 16),
    (76, 4, 76, 17),
    (19, 36, 30, 30),
    (20, 45, 25, 42),
    (21, 49, 32, 43),
    (21, 54, 32, 48),
    (21, 59, 32, 53),
    (21, 68, 32, 62),
    (21, 73, 32, 67),
    (21, 82, 32, 76),
    (21, 91, 32, 85),
    (21, 100, 32, 94),
    (21, 105, 32, 99),
    (22, 114, 33, 108),
    (55, 46, 61, 57),
    (61, 47, 66, 57),
    (64, 46, 70, 56),
    (69, 46, 75, 56),
    (74, 46, 80, 56),
    (77, 45, 83, 55),
    (82, 45, 88, 56),
    (86, 44, 92, 55),
    (91, 46, 97, 56),
    (95, 45, 101, 55),
    (101, 44, 107, 55),
    (105, 45, 111, 56),
    (109, 42, 115, 52),
    (51, 72, 57, 62),
    (56, 72, 62, 61),
    (61, 71, 67, 61),
    (65, 71, 71, 61),
    (111, 69, 116, 59),
    (58, 93, 64, 103),
    (63, 93, 69, 103),
    (71, 91, 77, 102),
    (79, 91, 85, 101),
    (56, 107, 62, 117),
    (60, 106, 66, 116),
    (65, 107, 71, 117),
    (74, 106, 80, 116),
    (78, 105, 84, 115),
    (87, 105, 93, 115),
    (95, 104, 101, 115),
)


# On the two rail-side diagonals only a few white tops have adequate
# length and a clean break from both neighbours. Endpoints in panel pixels.
ANGLE = (
    (2138, 1832, 2150, 1840),
    (2014, 2058, 2026, 2065),
    (1978, 2119, 1991, 2126),
    (1948, 2178, 1960, 2184),
    (2817, 904, 2832, 916),
    (2814, 910, 2828, 920),
    (2780, 946, 2794, 957),
)


def _colour_rows(rgb, nir, plan, lines, x0, y0, white_only=False):
    for u, v, s, t in lines:
        x = x0 + np.linspace(u, s, 17).round().astype(int)
        y = y0 + np.linspace(v, t, 17).round().astype(int)
        r, g, b = np.median(rgb[y, x], axis=0)
        if np.median(nir[y, x]) < 58:
            continue
        if white_only:
            bright = (rgb[y, x, 1] > 191) & (nir[y, x] > 150)
            if bright.sum() < 12 or not plan[y, x].all() or min(r, g, b) <= 190:
                continue
        if r > g + 19 and g > b + 33:
            material = OCHRE
        elif r > g + 22 and r > b + 22:
            material = OXIDE
        elif b > r + 18 and g > r + 6:
            material = BLUE
        elif min(r, g, b) > 190:
            material = BOX
        else:
            continue
        # One source tap each side of the measured axis, about 2.7 m.
        if abs(s - u) > abs(t - v):
            plan[y[:, None] + np.arange(-1, 2), x[:, None]] = material
        else:
            plan[y[:, None], x[:, None] + np.arange(-1, 2)] = material


def _sample(q, take, plan):
    # Subcell area integration at native projection. These are material IDs,
    # never image colours. Narrow bright tops keep their measured coverage.
    x0, y0, _, h, scale = q.spec["region"]
    a, b = np.mean(q.x), np.mean(q.y)
    e, n = utm(a, b)
    dv, du = np.mgrid[-2:3, -2:3].reshape(2, 25) / 5
    de, dn = utm(a + du, b + dv)
    out = np.empty((len(take), 25), "u1")
    for k in range(0, len(take), 8192):
        part = take[k : k + 8192]
        col = ((q.e[part, None] - x0 + (de - e)) / scale).astype("i4")
        row = (h - (q.n[part, None] - y0 + (dn - n)) / scale).astype("i4")
        out[k : k + len(part)] = plan[row, col]
    return out


def _ground(q, survey, plan, rgb, nir):
    ex, ny, _, h, scale = q.spec["region"]
    i = ((q.e - ex) / scale).astype("i4")
    j = (h - (q.n - ny) / scale).astype("i4")
    free = ~(q.road | q.aisle | q.reserved | q.building | (q.roof > 0))
    near = (
        nd.maximum_filter(plan, 7)[j.clip(0, h - 1), i.clip(0, plan.shape[1] - 1)]
        != VOID
    )
    take = np.flatnonzero(q.visible & free[q.take] & near)
    # Leave existing planted cells on the edges of the frontage and parking
    # rows. An NIR excess is a vegetation guard, never a source of colour.
    r = rgb[j[take], i[take], 0].astype("i2")
    ir = nir[j[take], i[take]].astype("i2")
    take = take[~((ir > 85) & (ir > 1.44 * r))]
    x, y = q.x[take], q.y[take]
    kind, _ = _finish(survey, x, y)
    take = take[(kind == 0) & (survey.rise(x, y) == 0)]
    taps = _sample(q, take, plan)
    count = (taps != VOID).sum(axis=1)
    keep = count >= 12
    x, y = q.x[take[keep]], q.y[take[keep]]
    mix = taps[keep]
    rgb = PALETTE[mix].sum(axis=1) / count[keep, None] + grain(x, y)[:, None] * 0.65
    strength = np.rint(241 * count[keep] / 25).astype(int)
    label = np.where((mix == BOX).sum(axis=1) >= 5, BOX, 0)
    label[(mix >= OXIDE).sum(axis=1) >= 5] = 10
    return x, y, rgb, strength, np.zeros_like(x), label


# Large, cool roof fields with independently resolved light marks. Leave
# the six earlier freight roofs, the bright white membranes and all walls.
SHEDS = (216288740, 144182771, 144182769, 691142685, 691142686, 691142688, 704722855)
FRONT = 691142680


def _roofs(q, root, survey, rgb, nir):
    footprints = [
        (ds.project(sh.Polygon(points)), way)
        for way, _, _, points in ds.read(root, "Craig-osm")
        if way in (*SHEDS, FRONT)
    ]
    if len(footprints) != len(SHEDS) + 1:
        raise ValueError("Incomplete Craig footprint control")
    ways = q.burn(footprints, "i4")
    eligible = (ways > 0) & q.building & (q.roof > 0) & ~(q.road | q.reserved | q.aisle)
    take = np.flatnonzero(eligible[q.take] & q.visible)
    x, y = q.x[take], q.y[take]
    h = survey.rise(x, y)
    dest = y - (h + 1) // 2
    kind, c = _finish(survey, x, dest)
    keep = (h > 0) & (h <= 12) & (kind == 3) & (c.mean(axis=1) > 140)
    take = take[keep]
    x, y, h, dest = x[keep], y[keep], h[keep], dest[keep]
    way = ways[q.take][take]
    front = way == FRONT
    ex, ny, _, height, scale = q.spec["region"]
    i = ((q.e[take] - ex) / scale).astype("i4")
    j = (height - (q.n[take] - ny) / scale).astype("i4")
    # Require an interior roof field in both bands. Only a small bright
    # component on a duller membrane measures a cap. No negative marks.
    tone = np.zeros(len(take), float)
    for w in SHEDS:
        m = way == w
        if not m.any():
            continue
        a, b = i[m].min() - 6, j[m].min() - 6
        clip = np.s_[b : j[m].max() + 7, a : i[m].max() + 7]
        g = rgb[clip][:, :, 1]
        ir = nir[clip]
        lab, _ = nd.label((g >= 228) & (ir >= 202))
        size = np.bincount(lab.ravel())
        peaks = (lab > 0) & (size[lab] >= 2) & (size[lab] <= 12)
        # Attenuate smaller highlights by area within a single native cell.
        tone[m] = nd.uniform_filter(peaks.astype("f"), size=3)[j[m] - b, i[m] - a]
    neutral = (rgb[j, i, 1] > 174) & (nir[j, i] > 145)
    inner = nd.minimum_filter(ways, size=3)[q.take][take] == way
    # Four measured turquoise sections on the retail frontage. No assumption
    # about the use of the adjoining warehouse offices, or unobserved signs.
    r, g, b = rgb[j, i].astype("i2").T
    trim = front & (g - r > 28) & (b - r > 22) & (nir[j, i] > 145)
    use = (~front & neutral & inner) | trim
    finish = np.array([188, 197, 192]) + np.minimum(1, tone * 2.6)[:, None] * [
        47,
        40,
        37,
    ]
    finish[trim] = [121, 185, 182]
    finish += grain(x, y)[:, None] * 0.55
    return (
        x[use],
        dest[use],
        finish[use],
        np.where(trim, 229, 207)[use],
        h[use],
        np.where(trim, 9, np.where(tone > 0, 8, 7))[use],
    )


def _roads(root, x, y):
    # Preserve the earlier freight registration's setback in true metres,
    # including driveways and parking aisles inside the surveyed compounds.
    reach = {
        "primary": 20,
        "secondary": 16,
        "tertiary": 14,
        "unclassified": 10,
        "residential": 10,
        "service": 7.5,
    }
    tree = sh.STRtree(sh.points(*utm(x, y)))
    hold = np.zeros(len(x), bool)
    for _, _, tags, pts in ds.read(root, "Craig-osm"):
        if not ("highway" in tags or "railway" in tags or "area:highway" in tags):
            continue
        if len(pts) < 2:
            continue
        geom = (
            sh.Polygon(pts)
            if "area:highway" in tags and len(pts) > 3 and pts[0] == pts[-1]
            else sh.LineString(pts)
        )
        hold[
            tree.query(
                geom, predicate="dwithin", distance=reach.get(tags.get("highway"), 6.5)
            )
        ] = True
    return hold


def _structures(survey, x, y):
    # BSN1 does not contain the separate VLT1 / VLB1 small building spans.
    # Inspect just the tiles at hand, including roofs lifted across a seam.
    root = Path(survey.rim.filename).parent
    index = 32 + 4 * (NC + 1)
    hold = np.zeros(len(x), bool)
    tiles = np.unique(np.r_[tile(x, y), tile(x, y + 16)])
    for name, magic in (("lots", b"VLT1"), ("mountain-infill", b"VLB1")):
        buf = np.memmap(root / (name + ".bin"), mode="r", dtype="u1")
        idx = buf[32:index].view("<u4")
        if bytes(buf[:4]) != magic or index + int(idx[-1]) * 8 != len(buf):
            raise ValueError(f"Unexpected {name} span format")
        for t in tiles:
            left = LEFT + int(t % 128) * 256
            top = TOP + int(t // 128) * 256
            hits = np.flatnonzero(
                (x >= left) & (x < left + 256) & (y >= top - 16) & (y < top + 256)
            )
            if not len(hits):
                continue
            spans = buf[index + 8 * int(idx[t]) : index + 8 * int(idx[t + 1])].reshape(
                -1, 8
            )
            cover = np.zeros((272, 256), bool)
            for u, v, w, _, rise in spans[:, :5].astype(int):
                cover[16 + v - (rise + 1) // 3 : 17 + v, u : u + w] = True
            hold[hits] |= cover[y[hits] - top + 16, x[hits] - left]
    return hold


def _claims(layer, keys, h, day):
    # VPR1 uses the last record. Replace only daylight material on the
    # same surface. Preserve prior signed roof work and independent lamps.
    order = keys.argsort()
    ordered = keys[order]
    claimed = np.zeros(len(keys), bool)
    hold = claimed.copy()
    if not len(keys):
        return claimed, hold
    for part in layer.parts[1]:
        k = part["key"]
        rows = part[(k >= ordered[0]) & (k <= ordered[-1])]
        slot = ordered.searchsorted(rows["key"])
        hit = ordered[slot] == rows["key"]
        at = order[slot[hit]]
        old = rows["night"][hit]
        claimed[at] = True
        same = (old >> 24) == h[at]
        paving = (old == 0x80000000) & (h[at] == 0)
        unchanged = same & (rows["day"][hit] == day[at])
        hold[at] = ((old & 0xFFFFFF) != 0) | ~(same | paving) | unchanged
    return claimed, hold


def add(layer, survey, root):
    """Run last on Craig, after freight and districts. No new night ink."""
    spec = ds.panels(root)["Craig"]
    if spec["region"] != [667577, 4010896, 3200, 2720, 0.9]:
        raise ValueError("Craig survey grid changed")
    q = ds.Geometry("Craig", spec)
    q.layout(root)
    with Image.open(ds.checked(root / "Craig-rgb.png", spec["rgb"])) as im:
        rgb = np.asarray(im)
    with Image.open(ds.checked(root / "Craig-nir.png", spec["nir"])) as im:
        nir = np.asarray(im)
    scene = Image.new("L", (3200, 2720))
    _courts(ImageDraw.Draw(scene))
    plan = np.array(scene)
    stats = _boxes(rgb, nir, plan)
    _colour_rows(rgb, nir, plan, COLOURED, 1930, 1720)
    _colour_rows(rgb, nir, plan, ANGLE, 0, 0, white_only=True)
    ground = _ground(q, survey, plan, rgb, nir)
    roofs = _roofs(q, root, survey, rgb, nir)
    x, y, c, alpha, h, label = (
        np.concatenate(pair) for pair in zip(ground, roofs, strict=True)
    )
    key = tile(x, y) * 65536 + (y % 256) * 256 + x % 256
    # Solar height steps may project to the same address. Retain only one
    # material at the highest measured rise.
    order = np.argsort(-h, kind="stable")
    _, first = np.unique(key[order], return_index=True)
    at = order[first]
    color = paint(c)
    day = color[at] | (alpha[at].astype("u4") << 24)
    claimed, hold = _claims(layer, key[at], h[at], day)
    access = _roads(root, x[at], y[at])
    buildings = _structures(survey, x[at], y[at])
    hold |= access | buildings
    use = at[~hold]
    stats.update(
        painted=layer.add(x[use], y[use], color[use], 0, alpha[use], h[use]),
        new=int((~claimed & ~hold).sum()),
        refined=int((claimed & ~hold).sum()),
        road_guard=int(access.sum()),
        span_guard=int(buildings.sum()),
        protected=int(hold.sum()),
        ground=int((h[use] == 0).sum()),
        roofs=int((h[use] > 0).sum()),
        top_cells=int((label[use] == BOX).sum()),
        roof_marks=int((label[use] == 8).sum()),
        front=int((label[use] == 9).sum()),
        coloured=int((label[use] == 10).sum()),
    )
    return stats
