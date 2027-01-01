"""Tropicana Marketplace, 6130 W Tropicana at Jones. One shared retail roof.

© OpenStreetMap contributors (ODbL), 26 Dec 2026. USDA NAIP 126220, 16 May
2024, with the 12 Sep 2025 overhead notes. Smith's 351 is the central
tenant. Preserve the independent wings, outparcels and southeast fuel court.
"""

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from ..south_district.grid import utm
from .layers import Layer, Survey, paint, project

PINS = {
    "osm.jsonl.gz": "21abfcd454e12c67032c840feee530cdd65c49034fc5c0a15784ad425a07ba37",
    "rgb.png": "54cb7d7891c3f5617a9319652c2e2a7e8761af128488c60d7f5f2ea2e52a6ccd",
    "nir.png": "b06b0a491892caf1eb1647de501424ab8eb018cd2db29af4ce77febee54c6621",
}
NIGHT = "8f2a0ab9882d278b2d7d1e507d9ad50bd00513f0a5e9ebbd7edf84749a3a429c"
MARKET = 1162174271
LOT = 847804470
RISE = 5


def _site(root):
    files = {key: root / ("ElCamino11-" + key) for key in PINS}
    for key, path in files.items():
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != PINS[key]:
                raise ValueError(f"Unregistered Tropicana Marketplace survey {key}")
    buildings, aisles, drives, outside = {}, [], [], []
    clip = sh.box(659477, 3996460, 659790, 3996770)
    with gzip.open(files["osm.jsonl.gz"], "rt") as stream:
        for way, _, tags, points in map(json.loads, stream):
            if way in (MARKET, LOT):
                buildings[way] = sh.Polygon(points)
            if "highway" not in tags:
                continue
            line = sh.LineString(points)
            if not clip.intersects(line):
                continue
            # Only the centre's own service network gets the measured asphalt.
            if 573691483 <= way <= 573691503 or way == 615452512:
                (aisles if tags.get("service") == "parking_aisle" else drives).append(
                    line
                )
            else:
                width = {"primary": 10.5, "footway": 2.1}.get(tags["highway"], 4.8)
                outside.append(line.buffer(width))
    shell, lot = buildings[MARKET], buildings[LOT]
    if not lot.covers(shell) or len(aisles) != 6 or len(drives) != 16:
        raise ValueError("Changed Tropicana Marketplace parcel or circulation")
    roads = [
        project(sh.union_all(lines).buffer(radius))
        for lines, radius in ((aisles, 2.85), (drives, 3.65))
    ]
    return shell, project(lot), project(sh.union_all(outside)), roads, files


def _night(survey, x, y):
    # The entire property is on the MWLE south belt. Absolute daylight
    # materials avoid stacking large signed corrections in a wide cell.
    # Return each receiver's own unexposed lamp sample, never a new light.
    path = Path(survey.sun.filename).with_name("valley.bin")
    band = 1536 * 3200
    raw = np.memmap(
        path,
        mode="r",
        dtype="u1",
        offset=32 + 3 * (band + 5760 * 1664),
        shape=(band + 5760 * 1664, 3),
    )
    rgb = raw[band + (y - 1536) * 5760 + x + 867, ::-1]
    if hashlib.sha256(rgb.tobytes()).hexdigest() != NIGHT:
        raise ValueError("Changed Tropicana Marketplace night registration")
    return paint(rgb)


def _axis(east, north):
    # Orthogonal frontage and aisle axes, in local metres relative to
    # 659000 E, 3996000 N. The broad frontage is about 0.024 north per east.
    return east + 0.024 * (north - 600), north - 0.024 * (east - 640)


def _local(x, y):
    e, n = utm(x, y)
    return _axis(e - 659000, n - 3996000)


def _groups(mask, u, v, minimum, maximum):
    labels, _ = nd.label(mask, np.ones((3, 3)))
    result = []
    for i, box in enumerate(nd.find_objects(labels), 1):
        use = labels[box] == i
        if use.sum() < minimum or max(use.shape) > maximum:
            continue
        result.append(
            (
                u[box][use].mean(),
                v[box][use].mean(),
                0.6 * use.shape[1],
                0.6 * use.shape[0],
            )
        )
    if not result:
        raise ValueError("Missing Tropicana Marketplace detail")
    return np.asarray(result)


