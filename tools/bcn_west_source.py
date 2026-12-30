"""Offline western Barcelona and neighboring municipalities building inputs.

Source: Direccion General del Catastro, Spain. Derived, unofficial geographic
data. See docs/BARCELONA-WEST.md for attribution and the dated conversion.
Only numeric fields and geometry go into the renderer. Keep all intermediate
data, including cadastral keys, outside version control.
"""
from argparse import ArgumentParser
import hashlib
import io
from pathlib import Path
import urllib.request

BASE = ("https://huggingface.co/datasets/hsilvosa/spanish-cadastre/resolve/"
        "a2e6b5aaab57d3cc2a48b571d151b2a1ab77c0aa/data")

# Centre 41.387 N, 2.170 E. Outward-rounded filter in geographic degrees.
# A second, exact test in the city projection rejects boundary straddlers.
FILTER = [('bbox_min_y', '<=', 41.4723), ('bbox_min_x', '<=', 2.2343),
          ('bbox_max_y', '>=', 41.3132), ('bbox_max_x', '>=', 2.0475)]
PARTS = {
    21: (30447730, 'e13e1e6e57b978d6a7daa73cad273c2507201604197dd1a82fb2eb0de55ba128'),
    22: (29395116, '9f3b3fd09fe462903941cac57ca8fddc8dc7c6e178652f310efa5165b68d7bba'),
    23: (29544009, '994537e329b0cf5fe3d392530377560cb1a85aad4c85a232d5d6d17b56c7b130'),
    24: (29865576, 'e1cca95dc34c08de469cb580cffe28c1c68f60d8bd5ac87b15a5d7df0bf81d53'),
    25: (29725727, '4bc557ba59902926a9d79d9787cd1865df98551fe36a696a20023eb7847a59bb'),
    26: (28017710, '60e1b471ee70998f52a921bf990800c59bddba54a4441fa1b4a5a66111e63621'),
    27: (29876130, '7d911790393c7efc2d5e9526688425e41380fffd150f7379a83655f1c56a3057'),
    28: (28926854, '0ba98bec007a24f5b5f9f0f0bd3688cbea2ce402685560b70017666540ee4ba5'),
    30: (30484242, 'e6a405aa12fae60fb21cc66a73551e1d7b0a485628acfb807855e93b0f36260a'),
    31: (30768021, '103b91117885255c57b7b2ca894fad838cce3d804b7f5aea0b34bf0883c73f64'),
}
HOUSES = {
    6: (82211832, 'ff1ec56b150a28f7b7d6dc401328c01ce1efae26e5b99f27eba3c40d1661c5f2'),
    7: (71335387, '204189a8a1ec60bbd7f440e3768f1ac78f6bee12119d392b5d4bea7e42c1b942'),
    8: (72494094, '6abf5266193b1b8f1714e4c422da2a6f395d92cc3cfdfbe7dc61201a19ab1936'),
    9: (64541613, 'b1a1e7609cc84a99daee106bf3ac95f3d40608adf45efbeccd096b6f492b0369'),
}
RECORDS = {
    6: (169029, 'c27727f5f0c23793586bfa24df2843211651d538e6e71e6285ed768e58530eef'),
    7: (549993, 'd3940bc1d3efab5c2b09700b825447f3813b5d847067bc113789d6526ee9b58c'),
    8: (736809, '2936fe5c5e4717ae7f543e316484b15e549b64d74f9c5947d0c55a01f802cbf4'),
    9: (2095770, '0b7e722d4aee01bdc76b08d95c8c89d86cbf2c3b1b7ef990710a6aeff870de59'),
}


def checked(data, expected):
    size, sha = expected
    if len(data) != size or hashlib.sha256(data).hexdigest() != sha:
        raise ValueError("unrecognized cadastral input")
    return data


def read(path, expected):
    if path.is_symlink() or path.stat().st_size != expected[0]:
        raise ValueError("invalid cadastral file")
    return checked(path.read_bytes(), expected)


def download(relative, expected):
    req = urllib.request.Request(BASE + '/' + relative, headers={"User-Agent": "MiniWorldBlood/1.0"})
    with urllib.request.urlopen(req, timeout=120) as stream:
        return checked(stream.read(expected[0]+1), expected)


def _table(raw, columns):
    import pyarrow.parquet as pq
    return pq.read_table(io.BytesIO(raw), columns=columns, filters=FILTER, use_threads=False)


def _years(raw):
    cols = ['municipality_code', 'local_id', 'condition_of_construction', 'construction_begin',
            'current_use']
    table = _table(raw, cols)
    out = []
    for city, ref, state, date, use in zip(*(table[k].to_pylist() for k in cols)):
        year = date.year if date else 0
        out.append(f"{city} {ref} {year} {int(state == 'ruin')} {int(use == '4_2_retail')}\n")
    return ''.join(out).encode('ascii')


def fetch(folder):
    """Download one verified part at a time. Parent records are reduced in RAM."""
    (folder/'building_parts').mkdir(parents=True, exist_ok=True)
    for i, expected in PARTS.items():
        name = f'building_parts/part-{i:05d}.parquet'
        path = folder/name
        if path.exists():
            read(path, expected)
        else:
            data = download(name, expected)
            with path.open("xb") as dest:
                dest.write(data)
    for i, expected in HOUSES.items():
        path = folder/f'years-{i}.txt'
        if path.exists():
            read(path, RECORDS[i])
        else:
            data = download(f'buildings/part-{i:05d}.parquet', expected)
            compact = checked(_years(data), RECORDS[i])
            with path.open("xb") as dest:
                dest.write(compact)


def parents(folder):
    """Use municipality-qualified identifiers only for the local join."""
    result = {}
    for i, expected in RECORDS.items():
        data = read(folder/f'years-{i}.txt', expected)
        for row in data.decode('ascii').splitlines():
            city, name, year, ruin, retail = row.split()
            if (city, name) in result:
                raise ValueError("duplicate parent")
            y = int(year)
            result[city, name] = (y if 1000 < y < 2100 else 0, int(ruin), int(retail))
    return result


def parts(folder, i):
    source = read(folder/f'building_parts/part-{i:05d}.parquet', PARTS[i])
    columns = ['municipality_code', 'local_id', 'floors_above_ground', 'geometry']
    table = _table(source, columns)
    return tuple(table[k].to_numpy() for k in columns)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('west', type=Path, help='scratch directory next to public/')
    fetch(parser.parse_args().west)
