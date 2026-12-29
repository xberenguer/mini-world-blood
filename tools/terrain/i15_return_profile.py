"""Rebuild the LA to Las Vegas lane and overhead profile. See I15RETURN.md."""
import argparse
from bisect import bisect_right
from collections import defaultdict
import json
import math
from pathlib import Path

from shapely import LineString, Point

if __package__:
    from . import i15_return as route
else:
    import i15_return as route


# OSM way IDs in each upper deck, NBI structure number or modeled width in m.
# © OpenStreetMap contributors (ODbL 1.0). FHWA NBI, 2025-06-20.
DECKS = [
    ((186220856,), "53 0782", "Alameda"),
    ((185937871,), "53 0392", "Cesar Chavez"),
    ((148252604, 29687770), "53 1316", "I-5"),
    ((509093873,), "53 1328", "State"),
    ((518080107,), "53 0133", "Soto"),
    ((181425665,), "53 0133", "Marengo"),
    ((181425659,), "53 0643", "Herbert"),
    ((404906517,), "53 0123", "Eastern"),
    ((31549644,), "53 1445L", "I-710 south"),
    ((31549615,), "53 1445R", "I-710 north"),
    ((13400369,), "53 0650", "Almansor"),
    ((28901332, 28314174), "53 1632", "I-605"),
    ((39495748,), "53 3026", "Baldwin Park"),
    ((402424407, 241052495), "53 1303", "Barranca"),
    ((156943002,), "53 2004G", "E10 to N57"),
    ((156943005,), "53 2006G", "N57 to W10"),
    ((172601757, 156942957), "53 2003", "SR 57"),
    ((156942990,), "53 2007F", "W10 to S57"),
    ((156942951,), "53 1999R", "SR 71 east"),
    ((475013153,), "53 0874", "Fairplex"),
    ((34398388,), "53 0851", "Dudley"),
    ((38218364, 38218361), "54 1348", "Euclid SR 83"),
    ((402936008, 1164344049), "54 1166", "Archibald"),
    ((61866402,), "54 1201L", "Haven south"),
    ((37060765,), "54 0560R", "Haven north"),
    ((37060756,), "54 0539", "Milliken"),
    ((35104904,), "54 0908G", "N15 to W10"),
    ((35104909,), "54 0910F", "S15 to E10"),
    ((35345169,), "54 0966G", "E210 to N15"),
    ((35345158, 35345160), "54 0961", "SR 210"),
    ((35345167,), "54 0961F", "W210 to S15"),
    ((35741229, 339861702), "54 0980", "Duncan Canyon"),
    ((35742116,), "54 0778", "Cajon SR 138"),
    ((35742295,), "54 1176", "Oak Hill"),
    ((693608577, 871785381), "54 1285", "Ranchero"),
    ((26427097,), "54 0665G", "N15 to N395"),
    ((35742474,), "54 0666", "Joshua"),
    ((743454925, 760450971), "54 1273", "Main in Hesperia"),
    ((35769662,), "54 0625", "Bear Valley"),
    ((226834251,), "54 1284", "Nisqualli"),
    ((35772624,), "54 0470", "Palmdale SR 18"),
    ((35772695,), "54 1118", "Roy Rogers"),
    ((82078602,), "54 0626R", "Mojave east"),
    ((161746331,), "54 0626L", "Mojave west"),
    ((42701047,), "54 0535", "Stoddard Wells"),
    ((26989312,), "54 0564", "Dale Evans"),
    ((26989259,), "54 0565", "Wild Wash"),
    ((26989133,), "54 0566", "Hodge"),
    ((123599203, 123599205), "54 1202", "Lenwood"),
    ((35776766,), "54 1173", "Barstow SR 247"),
    ((174411619,), "54 1174", "Muriel"),
    ((172444064,), "54 1175L", "I-40 west"),
    ((177581674,), "54 0545", "Main in Barstow"),
    ((26751299,), "54 0547", "Riverside"),
    ((149518850,), "54 0559", "Fort Irwin"),
    ((149701409,), "54 0628", "Calico"),
    ((172734231,), "54 0629", "First"),
    ((172734212,), "54 0631", "East Yermo"),
    ((172734210,), "54 0632", "Minneola"),
    ((172734207,), "54 0634", "Harvard"),
    ((172734180,), "54 0635", "Alvord Mountain"),
    ((172739801,), "54 0640", "Field"),
    ((172739795,), "54 0364", "Afton Canyon"),
    ((172691741,), "54 0383", "Basin"),
    ((172691750,), "54 0391", "Rasor"),
    ((172691756,), "54 0398", "Zzyzx"),
    ((25506632,), "54 0609S", "Baker off-ramp"),
    ((25507109,), "54 0610", "Baker SR 127"),
    ((25507583,), "54 0611S", "Baker on-ramp"),
    ((172566619,), "54 0338", "Halloran Springs"),
    ((25516346,), "54 0347", "Halloran Summit"),
    ((172566662,), "54 0363", "Cima"),
    ((25542379,), "54 0613", "Bailey"),
    ((172566661,), "54 0612", "Nipton"),
    ((172688391,), "54 0542", "Yates Well"),
    ((1020817094, 523565962), "I 663", "St Rose"),
    ((610426293, 197210193), "I2991", "Cactus"),
    ((39476290, 39476296), "I2802", "Silverado Ranch"),
    ((129725263, 129725256), "I 675", "Blue Diamond"),
    ((145644461, 549655316), "H 788", "Warm Springs"),
    ((310300004, 643975305), "H2915", "Sunset"),
    ((309854184, 309854182), "I1940", "Russell"),
    ((172996095,), "H2092", "Hacienda"),
    ((27831314,), "I 796R", "Tropicana flyover"),
    ((1355642931, 1452953949), 54.0, "Tropicana"),
    ((174448878, 1494470911), "H2263", "Harmon"),
]