def _measure(shell, files):
    # Crop on the locked 60 cm UTM 11N grid. Retain locations and sizes
    # only. Exclude the perimeter, long edges and any directional shading.
    def crop(key):
        with Image.open(files[key]) as image:
            return np.asarray(image.crop((760, 350, 1220, 800)), dtype=float)

    rgb, ir = crop("rgb.png"), crop("nir.png")
    j, i = np.indices(ir.shape)
    e, n = 496 + 0.6 * (i + 0.5), 756 - 0.6 * (j + 0.5)
    u, v = _axis(e, n)
    interior = sh.contains_xy(shell.buffer(-3), 659000 + e, 3996000 + n)
    red = rgb[:, :, 0]
    metal = interior & (rgb.mean(axis=2) < 233) & (ir < 227) & (red - rgb[:, :, 1] < 32)
    equipment = _groups(metal, u, v, 5, 14)
    # Only confirmed vegetation in the landscaped breaks and edge beds.
    plants = (ir > 80) & ((ir - red) > 0.20 * (ir + red + 1)) & ~interior
    return equipment, _groups(plants, u, v, 10, 28)


def _nearest(points, u, v):
    _, at = cKDTree(points[:, :2]).query(np.column_stack((u, v)))
    a, b, width, depth = points[at].T
    return np.abs(u - a), np.abs(v - b), width, depth


def _box(u, v, left, bottom, right, top):
    return (u >= left) & (u <= right) & (v >= bottom) & (v <= top)


def _roof(u, v, edge, gear):
    # The western zigzag, central span and east leg terminate at real steps.
    centre = (u >= 606) & (u <= 700)
    daylight = np.full((len(u), 3), [215.0, 207.0, 189.0])
    daylight[u > 700] = [222, 218, 206]
    daylight[centre] = [234, 228, 211]
    daylight[centre & (v >= 697)] = [219, 213, 199]
    # Low-amplitude transverse lines only on the central span. Both measured
    # bands have a 2.88 m peak here. Neither wing has the same spacing.
    seam = centre & (v > 632) & (v < 692)
    daylight[seam] += 5 * np.cos((v[seam, None] - 661.34) * np.pi * 2 / 2.885)
    daylight[edge] = [185, 178, 160]
    joint = ((abs(u - 606.1) < 0.85) & (v < 655)) | (
        (abs(u - 700.1) < 0.85) & (v < 656)
    )
    daylight[joint] = [150, 145, 132]

    # The large mechanical group and its L-shaped return sit off-centre
    # at the back. The smaller ranks follow individual two-band detections.
    bank = _box(u, v, 635, 678, 651, 684)
    elbow = _box(u, v, 634, 685, 635.5, 693) | _box(u, v, 634, 691.6, 655, 693)
    daylight[elbow] = [160, 157, 141]
    daylight[bank] = [172, 170, 153]
    daylight[_box(u, v, 645.3, 679, 649.2, 684)] = [104, 107, 102]
    dx, dy, w, h = _nearest(gear, u, v)
    footprint = np.maximum(
        dx / np.clip(w * 0.54, 1.2, 3.3), dy / np.clip(h * 0.54, 1.2, 3.3)
    )
    daylight[footprint < 1.3] = [186, 182, 163]
    daylight[footprint < 0.9] = [123, 128, 124]
    daylight[bank & (footprint < 1)] = [107, 109, 103]

    # The measured red strip follows the chamfer, wraps the short west toe
    # and returns along the outside of the east wing. At the main projection
    # the pale field steps out twice into the terracotta.
    brow = np.where(
        abs(u - 653) < 6.8, 625.9, np.where(abs(u - 653) < 12, 626.8, 629.5)
    )
    terrace = (v < 553.6) | ((u > 567.7) & (v < np.minimum(629.5, u + 52.0)))
    terrace &= u < 579
    terrace |= ((u >= 579) & (v < brow + 0.008 * np.maximum(0, u - 668))) | (u > 737.8)
    daylight[terrace] = [191, 116, 83]
    daylight[terrace & edge] = [204, 138, 100]
    entry = _box(u, v, 637.3, 623, 669.3, 631)
    daylight[entry & terrace] = [185, 98, 67]
    daylight[entry & ~terrace] = [241, 229, 201]
    return daylight, terrace, entry


