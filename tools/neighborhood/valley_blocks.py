"""Match stored VLF1 traffic to exact neighborhood blocks. Private inputs only.

All input tables and the output ledger stay with the offline Nevada census.
The coverage test is about route geometry, before scheduling or drawing.
"""

import argparse
import csv
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path

from . import valley_flow as flow


def read_rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def pair(a, b):
    return (a, b) if a < b else (b, a)


class BlockCoverage:
    def __init__(self, blocks, load):
        self.blocks = {}
        self.source = {}
        self.size = {}
        self.ambiguous = set()
        self.matches = defaultdict(dict)
        by_way = defaultdict(list)
        for row in blocks:
            block, way, lo, hi, dirs, uses = (
                int(row[key]) for key in ("block", "way_id", "seq", "end", "directions", "uses")
            )
            if block in self.blocks or dirs not in (1, 2, 3) or uses < 0:
                raise ValueError("Invalid or duplicate block")
            self.blocks[block] = (way, lo, hi, dirs, uses)
            by_way[way].append((block, lo, hi))
        for way, entries in by_way.items():
            path = [(x, y) for _, x, y in load(way)]
            counts = Counter(pair(a, b) for a, b in zip(path, path[1:]))
            index = self.source[way] = {}
            for block, lo, hi in entries:
                if not 0 <= lo < hi < len(path):
                    raise ValueError("Block exceeds its survey track")
                size = 0
                for step in range(lo, hi):
                    a, b = path[step:step + 2]
                    if a == b:
                        continue
                    size += 1
                    key = pair(a, b)
                    if counts[key] != 1:
                        self.ambiguous.add(block)
                    elif key in index:
                        raise ValueError("Overlapping blocks on the same way")
                    else:
                        index[key] = (block, step, a)
                if not size:
                    self.ambiguous.add(block)
                self.size[block] = size

    def observe(self, edges, lane, emitted):
        """Only count nonzero source chords that reached a packet section."""
        if not emitted or not any(edge.way in self.source for edge in edges):
            return
        pos = section = 0
        for edge in edges:
            index = self.source.get(edge.way, {})
            points = list(edge.path())
            for a, b in zip(points, points[1:]):
                if a == b:
                    continue
                while section < len(emitted) and emitted[section][1] <= pos:
                    section += 1
                if section == len(emitted):
                    return
                lo, _, run = emitted[section]
                hit = index.get(pair(a, b))
                if hit and pos >= lo:
                    block, step, origin = hit
                    sign = 1 if a == origin else 2
                    if self.blocks[block][3] & sign:
                        self.matches[block].setdefault((step, sign), (lane, run))
                pos += 1

    def coverage(self, block):
        hits = self.matches.get(block, {})
        complete = 0
        if block not in self.ambiguous:
            for bit in (1, 2):
                if sum(d == bit for _, d in hits) == self.size[block]:
                    complete |= bit
        touched = len({step for step, _ in hits})
        lane, run = next(iter(hits.values()), ("", ""))
        return complete, touched, lane, run

    def export(self, output, held, prior):
        if not prior <= self.blocks.keys():
            raise ValueError("Unrecognized prior block")
        totals = Counter()
        with output.open("x", newline="") as stream:
            out = csv.writer(stream, delimiter="\t")
            out.writerow(("block", "way", "seq", "end", "dirs", "prior", "chords", "matched",
                          "complete_dirs", "ambiguous", "first_lane", "first_run", "way_decision"))
            for block, (way, lo, hi, dirs, uses) in self.blocks.items():
                full, count, lane, run = self.coverage(block)
                known = bool(uses or block in prior)
                totals["previous"] += known
                totals["added"] += bool(not known and count)
                totals["added_all_directions"] += bool(not known and full == dirs)
                totals["unmatched"] += not (known or count)
                out.writerow((block, way, lo, hi, dirs, int(known), self.size[block], count, full,
                              int(block in self.ambiguous), lane, run, held.get(way, "see segments")))
        return dict(totals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("census", "blocks", "packet", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--prior", type=Path, help="Additional verified block IDs in a TSV block column")
    args = parser.parse_args()
    prior = {int(row["block"]) for row in read_rows(args.prior)} if args.prior else set()
    uri = args.census.resolve(strict=True).as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        coverage = BlockCoverage(read_rows(args.blocks), lambda way: flow.track(db, way))
        packet, _, held = flow.build(db, partial=[], observe=coverage.observe)
    if packet.bytes() != args.packet.read_bytes():
        raise ValueError("This replay does not match the installed packet")
    print(coverage.export(args.output, held, prior))


if __name__ == "__main__":
    main()