def mainline(parts):
    """Minimize mismatched metres plus 800 m per lane-count change."""
    best = [(0, [])]
    for i in range(1, len(parts)+1):
        lengths = defaultdict(int)
        candidates = []
        for j in range(i-1, -1, -1):
            start, end, count = parts[j]
            lengths[count] += end-start
            mode = min(lengths, key=lambda n: (-lengths[n], n))
            cost = best[j][0] + 80000 + sum(lengths.values()) - lengths[mode]
            candidates.append((cost, best[j][1] + [(start, mode)]))
        best.append(min(candidates))
    return best[-1][1]


def lanes(rows, ways):
    out = []
    for stage in range(8):
        parts = []
        for (m, _, _, s, k), (end, *_) in zip(rows, rows[1:]):
            if stage != s:
                continue
            # Continuation between the two five-lane Broadway ways.
            n = 5 if k == 405180171 else int(ways[k]["tags"]["lanes"])
            start = parts.pop()[0] if parts and parts[-1][2] == n else m
            parts.append((start, end, n))
        runs = mainline(parts) if stage in (3, 5) else [(m, n) for m, _, n in parts]
        for start, n in runs:
            if not out or out[-1][1] != n:
                out.append((start, n))
    return out


def layer(way):
    return int(way["tags"].get("layer", 0))


def crossing(k, ways, rows, line, distance, lower=False):
    bridge = LineString([route.UTM.transform(p["lon"], p["lat"]) for p in ways[k]["geometry"]])
    q = bridge.intersection(line)
    if q.is_empty or not isinstance(q, Point):
        raise ValueError(f"expected one crossing on {k}")
    along = line.project(q)
    i = bisect_right(distance, along)-1
    fraction = (along-distance[i])/(distance[i+1]-distance[i])
    m = (rows[i][0]+fraction*(rows[i+1][0]-rows[i][0])) / 100
    drive = ways[rows[i][4]]
    upper, bottom = (drive, ways[k]) if lower else (ways[k], drive)
    if upper["tags"].get("bridge") not in ("yes", "viaduct") or layer(upper) <= layer(bottom):
        raise ValueError(f"wrong underpass order on {k}")
    # Direction across the crossing from local points up to 5 m either side.
    s = bridge.project(q)
    a, b = bridge.interpolate(max(0, s-5)), bridge.interpolate(s+5)
    return m, complex(b.x-a.x, b.y-a.y) / a.distance(b)


