"""Compile paired neighborhood paths for the Las Vegas desktop.

© OpenStreetMap contributors, ODbL 1.0. The offline review directory
contains OSM identities. The runtime VNH1 file has only aggregate weights,
geometry and relative time. Only Blood generates drivers, trips and light.
"""

import hashlib
import json
import os
import struct
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ..valley_roads import crc32c
from . import home_estates, home_residents, owner_checks
from .home_detours import SignalDetours
from .home_graph import AREA, inside, load, ownership
from .home_paths import BRAKE, Unresolved
from .home_reach import releases
from .housing_join import attach

HEADER = struct.Struct("<4s7I")
RECORD = struct.Struct("<IIIiiiiIII")
KNOT = struct.Struct("<iiI")
CENTRAL = (-100, 0, 1380, 832)
FRONTAGE = "3bd2ebe6efc121da8887a5b17661aa4f8338b6fd484e62398f273027ae9e47ad"
REVIEWED_PACK = "03a0aeab046a967778575d09624562e31e9945bcfb1b5c0f10cf9c587e1fabda"


def verify_file(path, expected):
    with path.open("rb") as source:
        value = hashlib.file_digest(source, "sha256").hexdigest()
    if value != expected:
        raise ValueError(f"{path.name} differs from the reviewed edition ({value})")


def network(database, owners, housing, *, checkpoints=False, residents=False):
    verify_file(owners, owner_checks.EXPECTED)
    verify_file(housing, FRONTAGE)
    with owner_checks.database(database) as db:
        # The survey itself is opened mode=ro. The graph groups the
        # source nodes in a TEMP table in memory on this connection.
        db.execute("PRAGMA query_only=OFF")
        net = load(db, ownership(owners), True, reach=True)
        net.checkpoints = home_estates.survey(net, db) if checkpoints else ()
        if residents:
            net.checkpoints += home_residents.survey(net, db)
    # Supplemental blocks keep stable routing IDs at the tail. Join frontage
    # in source order, retaining the original Block identities and indices.
    attach(sorted(net.blocks[1:], key=lambda b: (b.way, b.seq)), housing)
    return net


def hazard(points):
    if not all(inside(p, AREA) for p in points):
        raise Unresolved("outside map")
    if any(inside(p, CENTRAL) for p in points):
        raise Unresolved("dedicated plate")
    for a, b in zip(points, points[1:]):
        if (a[2] & ~BRAKE) >= (b[2] & ~BRAKE):
            raise ValueError("time not monotone")
        if a[:2] == b[:2] and not a[2] & BRAKE:
            raise ValueError("stop cue missing")
    if (points[0][2] & ~BRAKE) or (points[-1][2] & BRAKE):
        raise ValueError("invalid timing")


def route_check(net, i, a, b):
    """Confirm both directions again after any alternate route choice."""
    if abs(a[0]) != i or abs(b[-1]) != i:
        raise ValueError("wrong home block")
    if not net.potential(a[-1], False) or not net.potential(b[0], True):
        raise ValueError("lost a directed connection")
    for path in (a, b):
        if any(not net.blocks[abs(k)].dirs & (1 if k > 0 else 2) for k in path):
            raise ValueError("wrong way")
        if any(not net.permit(k, j) for k, j in zip(path, path[1:])):
            raise ValueError("turn restriction or disconnected geometry")


def reviewed_pairs(net, claimed, used):
    for graph, i, a, b in releases(net):
        yield graph, i, a, b, None
    # Only the review API can supply verified physical endpoints. The regular
    # command line and its digest check stay pinned to the existing edition.
    mouths = getattr(net, "checkpoints", ())
    if mouths:
        for i, a, b, m in home_estates.candidates(net, mouths, claimed, used):
            if i in claimed:
                raise ValueError("duplicate checkpoint home")
            yield net, i, a, b, m


