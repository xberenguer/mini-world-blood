"""Interpret the registered 60 cm windows as material and marking coverage.

Survey coordinates in this file are source pixels, positive south. Cashman
uses a local origin at (700,550) in its larger source. No RGB, shade, cars,
light poles, people or luminance fields are copied into the renderer.
"""

from .survey import Polygon, field, np, taps

# Diffuse materials in the existing athletics and streetscape range.
# Dark end points carry no artificial illumination.
COLORS = {
    "sand": (0xBEA48A, 0x342E39),
    "concrete": (0xB8A899, 0x312C36),
    "apron": (0xA49284, 0x2D2832),
    "paving": (0x93847B, 0x292632),
    "curb": (0xC3AA94, 0x322C37),
    "service": (0x766561, 0x22202D),
    "road": (0x5B4B4A, 0x1C1B2A),
    "metal": (0xBEB8AA, 0x32313B),
    "seats": (0xD0C6B7, 0x38353E),
    "rail": (0x918D86, 0x272630),
    "roof": (0xD5C7B9, 0x35333F),
    "pale": (0xE9DFD3, 0x343346),
    "gym": (0xB5A49F, 0x211F34),
    "tile": (0x9D826C, 0x2B2731),
    "wall": (0xAA9080, 0x272431),
    "stand": (0xB6A48F, 0x302C34),
    "grass": (0x617849, 0x0D191D),
    "pitch": (0x4F7D3D, 0x09181D),
    "lawn": (0x73834E, 0x121C22),
    "worn": (0x8A865B, 0x1B2024),
    "plant": (0x536340, 0x0B161A),
    "field": (0x436047, 0x09161B),
    "light": (0x567049, 0x0C181C),
    "deep": (0x394F3C, 0x091319),
    "green": (0x657F51, 0x111C1F),
    "courtgreen": (0x526E5A, 0x101C20),
    "school": (0x45634A, 0x0B161B),
    "court": (0x4B6983, 0x111B27),
    "courtpad": (0x647C60, 0x111D22),
    "hardcourt": (0x596E73, 0x112233),
    "track": (0x9F554E, 0x23191F),
    "apronred": (0x95473E, 0x20171C),
    "brick": (0xA5644B, 0x2B1D21),
    "orange": (0xAC5538, 0x29191E),
    "blue": (0x485669, 0x101627),
    "navy": (0x394552, 0x0D1321),
    "slate": (0x626461, 0x1A1C24),
    "ice": (0x47758A, 0x101D27),
    "buff": (0xB08A5A, 0x2D2528),
    "stripe": (0xC5B9A7, 0x353035),
    "chalk": (0xABAA95, 0x282932),
    "ochre": (0xA18E58, 0x262326),
}
ID = {k: i for i, k in enumerate(COLORS)}
PAIRS = np.array(
    [[(c >> j) & 255 for c in pair for j in (16, 8, 0)] for pair in COLORS.values()],
    "u1",
)

# Centre and heading fitted to the two sidelines and 19 transverse marks.
# Units are source columns, rows and radians east of image-down.
FRAMES = {
    "Veterans": (643.63, 636.81, 0.0442),
    "PaloVerde": (670.24, 631.66, 0.0678),
    "Cameron": (658.30, 632.28, 0.0686),
    "SpringValley": (664.04, 639.25, 0.0167),
    "Fertitta": (662.80, 601.50, 0.0),
}


def rotate(x, y, frame):
    a, b, t = frame
    c, s = np.cos(t), np.sin(t)
    return (x - a) * c - (y - b) * s, (y - b) * c + (x - a) * s


def rect(u, v, left, top, right, bottom):
    return (u >= left) & (u < right) & (v >= top) & (v < bottom)


def polygon(u, v, points):
    return field(Polygon(points), u, v)


def period(x, step):
    return np.abs(x - step * np.rint(x / step))


