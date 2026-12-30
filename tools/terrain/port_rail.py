"""Reproduce the Pier 400 loading tracks and service roads from port_rail.osmql."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import shapely as sh
from shapely.affinity import affine_transform, scale

if __package__:
    from . import check_la_basin as wire, check_la_basin_color as reader
    from . import harbor_osm, port_traffic, port_yard
else:
    import check_la_basin as wire
    import check_la_basin_color as reader
    import harbor_osm
    import port_traffic
    import port_yard


SHA = "77a71fa9a1e3e9ae36d2affc3aa95ae7571a5df28610dd17cbe68580b68a7e14"
SOURCE = Path(__file__).resolve().parents[2] / "src/portrailmap.blood"
TRACKS = (216706110, 79582398, 79582393, 79582394, 79582396, 79582397,
          79582383, 79582384, 79582392, 79582391, 79582390, 79582389)
SPURS = (79582388, 79582395)
ROADS = (706513494, 706513497, 706515847, 706519573, 706519574)
# Exactly the same measured quay frame as portyard_axis(portyard_quays(), 30).
E, N = -319.5, -35489.25
U, V = -.9482032412992994, -.3176643089638846
MATRIX = (U, V, -V, U, -U*E - V*N, V*E - U*N)


# Candidate mast footpoints, read from circular pads and their long,
# narrow shadows on the 2024 USDA block. Pixel indices count from NW.
MASTS = ((200, 1066), (472, 975), (751, 882), (1026, 790), (1306, 696),
         (1585, 602), (550, 1202), (827, 1109), (1103, 1017), (1388, 922), (1659, 831))
PHOTO = "b09f2c8942676a26c4bfcec9e72f4f57ae7e363f17a4c396c6405ed45de40dd4"


def mast_positions():
    for x, y in MASTS:
        e, n = -1450 + .6*(x+.5), -36650 + .6*(1399.5-y)
        yield (e-E)*U + (n-N)*V, (n-N)*U - (e-E)*V


def verify_photo(path):
    from PIL import Image
    import numpy as np

    if not path.exists():
        rule = {"mosaicMethod": "esriMosaicLockRaster", "lockRasterIds": port_yard.SHEETS}
        params = dict(bbox="383838,3732164,385158,3733004", bboxSR=32611, imageSR=32611,
                      size="2200,1400", format="png24", bandIds="0,1,2",
                      mosaicRule=json.dumps(rule, separators=(",", ":")),
                      interpolation="RSP_BilinearInterpolation", adjustAspectRatio="false", f="image")
        req = Request(port_yard.NAIP+"?"+urlencode(params), headers={"User-Agent": "MiniWorldBlood/0.1"})
        with urlopen(req, timeout=60) as response:
            raw = response.read(11000000)
        if hashlib.sha256(raw).hexdigest() != PHOTO:
            raise ValueError("Different USDA mosaic")
        with path.open("xb") as f:
            f.write(raw)
    if hashlib.sha256(path.read_bytes()).hexdigest() != PHOTO:
        raise ValueError("Unexpected USDA sample")
    with Image.open(path) as im:
        gray = np.asarray(im).mean(axis=-1)
    # Contrast of a thin shadow against its two sides on the concrete.
    # This checks each selected candidate, not a census of pole types.
    dx = np.arange(1, 36)
    dy = np.rint(-dx*.315).astype(int)
    for x, y in MASTS:
        edge = (gray[y+dy-4, x+dx] + gray[y+dy+4, x+dx])*.5
        if (edge - gray[y+dy, x+dx]).mean() < 22:
            raise ValueError(f"Missing narrow mast shadow near {x}, {y}")
    print(f"{len(MASTS)} probable light masts on the dated USDA sample")


def measured(path):
    rows = sorted(json.loads(path.read_text())["elements"], key=lambda row: row["id"])
    digest = hashlib.sha256(json.dumps(rows, separators=(",", ":"), sort_keys=True).encode())
    if digest.hexdigest() != SHA:
        raise ValueError("Expected the dated 19-way Pier 400 survey")
    ways = {row["id"]: row for row in rows}
    stations = {}
    for key in TRACKS + SPURS + ROADS:
        row = ways[key]
        tags = row["tags"]
        if key not in ROADS and (tags.get("railway"), tags.get("gauge")) != ("rail", "1435"):
            raise ValueError(f"Check track use and gauge on way {key}")
        shape = affine_transform(port_traffic.line(row), MATRIX)
        if key in ROADS:
            if key in ROADS[:3]:
                shape = shape.intersection(sh.box(405, 530, 1280, 610))
            else:
                shape = shape.intersection(sh.box(405, 526, 1280, 604))
        if not isinstance(shape, sh.LineString):
            raise ValueError(f"Disconnected way {key}")
        if shape.coords[0][0] > shape.coords[-1][0]:
            shape = shape.reverse()
        stations[key] = sh.LineString([(round(x*20)/20, round(y*20)/20) for x, y in shape.coords])
    return stations


def roof_shapes(folder, window=(-3200, 1150, -38000, -34500)):
    """County pack roof shapes in local Pier 400 coordinates."""
    roofs = []
    for name, edition in (("la-basin-buildings.bin", wire.CORE),
                          ("la-basin-repairs.bin", wire.NORTH),
                          ("la-basin-ring.bin", wire.RING)):
        raw = (folder / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != edition.sha256:
            raise ValueError(f"Unexpected {name} edition")
        columns, lines = edition.header()[10:12]
        for i in range(edition.populated if edition.sparse else columns*lines):
            pos = 64+i*(20 if edition.sparse else 16)
            tile = i
            if edition.sparse:
                tile, = struct.unpack_from("<I", raw, pos)
                pos += 4
            x = edition.extent[0]+250*(tile % columns)-385288
            y = edition.extent[1]+250*(tile//columns)-3768814
            if window[0] < x < window[1] and window[2] < y < window[3]:
                for roof, *_ in reader.records(raw, pos, x, y, False):
                    roofs.append(affine_transform(roof, [U/2, V/2, -V/2, U/2, *MATRIX[4:]]))
    return roofs


def check(stations, harbor, folder):
    """Use the registered county packs to verify the full track and transfer footprints."""
    roofs = roof_shapes(folder)
    walls = sh.STRtree(roofs)
    sea = affine_transform(port_traffic.water(harbor_osm.elements(harbor)), MATRIX)
    rail = sh.MultiLineString([stations[k] for k in TRACKS + SPURS])
    posts = sh.MultiPoint(list(mast_positions()))
    if posts.distance(rail) < 12 or posts.distance(sh.MultiLineString([stations[k] for k in ROADS])) < 6:
        raise ValueError("Review service road and track clearance at a light mast")
    pools = []
    for x, y in mast_positions():
        center = sh.Point(x + (66 if x < 412 else 0), 666 if y > 700 else 566)
        pools.append(scale(center.buffer(1), 86 if x < 412 else 130, 93 if y > 700 else 105))
    for what, body in (("rail", rail.buffer(2)), ("truck and lifts", sh.box(1050, 487, 1280, 618)),
                       ("light masts", posts), ("floodlight limits", sh.union_all(pools))):
        gap = body.distance(sea)
        clearance = body.distance(roofs[walls.nearest(body)])
        if gap < 4 or clearance < 3:
            raise ValueError(f"Review {what} shore and building margins")
        print(f"{what} minimum shore gap {gap:.2f} m, nearest roof {clearance:.2f} m")


def source(stations):
    # First table gives the start of each line and the end of the final line.
    # The following 16-bit pairs are in 5 cm steps referenced to the quay.
    offsets = [len(stations)+1]
    words = []
    for path in stations.values():
        for x, y in path.coords:
            a, b = round((x+200)*20), round(y*20)
            if not (0 <= a <= 65535 and 0 <= b <= 65535):
                raise ValueError("Out-of-range rail coordinate")
            words.append((a << 16) | b)
        offsets.append(len(stations)+1+len(words))
    values = offsets + words
    lines = ["namespace projector", "",
             "// Pier 400 geometry © OpenStreetMap contributors, ODbL 1.0.",
             "// Generated with tools/terrain/port_rail.py. See PORTRAIL.md.",
             f"priv fn portrail_paths()->[u32;{len(values)}] {{", "    ["]
    for i in range(0, len(values), 6):
        lines.append("        " + ",".join(f"0x{v:08x}" for v in values[i:i+6]) + ",")
    lines.extend(["    ]", "}", "", "// Probable mast bases measured on USDA NAIP, 2024.",
                  f"priv fn portrail_masts()->[u32;{len(MASTS)}] {{", "    ["])
    poles = [round((x+200)*20)*65536 + round(y*20) for x, y in mast_positions()]
    for i in range(0, len(poles), 6):
        lines.append("        " + ",".join(f"0x{p:08x}" for p in poles[i:i+6]) + ",")
    return "\n".join(lines+["    ]", "}", ""])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("survey", type=Path)
    ap.add_argument("--harbor", type=Path)
    ap.add_argument("--maps", type=Path)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--photo", type=Path, help="Verify the local USDA sample, fetch if absent")
    args = ap.parse_args()
    paths = measured(args.survey)
    if args.photo:
        verify_photo(args.photo)
    if args.maps or args.harbor:
        if not (args.maps and args.harbor):
            ap.error("Supply both --harbor and --maps for the clearance check")
        check(paths, args.harbor, args.maps)
    code = source(paths)
    if args.write:
        SOURCE.write_text(code)
    elif code != SOURCE.read_text():
        raise SystemExit("Survey differs from the Blood paths")
    print(f"{len(TRACKS)} loading tracks, {len(SPURS)} spurs, {len(ROADS)} service roads")
