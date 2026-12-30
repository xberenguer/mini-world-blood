# Private old-city night correction

## Original Strip boundary

To extend ULN1 to the four survey overlaps, use the same private inputs
and Blood emitter as below. Run
`python tools/city_join.py "$NEUTRAL" "$DECK" "$POLES" "$BAKER" "$OUTPUT/urban-join.bin"`.
The ULJ1 companion checks its source survey and the ULN1 edition. It
applies the changed survey share using the actual join weights, leaving
the illustrated share, protected ground and the day palette alone.
Prepare the night overview again with both companions present. Verify
the paired dates and compare field 128 with the wider night replay.
Loading a new companion alone cannot correct an old baked overview.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437600000,6072,365"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sunset-dark.webp?v=vegas1" alt="Dark park grounds with lit roads at Sunset Park." width="690"></a>

Use the edge of the park to compare unlit ground against nearby lamps. This public camera shows the baseline.

`urban-night.bin` is optional. The native [Summerlin loader](../src/summerlin.blood#L65) offers it once after CNP1 and DKS1 registration, before seasonal registration. Omit it to restore the original exposure. Keep the six neutral survey files, canopy, deck companion, artwork and model registrations unchanged. No regional, browser, overview, vehicle or frame-time code changes.

## Inputs and limits

Use the December 26 Nevada edition at 1798320081, including the [district roof supplement](NEVADAROOFS.md) and the [neutral street brush](CANOPY.md) with only the two displaced taps removed. The offline driver needs the corresponding original producer under `NEUTRAL/source/src`, including its older I-15 finish. A control emission must match every byte of each neutral sheet. The second emission may change only night RGB and the file checksum. The [builder](../tools/city_night.py) checks the six original SHA-256 pins, exact companions, municipal point pack and final output digest.

The second bake skips periodic roadside emitters without skipping landscaping. [Four pavement subsamples](../tools/citynight/roads.blood.in) track the winning road through crossings. Suppress the inferred light from exposed road edges and their three-step east and south comparisons. Preserve explicit sources, parking aisles, airport exclusions, covered roofs, projected walls and water. Recompute bloom normally. Nearby spill can change. Hold the illustrated plate including its margins, night registration samples, hotel interiors, glass, convention center, guideway and every sample of all four DKS1 surface classes plus its 2,036 material taps. These areas can retain old road spill.

The [CLP1 input](../tools/city_poles.py) contains 16,839 screened City of Las Vegas positions from December 28. Use X, GOOD and public jurisdiction, reject ambiguous road matches and lighting conflicts, and keep the measured subpixel positions. [Ground intensity, warm white and 13 m falloff](../tools/citynight/poles.blood.in) are visual estimates. Coverage is incomplete. Missing tags or inventory do not establish darkness or current operation. Credit City of Las Vegas and © OpenStreetMap contributors, ODbL 1.0. Keep both private packs and survey inputs outside Git pending rights review.

## Reproduction

Use a private empty tmpfs directory for `JOB`. Set `NEUTRAL` to the controlled survey folder with the PBF and roof supplement, `CANOPY` and `DECK` to the two companion files, and `POLES` to the reviewed CLP1 file. Python needs NumPy. Only the optional point preparation needs pyosmium and the reviewed municipal snapshot.

~~~sh
export TMPDIR="$JOB" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
# Optional, only when preparing CLP1 again
# python3 tools/city_poles.py "$SNAPSHOT" "$NEUTRAL/nevada-latest.osm.pbf" "$POLES"
python3 tools/citynight/baker.py "$NEUTRAL" "$JOB/emitter"
(
  cd "$JOB/emitter"
  blood --db "$JOB/emitter-db" test --release --guard -k 'Urban night'
  blood --db "$JOB/emitter-db" build projector.main --release --lto off --opt 1 -o "$JOB/bake"
)
python3 tools/city_night.py "$NEUTRAL" "$CANOPY" "$DECK" "$POLES" "$JOB/bake" "$JOB/urban-night.bin"
python3 tools/test_city_night.py
blood test --release --guard -k 'Urban night'
~~~

## Checks

The checked file contains 24,300,301 corrections in 40,613,161 bytes. Its CRC32C is `a5177bc4` and SHA-256 is `5b764fd84d93324296b4dafbc02f3480d8562e7c3aa77a45d4416ef94bb47896`.

ULN1 has a 64-byte edition header, five 24-byte directory entries, five differential streams and one CRC32C. Each stream holds 16,384 little-endian difference words followed by short or extended keys, skips and literal RGB differences. Addition modulo 2^24 reconstructs each intended night value exactly. The [decoder](../src/urbannight.blood) checks fixed lengths, edition, whole-file CRC, complete span coverage, change counts and a 64-bit fingerprint of each sequence of source colors before writing anything. The file is released after loading. A second application fails its source check.

| Sheet | Changed RGB samples | Ground probe | Native luma before → after |
|---|---:|---|---|
| South | 1,611,339 | 1536, 1264 | 235 → 41 |
| North | 4,250,810 | −240, −1216 | 214 → 35 |
| Valley | 6,633,066 | 1760, 1958 | 224 → 35 |
| West | 6,153,101 | −2656, 2080 | 200 → 33 |
| Summerlin | 5,651,985 | −4960, −528 | 175 → 33 |

The Hinson Street probe lies on OSM way 256407473, tagged `lit=no`. Municipal controls at (605, −938), (−2703, 2164) and (−5035, −388) rise from 39, 21 and 22 to 196, 193 and 194 respectively. Luma precedes exposure and ASCII fitting. DKS1 retains both (1037, 947) and (4067, 3145). Replay at 1798444800000 for midnight and 1798488000000 for daylight.

The pack preserves the model gates it encounters. Stock e96db55 still rejects several neutral signatures, including South Point. In an isolated check with the recorded neutral signatures substituted, the same 28 sampled site checks, three downtown hotel flags and pitch mask passed with and without ULN1. This change supplies no additional model signatures.