def encode(net, audit):
    router = SignalDetours(net)
    directory = bytearray()
    points = bytearray()
    peak = units = 0
    status = Counter()
    used = Counter()
    candidates = set()
    print("block\troute\treason\tways_out\tways_in", file=audit)
    for graph, i, a, b, m in reviewed_pairs(net, candidates, used):
        if router.net is not graph:
            router = SignalDetours(graph)
        candidates.add(i)
        home = net.blocks[i]
        subtotal = round(home.units * 1000)
        try:
            if not subtotal:
                raise Unresolved("no local frontage estimate")
            if not 0 < subtotal <= 2000000:
                raise ValueError("unexpected household allocation")
            if m is None:
                a, b, out, ret = router.pair(a, b, hazard)
                route_check(graph, i, a, b)
            else:
                out, ret = home_estates.inside_pair(net, i, a, b, m, hazard)
        except Unresolved as failure:
            status[str(failure)] += 1
            print(i, "-", str(failure), "-", "-", sep="\t", file=audit)
            continue
        for j in a + b:
            used[abs(j)] += 1
        status["checkpoint" if m else "resident access" if home.gated else "open"] += 1
        first = len(points) // KNOT.size
        cuts = out + ret
        xs, ys, _ = zip(*cuts)
        peak = max(peak, out[-1][2], ret[-1][2])
        flags = int(home.gated or m is not None) | (int(not home.local) << 1) | (int(home.dirs != 3) << 2)
        units += subtotal
        print(
            i,
            len(directory) // RECORD.size,
            "ok",
            ",".join(map(str, a)),
            ",".join(map(str, b)),
            sep="\t",
            file=audit,
        )
        directory.extend(
            RECORD.pack(
                first,
                first + len(out),
                first + len(cuts),
                min(xs),
                min(ys),
                max(xs),
                max(ys),
                subtotal,
                round(home.population * 1000),
                flags,
            )
        )
        for x, y, t in cuts:
            points.extend(KNOT.pack(x, y, t))
    for i in range(1, len(net.blocks)):
        if i not in candidates:
            status["no paired access"] += 1
            print(i, "-", "no paired access", "-", "-", sep="\t", file=audit)
    if sum(status.values()) != len(net.blocks) - 1:
        raise ValueError("unaccounted block")
    pairs = len(directory) // RECORD.size
    knots = len(points) // KNOT.size
    offset = HEADER.size + len(directory)
    header = HEADER.pack(b"VNH1", pairs, knots, offset, peak, units, RECORD.size, KNOT.size)
    data = header + directory + points
    report = dict(
        blocks=len(net.blocks) - 1,
        paired=len(candidates),
        status=dict(status),
        used=len(used),
        metres=round(sum(net.blocks[i].length for i in used)),
        excluded_metres={key: round(v) for key, v in net.excluded.items()},
        routes=pairs,
        knots=knots,
        max_ms=peak,
        milli_units=units,
        size=len(data),
        offset=offset,
        crc32c=f"{crc32c(data):08x}",
        sha256=hashlib.sha256(data).hexdigest(),
    )
    return data, report, used


def write_private(net, dest):
    with (dest / "routes.tsv").open("x", encoding="ascii") as audit:
        data, report, used = encode(net, audit)
    if not report["routes"]:
        raise ValueError("no routes")
    if report["sha256"] != REVIEWED_PACK:
        raise ValueError(f"Unexpected neighborhood pack {report['sha256']}. Review the inputs.")
    with (dest / "blocks.tsv").open("x", encoding="ascii") as ledger:
        print("block\tway_id\tseq\tend\tdirections\tmetres\tunits\tuses", file=ledger)
        for i, block in enumerate(net.blocks[1:], 1):
            print(
                i,
                block.way,
                block.seq,
                block.seq + len(block.nodes) - 1,
                block.dirs,
                round(block.length, 3),
                round(block.units, 6),
                used[i],
                sep="\t",
                file=ledger,
            )
    with (dest / "excluded.tsv").open("x", encoding="ascii") as ledger:
        print("way_id\tseq\treason", file=ledger)
        for (way, seq), reason in sorted(net.reasons.items()):
            print(way, seq, reason, sep="\t", file=ledger)
    (dest / "neighborhood-trips.bin").write_bytes(data)
    (dest / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    return report


def main():
    parser = ArgumentParser(description=__doc__)
    for name in ("database", "owners", "housing", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if os.path.lexists(args.output):
        parser.error("choose a fresh private review directory")
    with TemporaryDirectory(dir=args.output.parent) as tmp:
        net = network(args.database, args.owners, args.housing, checkpoints=True, residents=True)
        staged = Path(tmp) / "review"
        staged.mkdir(mode=0o700)
        report = write_private(net, staged)
        if os.path.lexists(args.output):
            raise FileExistsError(args.output)
        staged.rename(args.output)
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
