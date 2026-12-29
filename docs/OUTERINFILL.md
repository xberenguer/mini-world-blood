# Private outer infill

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798466400000,7236,1408"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-east-blocks.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-east-blocks.gif?v=28r2" alt="Long shadows move across roofs along the eastern survey boundary." width="500"></picture></a>

The public survey shows the roof pattern before the private infill is added.

This optional lots.bin adds 1,033 registered outlines to the 214,334 edition.
It replaces one VLT1 file in a private test directory. The two published
editions, download defaults and detail-layer CRC stay unchanged.

| Outlines | Spans | Ground samples | Bytes | CRC32C |
| --- | --- | --- | --- | --- |
| 215367 | 1145208 | 4789543 | 9204708 | 0x80c6f2b5 |

Decoded SHA-256 is `18146620de1ed79a98517a1ef59f8cac4b8a6c050eb50679c157b61c2cf6a608`.
Native validation checks the exact header, CRC, directory and raised spans.
Both render paths retain the 40 m search bound. Cache modes 6 and 7 distinguish
infill without and with traffic. Only mode 7 adds its traffic stencil.
On a locally prepared 20261228c site, the opt-in marker is `data-lots="lots-<decoded SHA-256>"`.
The matching worker and Blood bridge negotiate part 44. Earlier parts 24 and 32
retain their own lengths. No site marker or public release is changed here.

## Evidence and exclusions

Overture Maps Foundation 2026-12-16.0, Microsoft ML Buildings, (c) OpenStreetMap
contributors, ODbL 1.0. The offline review used ESA WorldCover 2021 and USDA
NAIP four-band acquisitions from May 16, May 19 and June 1, 2024. It retained
54 of 56 edge candidates and 113 of 929 Henderson holds. Of the 1,033 additions,
979 passed the stronger per-ring aerial screen. The other 54 have source heights,
built land and clear projected columns. Four of those lack overlapping imagery.
76 source height estimates are retained. The remaining 957 use the encoder's
zero sentinel. There are no new access, occupancy, traffic or lighting records.

The road veto covers VRD1, the expanded VST1 and all 5,811 pavement samples at
97a07c8, including wall and roof projection and a one-sample pavement buffer.
There are zero new contacts. The 406 pre-existing extended-street core samples
in 63 sections remain visible to the strict whole-pack audit.

## Offline checks

From the source root, supply the existing 214,334 file, private extension folder
(addition.wkb and heights.npy) and combined file. The command verifies the
reconstructed bytes. Add `--write` only to create a fresh file outside Git.

```sh
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
git show 97a07c8:src/outerpavement.blood | nice -n 19 "$PY" -B tools/terrain/lot_infill.py \
    "$PREVIOUS" "$EXTENSION" "$COMBINED" --pavement -
```

The [pan check](../tools/terrain/check_pan.sh) accepts `REGIONAL_DIRECTORY --infill`.
It checks three new ground heights and two vetoes before moving across joins
at winter morning, winter night and summer morning. Direct offline gallery
captures accept `--regional-infill` or `--regional-infill-details` with the
same supplemental file requirements as the corresponding homes options.

| Pan | Expected foot in world coordinates |
| --- | --- |
| 8513,3978 | 4896,2405 at 5 m |
| 13173,-3781 | 7226,-1475 at illustrative 4 m |
| 13751,-3437 | 7516,-1302 at illustrative 4 m |
| -13774,185 | -6247,508 stays empty |
| 8514,-3591 | 4897,-1379 stays empty |

Before release, compare held and moving ASCII views on the target hosts.
Check a single seasonal solar cast in daylight and its absence at night.
