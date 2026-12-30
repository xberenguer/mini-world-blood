"""Optional aggregate support for unserved local streets. Offline, no traffic.

VCH1 orders rows of households, not homes within a row. The subdivision here
is a proposal. A result is neither an address nor permission to drive.
"""
from array import array
from collections import Counter, defaultdict
from dataclasses import dataclass

from .county_frontage import ENROLLED, MICRO, TOTAL, require, table
from .county_home import REST, MAPPED, NO_FRONTAGE, deficits, lookup, rank


@dataclass(frozen=True)
class HomeSupport:
    census: str
    block: int
    zone: int
    token: int
    micro: int
    households: tuple[int, ...]


def partition(units, remaining, gaps, debit):
    """Keep every competing frontage, including gated or currently held roads."""
    require(units > 0 and remaining >= 0 and debit >= 0, "bad household support")
    require(all(k > 0 and w > 0 for k, w in gaps.items()), "bad frontage")
    # A zero-use block cannot have an existing route debit. Charge all
    # prior samples to the complement, including fractional ones.
    other = units * MICRO - sum(gaps.values())
    require(other >= 0 and (other or not debit), "bad household balance")
    return deficits(remaining, {0: other, **gaps}, {0: debit})


class AnchorAudit:
    """One observer for one pinned county replay, independent of the date."""

    def __init__(self, blocks):
        self.chords = {}
        for row in table(blocks):
            if int(row["uses"]):
                continue
            for seq in range(int(row["seq"]), int(row["end"])):
                key = int(row["way_id"]), seq
                require(key not in self.chords, "duplicate local chord")
                self.chords[key] = int(row["block"])
        self.support = defaultdict(Counter)
        self.groups = defaultdict(dict)

    def front(self, census, chord, micro, route):
        block = self.chords.get(chord)
        if block is not None and micro:
            require(route is None, "already enrolled")
            self.support[census][block] += micro

    def capacity(self, zone, census, b, count, debit):
        if b.token and b.mm and count:
            group = self.groups[zone, b.token]
            require(census not in group, "duplicate census support")
            group[census] = b.units, count, debit

    def resolve(self, rows):
        """Partition the existing half-open ranges. Never recycle an exclusion."""
        # Rows are in permuted VCH1 order. Replay the existing forward
        # lookup on one full-sized row to recover each absolute position.
        # Unavailable positions stay in place, including both reserved sets.
        slots = array("I", [0]) * REST
        for index in range(ENROLLED + 64, TOTAL - 49152):
            _, pos = lookup((REST,), rank(index))
            require(not slots[pos], "repeated county slot")
            slots[pos] = index
        cursor = 0
        seen = set()
        result = []
        for (zone, token, flags, _, _), n in sorted(rows.items()):
            start = cursor
            cursor += n
            if not flags & MAPPED or flags & NO_FRONTAGE:
                continue
            key = zone, token
            require(key in self.groups and key not in seen, "unmatched mapped row")
            seen.add(key)
            for census, (units, count, debit) in sorted(self.groups[key].items()):
                gaps = self.support.get(census, {})
                shares = partition(units, count, gaps, debit)
                for block, seats in sorted(shares.items()):
                    end = start + seats
                    if block and gaps[block] >= MICRO:
                        hh = tuple(i for i in slots[start:end] if i)
                        if hh:
                            result.append(HomeSupport(census, block, zone, token, gaps[block], hh))
                    start = end
            require(start == cursor, "mapped household imbalance")
        require(seen == self.groups.keys() and cursor == TOTAL - ENROLLED, "incomplete ledger")
        return result


def review(paths, parent):
    """Require the exact parent on disk. Return private proposals only to the caller."""
    from .county_home import compile_groups, decode
    observer = AnchorAudit(paths["blocks"])
    data, _ = compile_groups(paths, observer=observer)
    require(parent.stat().st_size == len(data) and parent.read_bytes() == data, "different VCH1")
    return observer.resolve(decode(data))
