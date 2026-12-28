"""Rebuild the schema 2 regional traffic reservations from an external survey.

Offline tool only. © OpenStreetMap contributors, ODbL 1.0.
"""
import argparse
import hashlib
import json
from pathlib import Path

from outer_network import directions, records

CLOCK = 1798320081
SURVEY = "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25"
DIGEST = {
    "v1": "ae4e9bc6dd1ddb24d975587916506a371f3eb320b1766517ba305d0fd7d9c599",
    "v2": "5541959af942379b390e4235b21dd41b57831eb7ffe5c4f85508cbf3fabc22ac",
}
WAY_COUNT = 39368

# Ordered through ways, both directions. The two Alexander bridge paths
# rejoin their shared approaches. Retain both exported inner arms.
BELT = ((663984376, 1021063760, 665227507),
        (145182509, 829620720, 1339825519, 663990935))
ALEXANDER = (191520736, 640084627, 640084622, 640084624, 640084623,
             98412965, 98412963, 640084626, 27631334, 685128075)
COLLEGE = ((38076740, 700846870, 27696758, 700846873, 27696757, 27696753, 700848479, 700848480),
           (700850924, 700850925, 27696755, 27696754, 700846872, 27696756, 700846871, 27696759))
EXIT20 = (1442039443, 14279357)


def families(profile):
    if profile not in DIGEST:
        raise ValueError("unknown owner profile")
    result = dict.fromkeys(BELT[0] + BELT[1], 1)
    result.update(dict.fromkeys(ALEXANDER, 2))
    result.update(dict.fromkeys(COLLEGE[0] + COLLEGE[1], 4))
    if profile == "v2":
        result.update(dict.fromkeys(EXIT20, 4))
    return result


# First and last cuts on each carriageway. Ordered node IDs plus the
# dimensionless fractional part of the reviewed station on that edge.
# Other edges use integer endpoints. Never round the fractions for display.
BOUNDS = (
    ((1586240266, 1586240350, .571189274959512), (9417466518, 1586240968, .5088161971409976)),
    ((1586240990, 7743349833, .503878375994109), (1586240386, 1586240336, .4197899486408758)),
    ((137407285, 264159132, .4144719412957431), (137407364, 448037712, .7628230918890804)),
    ((5823782190, 5823782191, .4943576473559723), (137100382, 137406967, .48269996568463586)),
)


def select(stream, profile):
    """Keep only the reviewed ways. Never infer ownership from a road name."""
    family = families(profile)
    rows = {}
    count = 0
    for way, rank, tags, track in stream:
        count += 1
        if way in (650732266, 1311665984):
            raise ValueError("unexpected additional Alexander arm")
        if way not in family:
            continue
        if way in rows:
            raise ValueError(f"duplicate owner way {way}")
        if family[way] == 4 and tags.get("lanes") != ("1" if way in EXIT20 else "3"):
            raise ValueError(f"College lane count changed on {way}")
        rows[way] = (rank, tags, track)
    if family.keys() - rows.keys():
        raise ValueError(f"missing owner ways {sorted(family.keys() - rows.keys())}")
    if count != WAY_COUNT:
        raise ValueError("unexpected survey way count")
    return rows


def station(track, bound):
    a, b, fraction = bound
    matches = [i for i, (p, q) in enumerate(zip(track, track[1:]))
               if (p[0], q[0]) == (a, b)]
    if len(matches) != 1 or not 0 < fraction < 1:
        raise ValueError(f"invalid or ambiguous boundary {a} to {b}")
    return matches[0] + fraction


def encode(edition, rows, profile):
    family = families(profile)
    if rows.keys() != family.keys():
        raise ValueError("wrong owner selection for profile")
    if (edition["clock"], edition["sha256"], edition["totals"]["ways"]) != (CLOCK, SURVEY, WAY_COUNT):
        raise ValueError("unreviewed survey edition")
    limits = {w: [0, len(rows[w][2]) - 1] for w in family}
    for chain, (first, last) in zip(BELT + COLLEGE, BOUNDS, strict=True):
        for a, b in zip(chain, chain[1:]):
            if rows[a][2][-1] != rows[b][2][0]:
                raise ValueError(f"broken carriageway join {a} to {b}")
        limits[chain[0]][0] = station(rows[chain[0]][2], first)
        limits[chain[-1]][1] = station(rows[chain[-1]][2], last)
    if profile == "v2":
        # Both complete ramp ways, including the terminal fade. The two
        # outgoing turns start at the final pin and stay outside ownership.
        a, b = (rows[w][2] for w in EXIT20)
        if (a[0] != rows[700848479][2][-1] or a[-1] != b[0] or
                (a[0][0], a[-1][0], b[-1][0]) != (137407348, 2189428346, 3897996577)):
            raise ValueError("Exit 20 fork or terminal changed")
        if rows[700848479][1].get("turn:lanes") != "none|none|through;slight_right":
            raise ValueError("Exit 20 approach changed")
    ways = []
    for w in sorted(family):
        rank, t, track = rows[w]
        ways.append([w, family[w], rank, t["highway"], t.get("layer", "0"),
                     t.get("bridge", "no"), list(directions(t)), *limits[w], track])
    doc = dict(schema=2, clock=CLOCK, sha256=SURVEY, ways=ways)
    data = (json.dumps(doc, separators=(",", ":")) + "\n").encode("ascii")
    if hashlib.sha256(data).hexdigest() != DIGEST[profile]:
        raise ValueError("owner geometry, tags or rules changed, review reservations")
    return data


def generate(directory, profile):
    edition = json.loads((directory / "edition.json").read_bytes())
    return encode(edition, select(records(directory, "ways"), profile), profile)


def relative(text):
    path = Path(text)
    if path.is_absolute():
        raise argparse.ArgumentTypeError("use a relative path")
    return path


def save(directory, data, profile):
    root = directory.resolve()
    project = Path(__file__).resolve().parent.parent
    if root.is_relative_to(project) or any((p / ".git").exists() for p in (root, *root.parents)):
        raise ValueError("store generated survey data outside the project and Git")
    if hashlib.sha256(data).hexdigest() != DIGEST[profile]:
        raise ValueError("unverified output")
    with (root / "owners.json").open("xb") as output:
        output.write(data)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=relative, help="external survey directory")
    cli.add_argument("--profile", choices=DIGEST, required=True,
                     help="v1 through traffic, v2 includes the northbound Exit 20 fork")
    cli.add_argument("--write", action="store_true", help="create owners.json beside ways.jsonl")
    args = cli.parse_args()
    try:
        data = generate(args.directory, args.profile)
        if args.write:
            save(args.directory, data, args.profile)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        cli.error(str(exc))
    print("created" if args.write else "verified", len(data), "bytes", DIGEST[args.profile])


if __name__ == "__main__":
    main()