def _store(shell, survey, x, y, gear):
    plan = project(shell)
    sh.prepare(plan)
    px = x[:, None] + [-0.25, 0.25, -0.25, 0.25]
    py = y[:, None] + [-0.25, -0.25, 0.25, 0.25]
    face = survey.faces(x, y)
    top = sh.contains_xy(plan, px, py + RISE / 2)
    caster = survey.rise(x, y) == RISE
    at_grade = sh.contains_xy(plan, px, py).any(axis=1)
    if (
        int(top.sum()) != 5782
        or not (face[top] == RISE).all()
        or not caster[at_grade].all()
    ):
        raise ValueError("Changed stepped Tropicana Marketplace receivers")
    # Follow each visible quarter down the actual plan to its first return.
    # A zero face word can be a wall. Require a registered solid at grade.
    side = np.zeros_like(top)
    height = np.full_like(px, RISE / 2)
    base = caster[:, None]
    for k in range(9, -1, -1):
        wall = (
            (~top)
            & (~side)
            & base
            & ((face == 0) | (face == 255))
            & sh.contains_xy(plan, px, py + k * 0.25)
        )
        height[wall] = k * 0.25
        side |= wall
    visible = top | side
    u, v = _local(px, py + height)
    edge = ~sh.contains_xy(project(shell.buffer(-1.25)), px[top], py[top] + RISE / 2)
    day = np.zeros(px.shape + (3,))
    day[top], clay, entry = _roof(u[top], v[top], edge, gear)
    # A warm edge and a light central return describe the projection.
    # Leave glazing, tenant lettering and individual doors unresolved.
    a, b, z = u[side], v[side], height[side]
    front = (b < 627) & (a > 577)
    toe = (b < 551) & (a < 573)
    main = (a >= 637) & (a <= 670) & (b < 626)
    wall = np.full((len(a), 3), [159.0, 144.0, 124.0])
    wall[front | toe] = [145, 109, 86]
    wall[(front | toe) & (z >= 1.25)] = [162, 80, 54]
    wall[main] = [221, 193, 152]
    wall[main & (z >= 1.5)] = [158, 76, 53]
    day[side] = wall
    count = visible.sum(axis=1)
    mix = day.sum(axis=1) / np.maximum(1, count[:, None])
    return (
        mix,
        count * 61,
        {
            "roof_quarters": int(top.sum()),
            "wall_quarters": int(side.sum()),
            "clay_quarters": int(clay.sum()),
            "entrance_quarters": int(entry.sum() + main.sum()),
        },
    )


def _parking(rgb, u, v):
    # Six observed double banks. Estimate pitch and phase from visible
    # stripe runs and filter the thin paint at display scale. No occupancy.
    groups = np.zeros(len(u), bool)
    for centre, end, pitch, phase in (
        (589.9, 506, 3.20, 501.3),
        (609.1, 514, 3.20, 501.4),
        (627.0, 514, 3.22, 500.8),
        (645.7, 520, 3.12, 499.2),
        (664.4, 537, 3.27, 498.5),
        (683.6, 541, 3.12, 500.3),
    ):
        dx = u - centre
        run = v - 0.58 * dx
        strip = (abs(dx) < 5.75) & (run >= end) & (run < 609) & (v < 610)
        if centre < 600:
            strip &= (v < 537) | (v > 544)
        joint = abs((run - phase + pitch * 0.5) % pitch - pitch * 0.5)
        rgb[strip] += [10, 9, 7]
        rgb[strip & (abs(dx) < 0.56)] = [155, 149, 132]
        rgb[strip & (joint < 0.32)] = [177, 172, 154]
        groups |= strip

    # Square bays at the two returns, against the storefronts and along
    # the southern edge. Keep the entry walk and the service breaks open.
    lateral = (
        _box(u, v, 573, 546, 578.2, 617)
        | _box(u, v, 743, 631, 747, 708)
        | _box(u, v, 751.7, 630, 757, 712)
        | _box(u, v, 701, 566, 706.5, 611)
    )
    parallel = (
        _box(u, v, 581, 618, 634, 623.7)
        | _box(u, v, 701, 619, 740, 624.4)
        | _box(u, v, 544, 544, 571.8, 549.5)
        | _box(u, v, 597, 498, 637, 503.8)
        | _box(u, v, 545, 510, 571, 515.2)
        | _box(u, v, 716, 606, 744, 611.8)
    )
    rgb[lateral | parallel] = [105, 106, 103]
    rgb[(lateral & (v % 2.86 < 0.48)) | (parallel & (u % 2.86 < 0.48))] = [
        166,
        161,
        141,
    ]
    return groups | lateral | parallel


