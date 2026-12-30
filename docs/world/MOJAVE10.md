# Checking the Mojave at 10 metres

The native regional camera can replace its close slope lighting with a
small, optional 10 m elevation survey. The first build covers **15 of
1,920 sections**. It includes a continuous run from the Panamint side
of Death Valley across the basin to the Black Mountains, a five-section
east-west strip near the Sheephole Mountains and an I-15 crossing.
All sections are 8 by 8 km. The renderer uses the
[25 m layer](MOJAVE25.md) elsewhere. No new download starts in the
desktop, browser, Earth camera or drive.

## Coverage

The [audit](../../tools/check_mojave_pages.py) decodes the whole
384 by 320 km rectangle. These figures use projected area in UTM
zone 11N. Each valid centre counts for one cell of the named size.
The counts describe the elevation inputs. Lighting also needs adjacent
heights and a supported surface.

| Measure | Result |
| --- | ---: |
| Entire survey | 122,880 km² |
| Inside the sparse 512 m drive tile inventory | 1,840.25088 km² |
| Outside that inventory | 121,039.74912 km² |
| Sections entirely outside the drive tiles | 1,819 |
| 25 m sections complete / partial / empty | 1,865 / 22 / 33 |
| Valid 25 m sites | 192,205,067 of 196,608,000 |
| 25 m voids on 10 m WorldCover water / unclassified / other | 4,400,067 / 2,866 / 0 |
| First 10 m build, area including voids | 960 km² |
| Valid 10 m sites | 9,563,890 of 9,600,000 |
| 10 m valid footprint | 956.389 km², 0.7783% of the rectangle |
| 10 m valid footprint in 14 wholly off-drive sections | 892.389 km² |

The drive inventory measures the reach of a particular road dataset.
There may be other roads in the mountains and valleys. Neither the
source selector nor the elevation sampler considers distance to a road.
All 25 m voids fall on 200 m cells classified as water. The independent
[ESA WorldCover 2021](MOJAVECOVER-NOTICE.md) check uses the 10 m class
at each void. Keep the unclassified count separate. No height is filled
from that land cover check.

## Try a native frame

In a fresh directory containing the verified `mojave.bin`,
`mojave-relief.bin`, `mojave-25m.bin` and `mojave-10m.bin`, run one of
these commands with the projector's absolute path. The units after
UTC milliseconds are easting, northing and metres per working sample.
Each command writes `mojave.ppm`. Keep frame outputs outside the repo.

```sh
"$projector" --mojave-view 1798480800000 500000 4020000 8
"$projector" --mojave-view 1798480800000 512000 4021300 8
"$projector" --mojave-view 1798480800000 516800 4021600 8
"$projector" --mojave-view 1798480800000 633307 3788310 8
"$projector" --mojave-view 1798480800000 582598 3901093 8 --roads
```

For the road view add `mojave-network.bin`. For the full colour comparison
also include `mojave-material.bin` and `mojave-cover.bin` in both runs.
Repeat in a second directory without the 10 m file. At the first camera
the frame crosses the 117° W sheet join. At the third camera compare
8, 12, 19, 20 and 25 m. The 10 m weight reaches zero at 20 m, and is
full at 10 m and closer. Across a missing page it fades over 256 m.
Valid neighbouring pages share 96 identical border rows or columns.
A spot readout from another camera still reports its own survey.

The local 10 m incidence replaces the previous relief correction under
the same 200 m horizon. The 400 m near-shadow search stops at missing
terrain. City, ice, water and disputed cells retain their earlier
treatment. The optional pack has no effect at night. A bad pack falls
back to the prior layer. The camera allocates up to 5,529,600 lighting
bytes on demand, plus tags and the 9,316,556-byte survey. Moving within
a lit 1.6 km block reuses those samples at the same time.

## Rebuild and check

Use the Python dependencies in [the 25 m guide](MOJAVE25.md#rebuild-outside-git).
Set `cache` and `out` to fresh directories outside Git. The two commands
with `--download` below allow network access. The proof uses 97 native
blocks, 19 pinned HTTP ranges totalling 148,644,301 bytes plus metadata.
The full planning command checks 22 source directories without requesting
elevation ranges. Its 546 unique ranges total 3,963,068,628 bytes.
Planning all addresses does not establish valid elevation coverage.

```sh
mkdir -p "$cache" "$out"
export PROJ_NETWORK=OFF
python3 -B tools/test_mojave_pages.py
python3 -B tools/pack_mojave_pages.py "$cache" --proof --download --output "$out/mojave-10m.bin"
python3 -B tools/pack_mojave_pages.py "$cache" --plan-all --download
blood test -k MJT1 -k MJF2 -k MJR1 --release --guard
```

The [packer](../../tools/pack_mojave_pages.py) refuses to replace
existing results. Repeat without `--download` to use cached sources.
Use `--metadata DIR` to reuse pinned `SHEET/head.tif` and `SHEET/meta.xml`
files and `--black DIR` to reuse the [pilot](MOJAVEFINE.md) native blocks.
Use repeatable `--page COL ROW` instead of `--proof` to cost or encode
other sections. Omitting `--output` only prints a plan. By default
the packer allows 160 MiB in new range payloads and 16 MiB in output.
Only the known proof file passes the native renderer's pin.

For the area report, point `maps` to the directory with `mojave.bin`,
`mojave-25m.bin` and `i15-land.bin`. Supply the four original ESA files
from [the surface survey](MOJAVEMATERIAL.md) for the independent water
check. Omit `--worldcover` to use only the local binary inventories.

```sh
python3 -B tools/check_mojave_pages.py "$maps" --worldcover "$esa" --detail "$out/mojave-10m.bin" --csv "$out/coverage.csv"
```

| MJT1 proof | Value |
| --- | --- |
| Bytes | 9,316,556 |
| SHA-256 | `2f9c97fe1407e47ac66eed3a10140befb27abccb213ee40e5e14d5b30e783fc4` |
| CRC32C | `630e1511` |

A 64-byte little-endian header and 1,921 absolute offsets index the
48 by 40 address grid, west to east then north to south. Repeated
offsets mean absence. Each payload holds an 800-square grid with 48
extra cells on every side, 12,545 relative offsets and the same
8 by 8 minimum-and-delta blocks as MJF2. The last four bytes are zero.
Heights are signed quarter metres, with −32768 reserved for voids.

## Sources and limits

This is an independent resampling of the U.S. Geological Survey
[3DEP 1/3 arcsecond bare-earth grid](https://data.usgs.gov/datacatalog/data/USGS%3A3a81321b-c153-416f-98b7-cc8e5f0e17c3).
The [same edition manifest](../../tools/mojave_25m_inputs.txt) pins
NAD83 geographic source tiles with NAVD88 heights. The
[sampler](../../tools/mojave_page_sources.py) projects the centre
of each 10 m UTM square into that native grid, interpolates adjacent
heights and blends valid sheet collars within 0.00030° of a join.
A missing centre in the owning sheet remains missing. The spacing
and quarter-metre encoding do not imply corresponding survey accuracy.
USGS has not endorsed these changes. Retain this credit, the
[regional source notice](MOJAVE-NOTICE.md) and the
[WorldCover attribution](MOJAVECOVER-NOTICE.md) with related outputs.