def base(aerial, x, y):
    """Only broad optical classes, also behind the displaced edge.

    A green cast alone is ambiguous on the courts. The NIR/red excess
    separates the strong live vegetation response from the playing mats.
    """
    r, g, b, n = aerial.sample(x, y)
    surface = np.full(x.shape, ID["sand"], "u1")
    # Use chromaticity, not the absolute brightness of soil or asphalt.
    # A dim return in a building shadow must not become a dark patch.
    spread = np.maximum.reduce((r, g, b)) - np.minimum.reduce((r, g, b))
    neutral = 100 * spread < 7 * (r + g + b)
    surface[neutral] = ID["apron"]
    surface[100 * spread < 4 * (r + g + b)] = ID["concrete"]
    living = (n - r) * 100 > 23 * (n + r)
    surface[living] = ID["grass"]
    surface[living & ((n - r) * 100 < 35 * (n + r))] = ID["lawn"]
    surface[living & (r > g)] = ID["worn"]
    surface[living & ((n - r) * 100 > 58 * (n + r))] = ID["plant"]
    surface[(g > r + 5) & (g > b + 8) & ~living] = ID["courtpad"]
    return surface, (r, g, b, n)


def tennis(p, u, v, boxes):
    """Only surveyed court centres. Boundary and service paint are muted."""
    for cx, cy in boxes:
        x, y = np.abs(u - cx), np.abs(v - cy)
        a = (x < 9.3) & (y < 20)
        p[a] = ID["courtgreen"]
        lines = (np.abs(x - 6.9) < 0.24) | (x > 8.9) | (y > 19.55) | (y < 0.48)
        lines |= (x < 7) & ((np.abs(y - 10.7) < 0.26) | ((x < 0.23) & (y < 10.7)))
        p[a & lines] = ID["chalk"]


def outside_school(name, p, x, y):
    """Small displaced roof fringes on adjacent court and street planes."""
    if name == "Veterans":
        u, v = rotate(x, y, (640, 439, 0.046))
        p[rect(u, v, -101, -30, 99, 30)] = ID["courtpad"]
        tennis(p, u, v, [(x, 0) for x in (-86, -62, -38, -14, 10, 34, 58, 82)])
        p[rect(x, y, 773, 617, 836, 778)] = ID["paving"]
        p[rect(x, y, 773, 631, 784, 788)] = ID["service"]
        for r in (629, 661, 693, 727, 760):
            p[rect(x, y, 779, r - 4, 846, r + 4)] = ID["service"]
        p[rect(x, y, 540, 794, 835, 807)] = ID["service"]
        p[rect(x, y, 540, 523, 550, 551) | rect(x, y, 740, 480, 751, 539)] = ID["slate"]
    elif name == "PaloVerde":
        u, v = rotate(x, y, (679, 443, 0.06))
        # Five paired basketball/volleyball slabs north of the track.
        slab = rect(u, v, -79, -26, 78, 26)
        p[slab] = ID["paving"]
        p[
            slab
            & ((period(u + 77, 31) < 0.52) | (np.abs(v) < 0.4) | (np.abs(v) > 24.5))
        ] = ID["chalk"]
        p[rect(x, y, 790, 400, 896, 463) | rect(x, y, 793, 495, 901, 558)] = ID[
            "courtpad"
        ]
        tennis(p, x, y, [(806, 439), (810, 527)])
        # The adjacent grass pitch (27574802) extends past the old
        # projection. Match its surviving grass at the exposed seam.
        p[
            polygon(
                x,
                y,
                [
                    (778, 563),
                    (792, 753),
                    (909, 748),
                    (915, 747),
                    (902, 553),
                    (797, 560),
                ],
            )
        ] = ID["pitch"]
        p[rect(x, y, 750, 762, 845, 772)] = ID["service"]
        p[rect(x, y, 560, 481, 570, 529) | rect(x, y, 744, 467, 758, 521)] = ID["plant"]
    elif name == "SpringValley":
        p[rect(x, y, 793, 351, 896, 475)] = ID["courtpad"]
        tennis(p, x, y, [(809, 447)])
        a = rect(x, y, 795, 480, 898, 578)
        p[a] = ID["hardcourt"]
        p[a & ((period(x - 797, 32) < 0.64) | (period(y - 480, 49) < 0.56))] = ID[
            "chalk"
        ]
        p[rect(x, y, 722, 481, 765, 493)] = ID["metal"]
    elif name == "Cameron":
        # South Torrey Pines Drive follows OSM 1414574383 beyond the
        # east stand. Its centre and edges stay continuous across the cut.
        delta = x - (749 + (y - 238) * (33 / 487))
        p[rect(x, y, 789, 427, 838, 700)] = ID["paving"]
        p[np.abs(delta) < 21.1] = ID["curb"]
        p[np.abs(delta) < 18.2] = ID["road"]
        p[(np.abs(delta) < 0.45) & (y < 640)] = ID["buff"]
        p[(np.abs(np.abs(delta) - 10.3) < 0.32) & (period(y, 17) < 3.8)] = ID["chalk"]
        p[rect(x, y, 602, 431, 650, 458)] = ID["roof"]