def _beds(rgb, u, v, plants):
    # The three staggered central cuts, south end islands and perimeter
    # strips have different plans. Never populate the rest of a rank.
    sections = [
        [(603, 554), (614, 560), (614, 566), (603, 560)],
        [(640, 555), (651, 561), (651, 567), (640, 561)],
        [(678, 556), (689, 562), (689, 568), (678, 562)],
        [(641, 521), (647, 521), (651, 523), (651, 534), (644, 530), (641, 526)],
        [(659, 535), (670, 535), (670, 541), (668, 542), (659, 538)],
        [(678, 539), (687, 539), (690, 545), (690, 551), (678, 544)],
        [(640, 496), (649, 496), (652, 519), (646, 517), (642, 507)],
        [(658, 496), (690, 496), (683, 501), (678, 504), (657, 504)],
        [(584, 496), (594, 496), (592, 512), (585, 508)],
        [(575, 617), (580, 615), (582, 622), (580, 624), (575, 620)],
    ]
    beds = sh.union_all([sh.Polygon(p) for p in sections])
    close = sh.contains_xy(beds, u, v)
    rim = close & ~sh.contains_xy(beds.buffer(-0.85), u, v)
    verge = (v < 499.5) | ((u > 757) & (v > 623)) | _box(u, v, 695, 511, 701, 558)
    rgb[close | verge] = [158, 117, 86]
    rgb[rim] = [199, 184, 153]
    dx, dy, w, h = _nearest(plants, u, v)
    canopy = (dx / (0.52 * w)) ** 2 + (dy / (0.52 * h)) ** 2
    crown = (canopy < 1) & (sh.contains_xy(beds.buffer(3.1), u, v) | verge)
    rgb[crown] = [93, 111, 58]
    rgb[crown & (canopy < 0.45)] = [70, 89, 48]
    return close | verge | crown


