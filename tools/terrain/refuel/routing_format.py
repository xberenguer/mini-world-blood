"""Compact private station approaches. All IDs and endpoints stay traceable."""
import struct

from tools.valley_roads import crc32c
from .check import require

HEADER = struct.Struct("<4s7I")
ROW = struct.Struct("<4I6Q16I")
VERTEX = struct.Struct("<iiQI")
TAIL = struct.Struct("<I")
CITY = {"vegas": 1, "la": 2}
KIND = {"fuel": 1, "charging_station": 2}
TYPE = {"n": 1, "w": 2, "r": 3}
STOP = {"equipment_lane": 1, "station_node": 2, "canopy": 3,
        "charging_area": 4, "charging_aisle": 5, "frontage": 6}
FUEL = ("gasoline diesel octane_87 octane_89 octane_91 octane_85 octane_86 octane_88 "
        "octane_90 octane_92 octane_93 octane_95 octane_97 octane_98 octane_100 octane_80 "
        "e85 e10 biodiesel diesel_2 diesel_b diesel_b20 hgv_diesel regular midgrade premium "
        "unleaded gasoline_87 gasoline_89 gasoline_91 lpg propane cng lng lh2 biogas "
        "def adblue diesel_exhaust_fluid hydrogen 100ll electric plus").split()
SOCKET = ("nacs type1_combo chademo type1 type1_cable type2_combo type2 j1772 "
          "tesla_supercharger tesla_standard tesla_roadster nema_14_50 nema_5_15 pantograph").split()
FLAGS = ("customers destination permissive class_service hours_unverified fee authentication "
         "entry_reverse exit_reverse registered customers_on_path explicit_yes class_street").split()
CONTROL = ("stop give_way traffic_signals crossing").split()


def mask(keys, values):
    return sum(1 << i for i, key in enumerate(keys) if key in values)


def offerings(obj):
    """Only affirmative evidence on this exact object. Zero is unknown."""
    fuels = {r["product"] for r in obj.get("fuels", ())
             if r["availability"] == "yes" and r["group"] != "other_tag"}
    sockets = [r for r in obj.get("connectors", ()) if r["availability"] == "yes"]
    bits = mask(FUEL, fuels)
    watts = max((round(float(r["power_kw"])*1000) for r in sockets if r["power_kw"]), default=0)
    return bits & 0xffffffff, bits >> 32, mask(SOCKET, {r["socket"] for r in sockets}), watts


def record(route, products, start):
    city, uid = route["city"], route["station_id"]
    t = route["target"]
    eq = t["equipment"]
    arcs = route["arcs"]
    site = products[city][uid]
    unit = products[city][eq] if eq else {}
    require(route["eligibility"] == "approach" and t["terminal"] in STOP, "review path in runtime")
    require(not eq or (eq[0] == "n" and unit["station_id"] == uid), "wrong equipment")
    return (CITY[city], KIND[site["kind"]], TYPE[uid[0]], site["version"], int(uid[1:]),
            int(eq[1:]) if eq else 0, arcs[0][0], arcs[-1][0], arcs[0][5], arcs[-1][4],
            arcs[0][1], arcs[-1][1], start, len(route["vertices"]), route["stop_index"],
            STOP[t["terminal"]], mask(FLAGS, route["flags"]), *offerings(site), *offerings(unit),
            1+round(100*t["lateral_m"]) if eq else 0)


def encode(routes, products):
    records = bytearray()
    points = bytearray()
    for r in routes:
        records.extend(ROW.pack(*record(r, products, len(points)//VERTEX.size)))
        for v in r["vertices"]:
            points.extend(VERTEX.pack(*v))
    data = HEADER.pack(b"RFA1", ROW.size, VERTEX.size, len(routes), len(points)//VERTEX.size,
                       32611, 100, 0) + records + points
    return data+TAIL.pack(crc32c(data))


def decode(data):
    """Fail closed before indexing any variable-length section."""
    require(len(data) >= HEADER.size+TAIL.size, "short header")
    magic, size, stride, n, m, epsg, scale, zero = HEADER.unpack_from(data)
    require((magic, size, stride, epsg, scale, zero) ==
            (b"RFA1", ROW.size, VERTEX.size, 32611, 100, 0), "wrong format")
    base = HEADER.size + size*n
    require(n <= 65535 and m <= 130*n and base+stride*m+4 == len(data), "invalid lengths")
    require(TAIL.unpack_from(data, len(data)-4)[0] == crc32c(data[:-4]), "bad CRC32C")
    cursor, rows = 0, []
    for i in range(n):
        row = ROW.unpack_from(data, HEADER.size+i*size)
        city, kind, typ, version, uid, unit, entry, exit_way, mouth, end = row[:10]
        start, count, stop, mode, flags = row[12:17]
        require(city in CITY.values() and kind in KIND.values() and typ in TYPE.values()
                and min(version, uid, entry, exit_way, mouth, end, *row[10:12]) > 0, "bad identity")
        require(start == cursor and 5 <= count <= 130 and start+count <= m
                and 1 < stop < count-2, "bad offsets")
        require(mode in STOP.values() and (mode == 1) == bool(unit) == bool(row[-1])
                and row[-1] <= 551 and flags < (1 << len(FLAGS)), "bad terminal")
        require(flags & mask(FLAGS, {"customers", "explicit_yes", "permissive"}), "missing access")
        require(not (row[18] >> (len(FUEL)-32) or row[22] >> (len(FUEL)-32)
                     or row[19] >> len(SOCKET) or row[23] >> len(SOCKET)), "unknown product")
        require(unit or not any(row[21:25]), "unbound unit data")
        pts = [VERTEX.unpack_from(data, base+stride*j) for j in range(start, start+count)]
        require(pts[1][2] == mouth and pts[-2][2] == end, "bad portals")
        for j, (e, north, node, control) in enumerate(pts):
            require(10000000 <= e <= 90000000 and 300000000 <= north <= 450000000
                    and (node or j == stop) and control < (1 << len(CONTROL)), "bad vertex")
            require(not j or (e, north) != pts[j-1][:2], "collapsed vertex")
        rows.append((row, pts))
        cursor += count
    require(cursor == m, "unreferenced points")
    return rows
