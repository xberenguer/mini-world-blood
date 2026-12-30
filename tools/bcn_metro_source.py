"""Extend the dated Barcelona INSPIRE inputs to include the metropolitan area.

Use the same directories, source terms and pins as bcn_west_source. The
western building cache is a prerequisite, all raw files stay outside Git.
"""
import argparse
import hashlib
from pathlib import Path
from tempfile import TemporaryFile
import urllib.request

from bcn_west_source import BASE, HOUSES, PARTS, checked, read

PARTITIONS = {
    **PARTS,
    29: (29687390, '125da71bac56fe55e25c0b4d730867aaab444d0eec6d409776215d17b1ae9a76'),
}
RECORDS = {
    6: (859440, '375b7b3ffc2dad47e538bc0601aff241d39f8d3df6a82ec79573f9cebddc29d7'),
    7: (3787935, '7b1e92d8211a1c53baaeb0949ba26b404a66dc301dbb907703c14bd8c8397d23'),
    8: (4422588, '717634663a5b152a42fdf0f49dbf994f8029ebcffed35e3531b459085e3e0872'),
    9: (2948846, 'bc160f34c9d475e92ede1b36ef05c463d12c2c017c36b94d262bfee9d94d2d31'),
}
BOUNDS = ['bbox_min_x', 'bbox_max_x', 'bbox_min_y', 'bbox_max_y']


def verify(path, expected):
    if path.is_symlink() or path.stat().st_size != expected[0]:
        raise ValueError("incorrect source size or link")
    with path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != expected[1]:
            raise ValueError("incorrect geographic source digest")


def retrieve(out, relative, expected):
    req = urllib.request.Request(BASE + '/' + relative, headers={"User-Agent": "MiniWorldBlood/1.0"})
    with urllib.request.urlopen(req, timeout=120) as stream:
        size, sha = expected
        digest = hashlib.sha256()
        while True:
            block = stream.read(min(size+1, 1024**2))
            if not block:
                break
            size -= len(block)
            if size < 0:
                raise ValueError("oversized source")
            out.write(block)
            digest.update(block)
        if size or digest.hexdigest() != sha:
            raise ValueError("unverified metropolitan file")
    out.seek(0)


def years(stream):
    """Reduce the buildings table to the local parent join in 32k batches."""
    import pyarrow.parquet as pq
    columns = ['municipality_code', 'local_id', 'condition_of_construction',
               'construction_begin', 'current_use']
    data = bytearray()
    with pq.ParquetFile(stream) as table:
        for batch in table.iter_batches(batch_size=32768, columns=columns+BOUNDS, use_threads=False):
            a, b, c, d = [batch.column(k).to_numpy() for k in BOUNDS]
            # Outward rounding relative to the exact projected envelope.
            chosen = batch.filter((a <= 2.5618) & (b >= 1.9251) & (c <= 41.6637) & (d >= 41.2486))
            fields = [chosen.column(k).to_pylist() for k in columns]
            for city, key, state, date, use in zip(*fields):
                year = date.year if date else 0
                line = f"{city} {key} {year} {int(state == 'ruin')} {int(use == '4_2_retail')}\n"
                data.extend(line.encode('ascii'))
    return data


def fetch(west):
    """Keep one additional source file. Discard parent files as soon as reduced."""
    metro = west/'metro'
    metro.mkdir(exist_ok=True)
    for i, pin in sorted(PARTITIONS.items()):
        name = f'building_parts/part-{i:05d}.parquet'
        path = west/name
        if i == 29 and not path.exists():
            with TemporaryFile(dir=metro) as src:
                retrieve(src, name, pin)
                with path.open('xb') as out:
                    while block := src.read(1024**2):
                        out.write(block)
        verify(path, pin)
    for i, pin in HOUSES.items():
        path = metro/f'parents-{i}.txt'
        if not path.exists():
            with TemporaryFile(dir=metro) as src:
                retrieve(src, f'buildings/part-{i:05d}.parquet', pin)
                compact = checked(years(src), RECORDS[i])
                with path.open('xb') as out:
                    out.write(compact)
        verify(path, RECORDS[i])


def parents(metro):
    # Keep the temporary identifier map compact and private to ingestion.
    result = {}
    for i, pin in RECORDS.items():
        for line in read(metro/f'parents-{i}.txt', pin).splitlines():
            name, year, ruin, retail = line.rsplit(b' ', 3)
            if name in result:
                raise ValueError("duplicate parent record")
            date = int(year)
            result[name] = ((date if 1000 < date < 2100 else 0) << 2) | int(ruin) << 1 | int(retail)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('west', type=Path, help='existing west directory next to public/')
    fetch(parser.parse_args().west)
