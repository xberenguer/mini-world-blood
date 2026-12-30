"""Export or verify a private directional ownership screen from existing inputs."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from .owner_checks import (APPROVED_ACCESS, EXPECTED, HEADER, database, missing_side,
                           targets, verify_table)
from .owner_geometry import MIN_METRES, delta, fractions, merge_ranges, split_owner, warnings
from .owner_packs import Index, Pack, registrations
from .owner_replay import assignments, survey, track


def disposition(dirs, mask, held):
    """Screen before considering any trip. 'unclaimed' grants no permission."""
    if not 0 <= dirs <= 3 or not 0 <= mask <= 3 or mask & ~dirs or held not in (0, 1):
        raise ValueError("invalid direction mask or hold")
    if held or not dirs:
        return "hold"
    if mask == dirs:
        return "existing"
    return "partial-review" if mask else "unclaimed"


def classify(index, inactive, visits, proofs, seq, a, b, *, access, dirs, bridge,
             lane_radius, reserved):
    """Only a verified packet interval with the right grade and scope can set a bit."""
    mask = 0
    issues = {"city-reserved"} if reserved else set()
    notes = []
    length = abs(delta(a, b))
    if not length:
        issues.add("zero-length")
    skip = set()
    for sign, bit in ((1, 1), (-1, 2)):
        proof = proofs.get((seq, sign))
        if proof is None:
            if (seq, sign) in proofs:
                issues.add("unresolved-edge")
            continue
        rid, lo, hi, how = proof
        spans, booked, grades = split_owner(index.vfo.path(rid), lo, hi, sign, a, b)
        if not spans and not booked:
            continue
        skip.add(sign)
        prefix = ("+" if sign == 1 else "-") + f"F{rid}:{lo}-{hi}"
        if how:
            prefix += "/" + how
        if booked:
            issues.add("reserved")
            notes.append(prefix + "!" + fractions(booked))
        if not spans:
            continue
        note = prefix + "@" + fractions(spans)
        coverage = length * sum(end-start for start, end in spans)
        if rid in inactive or not index.vfo.scheduled(rid):
            issues.add("inactive")
        elif not dirs & bit or access not in APPROVED_ACCESS:
            issues.add("access")
        elif grades != {bridge}:
            issues.add("grade")
        elif coverage <= MIN_METRES:
            issues.add("short")
        else:
            mask |= bit
            if rid in visits:
                note += "/visits"
        if spans != [(0., 1.)]:
            issues.add("partial")
        notes.append(note)

    # VUC1 admits named ranks 3-5 only. A displaced lane close to a
    # rank-1 target is a review trigger, never registration evidence.
    if length and len(skip) < 2:
        near = defaultdict(list)
        for sign, label, rid, reason, f in warnings(index, a, b, bridge, lane_radius, skip, inactive):
            issues.add(reason)
            if not dirs & (1 if sign == 1 else 2):
                issues.add("direction-conflict")
            near[sign, label, rid].append(f)
        for (sign, label, rid), spans in sorted(near.items()):
            prefix = "?+" if sign == 1 else "?-"
            notes.append(f"{prefix}{label}{rid}@" + fractions(merge_ranges(spans)))
    return mask, int(bool(issues)), "|".join(notes + sorted(issues))


def write_table(db, index, inactive, visits, root, table):
    assigned, short = assignments(db, root, index)
    ways, chords, metres = defaultdict(set), Counter(), Counter()
    with table.open("x", encoding="ascii", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(HEADER)
        for wid, _, tags, access, dirs, n, reserved in targets(db):
            points = track(db, wid)
            if len(points) != n:
                raise ValueError("incorrect census vertex count")
            bridge = tags.get("bridge", "no") not in ("no", "false", "0")
            radius = survey.road.width(tags, 1)[0] / 20 + 1.025
            proofs = assigned.pop(wid, {})
            for i, (p, q) in enumerate(zip(points, points[1:])):
                a, b = p[1:], q[1:]
                mask, held, notes = classify(
                    index, inactive, visits, proofs, i, a, b, access=access, dirs=dirs,
                    bridge=bridge, lane_radius=radius, reserved=reserved)
                if mask or held:
                    writer.writerow((wid, i, mask, held, notes))
                if disposition(dirs, mask, held) == "partial-review":
                    sign, reason = missing_side(tags, dirs, mask)
                    if (wid, i, sign) in short:
                        reason = "short-chain"
                    key = (reason, "forward" if sign > 0 else "backward")
                    ways[key].add(wid)
                    chords[key] += 1
                    metres[key] += abs(delta(a, b))
    if assigned:
        raise ValueError("incomplete source join")
    return [(*key, len(ways[key]), chords[key], round(metres[key], 3))
            for key in sorted(chords)]


def destination(path):
    parent = path.parent.resolve(strict=True)
    if not parent.is_dir() or any((p / ".git").exists() for p in (parent, *parent.parents)):
        raise ValueError("use an existing private directory outside source control")
    if os.path.lexists(path):
        raise FileExistsError("output already exists")
    return parent / path.name


def run(args):
    output = destination(args.output) if args.output else None
    vfo, vuc = Pack(args.vfo, True), Pack(args.vuc, False)
    inactive, visits = registrations(args.runtime, vfo)
    with database(args.database) as db:
        if output is None:
            return verify_table(db, vfo, inactive, args.check), []
        with TemporaryDirectory(dir=output.parent) as folder:
            root = Path(folder)
            table = root / "owner.tsv"
            risk = write_table(db, Index(vfo, vuc), inactive, visits, root, table)
            counts = verify_table(db, vfo, inactive, table)
            table.chmod(0o600)
            os.link(table, output)
            return counts, risk


def parser():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--database", type=Path, required=True, help="finalized census SQLite")
    ap.add_argument("--vfo", type=Path, required=True, help="registered regional direction packet")
    ap.add_argument("--vuc", type=Path, required=True, help="registered original-city direction packet")
    ap.add_argument("--runtime", type=Path, required=True, help="directory of rimaccess.blood and rimvisit.blood")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--output", type=Path, help="new private TSV outside the repository")
    group.add_argument("--check", type=Path, help="verify an existing private TSV without exporting")
    return ap


def main():
    ap = parser()
    args = ap.parse_args()
    try:
        counts, risk = run(args)
    except (ValueError, OSError, sqlite3.Error) as exc:
        ap.error(str(exc))
    print(" ".join(f"{k}={v}" for k, v in counts.items()))
    for reason, side, ways, chords, metres in risk:
        print(f"{reason} missing={side} ways={ways} chords={chords} metres={metres:.3f}")
    print("sha256", EXPECTED)


if __name__ == "__main__":
    main()
