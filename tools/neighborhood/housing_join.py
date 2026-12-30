"""Join private housing estimates once to disjoint, ordered road blocks."""
from dataclasses import dataclass
import re

HEADER = 'way_id\tseq\tunits\tpopulation\n'
MICRO = 1_000_000
ROW = re.compile(r'([1-9][0-9]*)\t(0|[1-9][0-9]*)\t([0-9]+\.[0-9]{6})\t([0-9]+\.[0-9]{6})')


@dataclass(frozen=True, slots=True)
class Weight:
    matched: int
    positive: int
    units_micro: int
    population_micro: int


def read_rows(stream):
    """Validate the full sorted file, including chords outside this graph."""
    if stream.readline() != HEADER:
        raise ValueError('invalid housing header')
    last = (0, -1)
    for line in stream:
        match = ROW.fullmatch(line.removesuffix('\n'))
        if not match:
            raise ValueError('invalid housing row')
        way, seq, units, population = match.groups()
        key = int(way), int(seq)
        if key <= last:
            raise ValueError('housing keys overlap or arrive out of order')
        last = key
        yield key, int(units.replace('.', '')), int(population.replace('.', ''))


def join_blocks(blocks, stream):
    """Yield one weight per block. Skip unmatched ledger rows without redistribution."""
    rows = read_rows(stream)
    row = next(rows, None)
    previous_end = (0, 0)
    for block in blocks:
        begin = block.way, block.seq
        end = block.way, block.seq + len(block.nodes) - 1
        if block.way <= 0 or block.seq < 0 or end <= begin or begin < previous_end:
            raise ValueError('road blocks must be ordered, nonempty and disjoint')
        previous_end = end
        matched = positive = units = population = 0
        while row and row[0] < end:
            key, u, p = row
            if begin <= key:
                matched += 1
                positive += int(u > 0 or p > 0)
                units += u
                population += p
            row = next(rows, None)
        yield Weight(matched, positive, units, population)
    # Do not silently accept malformed rows after the last selected block.
    for _ in rows:
        pass


def attach(blocks, path):
    """Set only units and population on a sequence of physical graph blocks."""
    blocks = tuple(blocks)
    with open(path, encoding='ascii') as stream:
        weights = list(join_blocks(blocks, stream))
    for block, weight in zip(blocks, weights, strict=True):
        block.units = weight.units_micro / MICRO
        block.population = weight.population_micro / MICRO
    return weights