def school(aerial, p, x, y, samples):
    name = aerial.site.name
    u, v = rotate(x, y, FRAMES[name])
    ax, ay = np.abs(u), np.abs(v)
    r, g, _b, _n = samples
    outside_school(name, p, x, y)
    if name != "Fertitta":
        # Cameron has the longer straight, tighter turns and west sprint
        # strip. Veterans has the extra straight on the east side instead.
        cam = name == "Cameron"
        half = 84 if cam else 66
        inner = 50 if cam else 63
        radius = np.hypot(u, np.maximum(0, ay - half))
        bowl = radius < inner + 15.6
        p[bowl] = ID["concrete" if cam else "green"]
        lap = bowl & (radius >= inner)
        side = u if name == "Veterans" else -u
        sprint = (side >= inner) & (side < inner + 15.6) & (v >= -144) & (v <= 145)
        if cam:
            sprint &= v >= -133
            lap |= rect(u, v, 50, -83, 70, 77)
        p[lap | sprint] = ID["track"]
        # Line weight is the integrated contrast of the faint lane paint.
        lane = (lap & (period(radius - inner, 1.95) < 0.12)) | (
            sprint & (period(side - inner, 1.95) < 0.12)
        )
        p[lane] = ID["brick"]
        p[lap & (np.abs(radius - inner) < 0.62)] = ID["chalk"]
        # The jumps, throwing sectors and walkways have different plans.
        if name == "Veterans":
            p[(u * u + (v - 124) ** 2 < 25**2) & (radius < inner)] = ID["apronred"]
            p[rect(u, v, -53, -91, -50, 83)] = ID["track"]
            p[rect(u, v, -50, -96, 51, 97)] = ID["deep"]
        elif name == "PaloVerde":
            p[(u * u + (v + 133) ** 2 < 31**2) & (radius < inner)] = ID["apronred"]
            p[polygon(u, v, [(-32, 110), (0, 101), (32, 110), (0, 123)])] = ID["tile"]
        elif name == "Cameron":
            p[rect(u, v, -24, -132, 25, -95) & (radius < inner)] = ID["apronred"]
            p[rect(u, v, -36, 98, 43, 110)] = ID["track"]
            p[rect(u, v, -49, -101, 49, 102)] = ID["field"]
        else:
            p[rect(u, v, -61, -67, 61, 70)] = ID["apron"]
            p[(v >= 97 + 0.02 * u * u) & (radius < inner)] = ID["apronred"]
        if name in ("PaloVerde", "SpringValley"):
            p[rect(ax, v, 51, -90, 54, 91)] = ID["track"]
        # Register the pale bleacher footprints separately from their
        # surroundings. No height is guessed for untagged seating.
        stands = {
            "Veterans": ((-108, -59, -86, 59), (85, -65, 103, 70)),
            "PaloVerde": ((-120, -68, -87, 66), (84, -64, 101, 61)),
            "Cameron": ((-103, -63, -77, 66), (76, -67, 93, 62)),
            "SpringValley": ((-115, -60, -86, 67), (84, -61, 98, 61)),
        }
        for left, top, right, bottom in stands[name]:
            seating = rect(u, v, left, top, right, bottom)
            p[seating] = ID["seats"]
            p[seating & (period(v - top, 21.2) < 1.4)] = ID["metal"]
            p[seating & (np.abs(u - (right if right < 0 else left)) < 1.9)] = ID["rail"]
    else:
        p[rect(u, v, -51, -101, 51, 99)] = ID["orange"]
        p[rect(ax, v, 43, -38, 51, 39)] = ID["navy"]

    # Outer sideline to outer sideline is about 83 source samples.
    # The regular cross-field pitch is 7.62 samples at 0.6 m per sample.
    # The five individual centre/angle fits precede all marking work.
    a = (ax <= 41) & (ay <= 91.5)
    play = a & (ay <= 76.2)
    p[play] = ID["field"]
    if name == "Fertitta":
        # Alternating mowing bands in opposite phases each side of midfield.
        p[play] = ID["deep"]
        p[play & ((np.floor(ay / 7.62).astype("i4") & 1) == 1)] = ID["field"]
    elif name == "Veterans":
        p[play & (v > 23) & (v < 62)] = ID["school"]
    # End zone and lettering footprints use the measured accent families.
    # No generated text or badge. The light area is supported by the actual
    # bright pigment in each inset, including the inverted south end zone.
    end = a & ~play
    p[end] = ID[
        {
            "Veterans": "slate",
            "Cameron": "field",
            "SpringValley": "blue",
            "PaloVerde": "navy",
            "Fertitta": "blue",
        }[name]
    ]
    inside = end & (ay > 78.3) & (ay < 89.5) & (ax < 34)
    if name in ("Cameron", "Fertitta"):
        p[inside & (r > 122) & (r - g > 22)] = ID[
            "buff" if name == "Cameron" else "orange"
        ]
    elif name == "Veterans":
        p[inside & (r - g > 15)] = ID["apronred"]
    else:
        p[inside & (r > 110) & (g > 110)] = ID["chalk"]
    if name != "Fertitta":
        p[play & (np.abs(np.hypot(u, v) - 15.2) < 0.30)] = ID["ochre"]
        p[play & (np.abs(ax - 37.6) < 0.22)] = ID["ochre"]
    else:
        p[play & (ax < 8) & (ay < 11) & (r > 133) & (g > 126)] = ID["chalk"]
    # A narrow white rule, plus the wider team-area band visible towards
    # midfield. Low-contrast residuals resolve to coverage on the native grid.
    p[play & (period(v, 7.62) < 0.23)] = ID["chalk"]
    p[play & (np.abs(ax - 28) < 2.1) & (g > 119) & (r > 108)] = ID["chalk"]
    p[(np.abs(ax - 41.4) < 0.83) & (ay <= 92)] = ID["stripe"]
    p[(np.abs(ax - 41.8) < 1.75) & (ay < 39)] = ID["stripe"]
    p[(ax < 42.2) & ((np.abs(ay - 91.5) < 0.47) | (np.abs(ay - 76.2) < 0.34))] = ID[
        "chalk"
    ]