def spans(rows, ways, widths, profile):
    coords = [(e/100, n/100) for _, e, n, *_ in rows]
    line = LineString(coords)
    if not line.is_simple:
        raise ValueError("unexpected self-crossing")
    distance = [0]
    for a, b in zip(coords, coords[1:]):
        distance.append(distance[-1]+math.dist(a, b))
    # Devore controls. Our vehicle is on top of I-215 and a connector.
    for k in (123904440, 437693824):
        crossing(k, ways, rows, line, distance, lower=True)
    for keys, ref, label in DECKS:
        hits = [crossing(k, ways, rows, line, distance) for k in keys]
        m = round(sum(a for a, _ in hits)/len(hits), 2)
        vec = sum(v if (v/hits[0][1]).real >= 0 else -v for _, v in hits)
        de, dn = round(vec.real/abs(vec), 4), round(vec.imag/abs(vec), 4)
        width = widths[ref] if isinstance(ref, str) else ref
        # Ensure the full skewed deck covers nominal 3.66 m lanes plus
        # 4 m on each shoulder, with an integer redraw reach in metres.
        at = round(m*100)
        i = bisect_right(rows, (at, math.inf))-1
        heading = complex(*coords[i+1]) - complex(*coords[i])
        angle = complex(de, dn) * heading.conjugate() / abs(heading)
        count = profile[bisect_right(profile, (at, math.inf))-1][1]
        need = (1.83*count + 4 + 0.5*width*abs(angle.real))/abs(angle.imag)
        yield m, de, dn, width, max(24, math.ceil(need)), label


def generate(source, nbi):
    rows = route.vertices(route.path(*route.survey(source)))
    ways = {w["id"]: w for w in json.loads(source.read_bytes())["elements"] if w["type"] == "way"}
    fields = [f["attributes"] for f in json.loads(nbi.read_bytes())["features"]]
    widths = {t["STRUCTURE_NUMBER_008"].strip(): t["DECK_WIDTH_MT_052"] for t in fields}
    if len(widths) != len(fields) or widths.keys() != set(bridge_ids()):
        raise ValueError("check NBI structure numbers")
    profile = lanes(rows, ways)
    decks = list(spans(rows, ways, widths, profile))
    if any(a[0] >= b[0] for a, b in zip(decks, decks[1:])):
        raise ValueError("crossings out of order")
    yield "namespace projector\n"
    yield "// I15N. © OpenStreetMap contributors, ODbL 1.0. FHWA NBI, 2025-06-20."
    yield "// Rebuild with tools/terrain/i15_return_profile.py. See docs/world/I15RETURN.md."
    yield f"const RETURN_LANES:[(f64,i32);{len(profile)}]=["
    pairs = [f"({s/100:.2f},{n})" for s, n in profile]
    pairs[0] = "(0.0f64,5i32)"
    for i in range(0, len(pairs), 5):
        yield "    " + ",".join(pairs[i:i+5]) + ("," if i+5 < len(pairs) else "")
    yield "]\n"
    yield f"const RETURN_SPANS:[TripSpan;{len(decks)}]=["
    for i, (m, de, dn, width, reach, label) in enumerate(decks):
        comma = "," if i+1 < len(decks) else ""
        yield (f"    TripSpan{{metre:{m:.2f},de:{de: .4f},dn:{dn: .4f},"
               f"width:{width:.1f},reach:{reach}.0}}{comma} // {label}")
    yield "]"


def bridge_ids():
    return sorted({ref for _, ref, _ in DECKS if isinstance(ref, str)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nbi-query", action="store_true")
    parser.add_argument("osm", type=Path, nargs="?")
    parser.add_argument("nbi", type=Path, nargs="?")
    args = parser.parse_args()
    if args.nbi_query:
        print("STRUCTURE_NUMBER_008 IN (" + ",".join(f"'{k}'" for k in bridge_ids()) + ")")
    elif args.osm and args.nbi:
        print("\n".join(generate(args.osm, args.nbi)))
    else:
        parser.error("provide the two local surveys or use --nbi-query")


if __name__ == "__main__":
    main()
