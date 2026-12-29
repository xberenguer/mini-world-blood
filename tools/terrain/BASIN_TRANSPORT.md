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

Only `data-relief="d2b1"` selects both the existing d2 elevation file and
the new basin transport. Earlier publications keep their previous URLs.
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