def darling(p, x, y):
    # OSM 1559074889 and USDA 126254. The centre court is blue with a
    # green runoff. Pale roof/stand sectors lie outside the playing mat.
    u, v = rotate(x, y, (657.8, 627.8, 0.022))
    a, b = np.abs(u), np.abs(v)
    ring = np.hypot(u / 50, v / 63)
    p[ring < 1.07] = ID["concrete"]
    p[(ring > 0.77) & (ring < 1.00) & (a > 25)] = ID["seats"]
    p[(ring > 0.58) & (ring < 0.84) & (a > 26)] = ID["stand"]
    p[(a > 29) & (a < 44) & (np.abs(v) < 1.6)] = ID["rail"]
    p[(a > 25) & (a < 43) & (np.abs(b - 22) < 1.4)] = ID["rail"]
    p[rect(u, v, -11, -58, 19, -43)] = ID["seats"]
    p[rect(u, v, -17, -35, 17, 35)] = ID["courtpad"]
    court = (a < 9.2) & (b < 19.9)
    p[court] = ID["court"]
    paint = (
        (a > 8.7)
        | (b > 19.3)
        | (np.abs(a - 6.9) < 0.27)
        | ((a < 7) & ((np.abs(b - 10.6) < 0.29) | ((a < 0.25) & (b < 10.5))))
    )
    p[court & paint] = ID["chalk"]
    p[court & (b < 0.52)] = ID["rail"]
    # Edge of the next court pair and the circular forecourt to the east.
    p[rect(x, y, 705, 486, 767, 546)] = ID["courtpad"]
    for centre in (722.3, 753.5):
        p[rect(x, y, centre - 9, 499, centre + 9, 539)] = ID["court"]
    plaza = np.hypot(x - 744.6, y - 626.9)
    p[plaza < 39] = ID["concrete"]
    p[plaza < 11] = ID["grass"]


def soccer(x, y):
    u, v = rotate(x, y, (386.9, 326.8, 0.018))
    # Small west apron clips the grass between the west stand and the
    # north goal. Respect the notch, including its shoulder at x=325.
    turf = rect(u, v, -63, -89.2, 63.4, 89.1)
    turf &= ~rect(x, y, 300, 263, 325.5, 305)
    return u, v, turf


