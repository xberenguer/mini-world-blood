"""Read-only content check for the pinned neighborhood survey."""
from argparse import ArgumentParser
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import sqlite3

from .census import compact, validate

EXPECTED = "b38278fb107b63fc88477a76cc2daa42198641352b54664448ec635ac7644b60"
TABLES = (
    ("meta", "key"), ("ways", "id"), ("nodes", "id"),
    ("way_nodes", "way_id,seq"), ("turns", "id"), ("passage", "node_id")
)


def fingerprint(db):
    """Hash logical rows, independent of SQLite page layout and engine versions."""
    digest = sha256()
    version, = db.execute("PRAGMA user_version").fetchone()
    digest.update(f"version {version}\n".encode())
    for table, key in TABLES:
        digest.update(f"{table}\n".encode())
        for row in db.execute(f"SELECT * FROM {table} ORDER BY {key}"):
            if table == "meta" and row[0] in ("sqlite", "osmium"):
                continue
            if table == "ways":
                row = (*row[:-3], *(round(x*1000) for x in row[-3:]))
            digest.update(compact(row).encode("utf-8"))
            digest.update(b"\n")
    return digest.hexdigest()


def verify(path):
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        validate(db)
        actual = fingerprint(db)
    if actual != EXPECTED:
        raise ValueError(f"unexpected census content {actual}")
    return actual


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    args = parser.parse_args()
    try:
        print(verify(args.database))
    except (ValueError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