def _ground(x, y, lot, roads, plants):
    # Sixteen area taps per native cell keep the diagonal markings legible
    # without turning a row into an opaque rectangle at the aisle edge.
    delta = (np.arange(4) - 1.5) / 4
    px = np.repeat(x, 16) + np.tile(delta, len(x) * 4)
    py = np.repeat(y, 16) + np.tile(np.repeat(delta, 4), len(y))
    u, v = _local(px, py)
    aisle, drive = [sh.contains_xy(g, px, py) for g in roads]
    rgb = np.full((len(u), 3), [90.0, 94.0, 96.0])
    rgb[_box(u, v, 603, 514, 634, 609)] = [129, 129, 123]
    rgb[_box(u, v, 634, 517, 653, 609)] = [113, 115, 111]
    rgb[_box(u, v, 653, 536, 690, 609)] = [101, 105, 105]
    # Give each mapped aisle and drive the full width of its opening,
    # even where a stripe end or raised planter abuts the survey line.
    clear = ~(aisle | drive)
    finish = rgb.copy()
    parking = _parking(finish, u, v) & clear
    rgb[parking] = finish[parking]
    rgb[aisle] -= [14, 13, 11]
    rgb[drive] = [82, 87, 90]
    # Curve around the rear, with the pale west landing and the forked
    # apron either side of the loading step. Omit transient trailers.
    rear = ((v > 655) & (u < 606)) | ((v > 692) & (u < 711)) | ((v > 716) & (u >= 711))
    rgb[rear & ~drive] = [99, 101, 98]
    rgb[rear & drive] = [77, 82, 84]
    border = ~sh.contains_xy(lot.buffer(-0.88), px, py)
    rgb[rear & border & clear] = [160, 146, 124]
    apron = sh.Polygon(
        [
            (656, 706),
            (675, 706),
            (675, 693),
            (700, 693),
            (700, 712),
            (688, 709),
            (656, 709.5),
        ]
    )
    dock = sh.contains_xy(apron, u, v)
    rgb[dock] = [175, 165, 143]
    rgb[dock & (v > 702)] = [201, 193, 170]
    rgb[_box(u, v, 675, 703, 692, 704.1)] = [130, 125, 110]
    landing = _box(u, v, 607, 697, 637, 702.8)
    rgb[landing] = [159, 149, 125]
    # The broader pedestrian surface only spans the projecting entrance.
    walk = _box(u, v, 636, 618.6, 671, 624) | _box(u, v, 577.5, 624.3, 636, 626.3)
    rgb[walk & clear] = [188, 167, 137]
    beds = _beds(finish, u, v, plants) & clear
    rgb[beds] = finish[beds]
    return rgb.reshape(-1, 16, 3).mean(axis=1), {
        label: int(mask.reshape(-1, 16).any(axis=1).sum())
        for label, mask in (
            ("parking_rows", parking),
            ("beds", beds),
            ("rear", rear),
            ("service", drive | aisle),
            ("loading", dock | landing),
        )
    }


def add(layer: Layer, survey: Survey, root: Path) -> dict:
    """Override the geographic pass inside the parcel, leaving other owners intact."""
    shell, lot, external, roads, files = _site(root)
    gear, plants = _measure(shell, files)
    y, x = np.mgrid[1646:1747, -169:-56].reshape(2, -1)
    night = _night(survey, x, y)
    for g in [lot, external, *roads]:
        sh.prepare(g)
    day, alpha, details = _store(shell, survey, x, y, gear)
    # Clip full ground receivers. Open SUN1 apertures and RFS1 together
    # keep the satellite shops, awnings, walls and neighboring houses intact.
    u, v = x + 867, y + 1664
    aperture = survey.sun[33 + 2 * ((v // 2) * 2880 + u // 2)]
    sky = (aperture & (1 << ((u % 2) + 2 * (v % 2)))) != 0
    boxes = sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)
    inside = sh.covers(lot, boxes) & sh.disjoint(external, boxes)
    east, north = _local(x, y)
    fuel = (east >= 697.5) & (north < 565)
    valid = inside & ~fuel
    if ((alpha > 0) & ~valid).any():
        raise ValueError("Tropicana Marketplace roof outside approved parcel")
    # SUN1 stores one caster for a two-by-two cell. Keep a clear quarter on
    # our own perimeter only if the full sightline misses the entire U,
    # from grade to the roof. Otherwise a bare strip cuts across the apron.
    rise = survey.rise(x, y)
    sight = sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5 + RISE / 2)
    beside = (rise == RISE) & sh.contains_xy(project(shell.buffer(6)), x, y)
    beside &= sh.disjoint(project(shell), sight)
    ground = (
        valid
        & (alpha == 0)
        & sky
        & ((rise == 0) | beside)
        & ~survey.faces(x, y).any(axis=1)
    )
    ground_rgb, zones = _ground(x[ground], y[ground], lot, roads, plants)
    day[ground] = ground_rgb
    alpha[ground] = 230
    take = alpha > 0
    count = layer.add(
        x[take],
        y[take],
        paint(day[take]),
        night[take],
        alpha[take],
        np.where(ground[take], 0, RISE),
    )
    return dict(
        painted=count,
        building=int((take & ~ground).sum()),
        ground=int(ground.sum()),
        measured_groups=len(gear),
        **details,
        **zones,
    )
