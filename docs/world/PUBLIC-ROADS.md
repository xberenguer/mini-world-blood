# Two optional road files for another Mac or Linux desktop

The [December 30, 2026 release](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-public-roads-20261230)
contains two historical numerical layers. They add opposing freeway geometry and
count-supported local traffic. Vehicle motion is simulated. Neither file contains
individual vehicle reports, artwork, a save or credentials.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `opposite.bin` · OPP2 | 98,712 | `51816881557f0e04d6271df279627398b8ee37e7cd1438959a87ff83e12472d9` |
| `city-traffic.bin` · VUC1 | 395,348 | `ef65531bd7ab5f3e82076a0c96ebc55434e39dc20eafebf6581b79c519eef6af` |

## Install or verify

From the repository root, point `DATA` at a prepared **staging** directory
outside Git. Keep your current installation intact. Use Python 3.9 or newer.
The [installer](../../tools/terrain/public_roads.py) requires no key.

```sh
python3 -IB tools/terrain/public_roads.py "$DATA"
python3 -IB tools/terrain/public_roads.py --verify "$DATA"
```

For offline transfer, copy the two files from a previously verified folder
using `python3 -IB tools/terrain/public_roads.py --source "$SOURCE" "$DATA"`.
Both offline commands run without a network request. The installer checks both
files before linking either name and never replaces an existing file. It
accepts an already matching pair. A partial pair, older edition, unreadable
file or symlink stops installation. Use a separate local directory on a
filesystem supporting hard links. After interruption, verify the pair again.

The [drive survey](DRIVE-SURVEY.md) supplies I15B and TRS1. I15N enables the
[Devore split](DEVORE.md). VUC1 needs the matching city registration and
sunlight layers. The [desktop checks](../ROADCHECKS.md) still apply before
promotion. The installer only stages the two named files. It never launches
or updates a running desktop.

## Source notice

* [OPP2](OPPOSITE.md) uses U.S. Census Bureau
  [2026 TIGER/Line All Roads](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/)
  for Clark, San Bernardino and Los Angeles counties, registered to the
  public Mojave drive survey.
* [VUC1](../CITYTRAFFIC.md) is a derivative database ©
  [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  available under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
  It uses the December 26, 2026 Nevada extract,
  [NDOT TRINA](https://gis.dot.nv.gov/trina/) 2025 annual average daily traffic
  and [FHWA TMAS](https://www.fhwa.dot.gov/policyinformation/tables/tmasdata/)
  2025 hourly profiles. These support modelled traffic on 40 named streets.

Run the [offline tests](../../tools/terrain/test_public_roads.py) with
`python3 -IB tools/terrain/test_public_roads.py "$DATA"`. They read just the
two verified files and exercise failures in disposable directories.
