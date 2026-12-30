# Offline street ownership screen

Use this step after the [road census](README.md). It identifies existing
directional coverage so a neighborhood planner can avoid booking the same
road twice. It cannot establish demand, legal access or a permitted turn.
It has no runtime or network component.

## Required inputs

Use Python 3.11 or newer with the census dependencies. Run from the project
root with the existing census package, regional road tools and city traffic
generator available. The modules here extend that package and do not
replace its initializer, schema, README or verifier.

Supply each input explicitly.

- `--database` is a finalized census SQLite file. Generate it separately
  with `tools.neighborhood.census` if it does not exist. The ownership
  commands never open a PBF or ingest an extract. Close writers and finish
  any WAL checkpoint first.
- `--vfo` and `--vuc` are the independently prepared regional and
  original-city traffic packets, respectively. See the [regional](../../docs/REGIONALTRAFFIC.md)
  and [city](../../docs/CITYTRAFFIC.md) preparation notes. Neither packet
  can be derived from the census alone.
- `--runtime` is the source directory containing `rimaccess.blood` and
  `rimvisit.blood`. The reader checks their digests and reads the exclusion
  and visit registrations as text. It does not run Blood.
- Use a private destination outside source control on a filesystem with
  hard links. The parent must exist and the output must be new.

Use the same reviewed edition for every input. The reader validates the
census topology and logical fingerprint in one read-only transaction,
checks both packet hashes and the two registration sources, then checks
the output against the reviewed digest. Missing or changed inputs fail
closed. An updated survey or registration needs a separate review.

## Commands

Set the shell variables below to your own input and output paths.

```sh
python -m unittest tools.neighborhood.test_ownership

python -m tools.neighborhood.ownership \
    --database "$CENSUS" --vfo "$VFO" --vuc "$VUC" --runtime src \
    --output "$LEDGER"

python -m tools.neighborhood.ownership \
    --database "$CENSUS" --vfo "$VFO" --vuc "$VUC" --runtime src \
    --check "$LEDGER"
```

Tests use synthetic packets and geometry. They require the Python modules
but no private data. The export replays the source graph and verifies
the staged result before installing the file without replacement.
The check command validates an existing ledger without exporting. Both
report aggregate counts only. The exporter also separates missing
directions by cause. The spatial index is in memory. Temporary survey
records stay under the private output parent and are removed on exit.
Keep the database, packets, ledger and all intermediate records private.
Survey attribution belongs to OpenStreetMap contributors under ODbL 1.0.

## Read the ledger

The ASCII TSV has one header and is ordered by `(way_id, seq)`. Join the
two original vertices at zero-based `seq` and `seq + 1` on the same way.
Use shared node IDs for connectivity. Never infer a junction from a
projected crossing.

| Column | Meaning |
| --- | --- |
| way_id | Original census way identifier |
| seq | Start vertex of the source chord |
| mask | Bit 1 covers increasing source order, bit 2 decreasing order |
| held | Withhold the whole chord from new allocations when set |
| notes | Signed packet proofs, fractional limits and review reasons |

In a proof, `+F` or `-F` precedes the regional route number. A colon
separates the route from its first and last packed knot indices. The
interval after `@` is in increasing source order even for a reverse
route. A comma separates intervals. `!` marks reserved coverage, `?`
a geometric warning, and `|` separates notes. `edgefit` means exact
boundary reconstruction. `visits` identifies a transfer of existing
slots. The mask uses unrounded active overlap strictly above 0.7 ground
metres. Do not repeat this decision using printed fractions.

Call `ownership.disposition(dirs, mask, held)` after validating the
ledger. Census `dirs` describes the access scope of a source way.
It is not approval to drive through a gate or intersection.

1. Honor a hold first. A full mask can coexist with a hold on a partly
   clipped chord. Preserve its existing owner.
2. A nonzero mask equal to the source direction bits is already covered.
3. For `partial-review`, keep the existing direction and withhold the
   complement. Do not start a second two-way roster or infer an opposite
   through movement. A turn-only approach needs the observed arrows,
   connected exit, lane geometry and applicable restrictions. A short
   connector needs an admissible incoming and outgoing path and a ticket
   transferred from that path. Never create a departure just to fill it.
4. An omitted row has mask and held both zero. `unclaimed` still needs
   access, resident scope, passage, restrictions, other traffic layers
   and independent trip evidence. Never use an absent or failed ledger
   as a set of empty roads.

## Evidence and regression

The replay uses the existing way selector, directional rules, junction
locks and curve fitter. Full chains require an entry key and every
ordered Q64 knot. At the outer census edge only unique matches between
observed vertices with identical intervening knots qualify. Regional
ownership excludes the city rectangle, withheld chords and inactive
directions. VUC1 stores shifted through lanes on named ranks 3 to 5.
The three target classes are rank 1. A nearby lane can trigger a review
but cannot grant an ownership bit.

The reviewed edition covers 300,786 source chords. The ledger has 120,973
rows, 229,630 active direction bits and 758 holds. Only 19 unheld chords
on 12 ways have a nonempty strict subset of their direction bits. Of
these, 16 have turn-only arrows in the other direction and three belong
to chains shorter than the regional exporter's 10 m minimum. The passage
and restriction counts identify records to inspect. A relation referencing
a way does not by itself prohibit a particular movement.
