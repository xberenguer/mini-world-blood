# Loading the full Las Vegas basin on Pages

Run these commands in a disposable site **after** gallery checks and
`repack_ridge.py`. Keep the registered downloads and gallery inputs
unchanged. The existing Pages workflow does this for the c edition with
the city ground survey.

```sh
python3 -BS tools/terrain/test_repack_basin.py
python3 -BS tools/terrain/repack_basin.py "$site"
node --max-old-space-size=64 tests/basin-streams.mjs "$site/basin-b1.bin.gz"
```

The packer reads the registered `basin.bin.gz` twice, checking its decoded
size and SHA-256 against `export.SURVEY` both times. It verifies the result
through the checked-in browser decoder before replacing the staged copy.
The second test streams the actual gzip through the worker with a simulated
Blood receiver. It checks all 401,313,492 restored bytes by SHA-256. Blood
still verifies the BSN1 header, directory and CRC32C at runtime.

`data-relief="d2b1"` selects the existing d2 elevation file together with
b1. Earlier publications keep their previous URLs.
Full map still asks before downloading. The size estimate rounds up from
the actual byte savings. With Node 24 the basin fell from 188,548,392 to
154,791,995 bytes and the estimate from 326 MB to 293 MB. The memory
reservation stays the same.

The gzip starts with 32,384 three-byte materials ordered by decreasing
frequency, breaking ties by increasing little-endian value. Bytes 0–127
select the first 128 entries. For a prefix in 128–253, the rank is
`128 + (prefix - 128) * 256 + next`. Byte 254 precedes an uncommon
material. Byte 255 precedes a nonzero little-endian 16-bit length and
that many literal bytes for headers, height planes or the tail. The
worker holds the table and one reusable 256 KiB output block.

## Smaller elevation download

For d3, add this pass to the disposable d2b1 site after `repack_basin.py`.
Supply both archives to the last stream test above instead of running it
twice. No external codec or additional download is required.

```sh
python3 -BS tools/terrain/test_repack_relief.py
python3 -BS tools/terrain/repack_relief.py "$site"
node --max-old-space-size=64 tests/basin-streams.mjs "$site/basin-b1.bin.gz" "$site/ridge-d3.bin.gz"
```

The worker selects `ridge-d3.bin.gz` only for the c edition with
`data-relief="d3b1"`. The b1 archive, opt-in, progress and cancellation
stay in place. On Node 24 the elevation file fell from 121,307,013 to
94,198,657 bytes. The rounded Full map estimate went from 293 to 266 MB.
Compression can vary by runtime. Both d2 input passes and the d3 output
pass must reach gzip EOF and restore the 352,548,900 bytes and SHA-256 in
[`export.SURVEY`](export.py). The second test checks delivery through the
worker. Blood checks the original part 19 CRC32C `c44aa639` before
acceptance. The [survey and attribution](../../docs/TERRAIN-BUILD.md)
and the native files stay unchanged.

### Wire format

All integers are little endian. The gzip payload starts with `RD3` and a
zero byte, the original u32 byte count and 41,472 u16 frequencies. They
describe the four high-word fields from [relief.py](relief.py) and
[sentinel.py](sentinel.py), in order.

| Field | Bits in high word | Alphabet size |
| --- | --- | ---: |
| Land cover | 0–3 | 16 |
| Rock | 4–8 | 32 |
| Green | 9–12 | 16 |
| Light | 13–15 | 8 |

For an alphabet of size K, each field has K² rows of K frequencies
adding to 256. The row number is `previous * K + north`. Previous is the
preceding sample in raster order, including across row boundaries.
North is 8,195 samples back. Missing neighbours are zero. Each block
starts afresh and contains 24 rows except the final three-row block.

Each block starts with a u32 byte count for the rest of the block. The
low and high byte planes hold zigzag-coded signed 16-bit elevation
residuals. Subtract the height above, then subtract the previous such
difference, wrapping to 16 bits. Four u32 range asymmetric numeral
system (rANS) states and their interleaved u16 refills follow. The
packer traverses samples and fields backwards. The worker walks forwards,
selects the interval containing the low state byte and restores
`floor(state / 256) * frequency + low_byte - interval_start`. Refill
below 32,768. All four states must end at 32,768 exactly as the last
refill is consumed. The decoder reuses two block buffers and a 1,638,400
byte lookup table, yielding at most 786,720 survey bytes per block.