def cashman(p, x, y, samples):
    # The old baseball perimeter and actual soccer layout are separate.
    # The lower bowl follows the visible grass edge, not the entire OSM
    # leisure=pitch polygon which includes the side and end runoff.
    r, g, _b, n = samples
    corner = np.hypot(
        np.maximum(0, np.abs(x - 401) - 65), np.maximum(0, np.abs(y - 327) - 62)
    )
    p[corner < 37] = ID["tile"]
    u, v, turf = soccer(x, y)
    turf |= polygon(x, y, [(305, 312), (328, 308), (333, 411), (313, 401), (305, 380)])
    p[turf] = ID["grass"]
    # Keep the observed patches of weaker vegetation understated. Do
    # not lift the brightness of a cell merely because it was in sun.
    # The broad worn patches have a weaker vegetation signal. The
    # 2024 frame shows a faint outer boundary and the two goals. There
    # is no crisp centre stripe, goal box or visible baseball infield.
    p[turf & ((n - r) * 100 < 38 * (n + r))] = ID["lawn"]
    p[turf & ((n - r) * 100 < 27 * (n + r)) & (r >= g)] = ID["worn"]
    line = (np.abs(v) > 88.55) | (np.abs(u) > 62.6)
    p[line & turf & (np.abs(u) < 63.5)] = ID["chalk"]
    goal = (np.abs(u) < 6.3) & (np.abs(np.abs(v) - 87.5) < 1.6)
    p[goal & ((np.abs(u) > 5.5) | (np.abs(np.abs(v) - 87.5) > 0.85))] = ID["stripe"]
    # The B22 grid shows no tall structure on this service apron.
    p[rect(x, y, 459, 245, 487, 402)] = ID["rail"]
    p[rect(x, y, 466, 249, 483, 282) | rect(x, y, 468, 356, 485, 390)] = ID["metal"]
    p[rect(x, y, 305, 268, 323, 310)] = ID["ice"]
    p[rect(x, y, 465, 157, 471, 212)] = ID["service"]


def rise_material(s, p, x, y, z):
    # x,y are at the actual roof footprint, including the height offset.
    roof = (z > 0) & (z < 255)
    wall = z == 255
    p[roof] = ID["roof"]
    p[wall] = ID["wall"]
    if s.name == "Veterans":
        p[roof] = ID["pale"]
    elif s.name == "Cashman":
        stand = roof & (z >= 4)
        p[stand] = ID["seats"]
        p[stand & ((x < 266) | (y > 467))] = ID["stand"]
        p[stand & (x < 350) & (y > 390)] = ID["tile"]
        inside = np.hypot(x - 341, y - 390)
        p[stand & (x < 350) & (y > 390) & (inside < 56)] = ID["brick"]
        p[stand & (z >= 6)] = ID["slate"]
        p[stand & (z >= 6) & (inside < 65)] = ID["tile"]
    elif s.name in ("Cameron", "SpringValley"):
        if s.name == "SpringValley":
            p[roof & (y < 465) & (x < 733)] = ID["gym"]
            p[roof & (y < 465) & (x >= 733)] = ID["pale"]
        p[roof & (x < 594) & (y > 562) & (y < 721)] = ID["seats"]
        p[wall & (x < 594) & (y > 562) & (y < 721)] = ID["rail"]
    elif s.name == "Fertitta":
        p[roof & (y < 702)] = ID["metal"]


def finish(d, aerial):
    """64 area samples per cell, sharing the game's four independent rays.

    Each tap is either the surviving roof at its true grade location, a
    vertical material or the newly uncovered ground. Only changed cell
    colours are returned. Registration of cover and height is independent.
    """
    s = d["site"]
    j, i = np.nonzero(d["paint"])
    offset = (np.arange(8) + 0.5) / 8 - 0.5
    u = s.x + i[:, None, None] + offset[None, None, :]
    v = s.y + j[:, None, None] + offset[None, :, None]
    z = taps(d["after"])[j, i].reshape(-1, 2, 2).repeat(4, 1).repeat(4, 2)
    x, y = aerial.uv(u, v + 0.5 * np.where(z == 255, 0, z))
    p, samples = base(aerial, x, y)
    if s.name == "Darling":
        darling(p, x, y)
    elif s.name == "Cashman":
        cashman(p, x, y, samples)
    else:
        school(aerial, p, x, y, samples)
    rise_material(s, p, x, y, z)
    m = PAIRS[p].mean(axis=(1, 2))
    d["samples"] = {key: int(np.count_nonzero(p == k)) for key, k in ID.items()}
    d["color"] = np.rint(m).astype("i4")
    return d["color"]
