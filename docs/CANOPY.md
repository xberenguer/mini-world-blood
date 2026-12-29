# Survey trees and parked cars

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798466400000,-10931,-2497"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/homes-summerlin.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/homes-summerlin.gif?v=vegas1" alt="Sunlight moves across the rooflines and streets in Summerlin." width="580"></picture></a>

Compare roofs and streets first. The public view uses the base survey, so the optional tree and parking estimates may be absent.

The optional native companion uses inferred detail from the survey brush.
It contains no live counts, vehicle identities or artwork. Keep both survey
bakes, the generated companion and the private checks outside Git.
The underlying survey is © OpenStreetMap contributors, ODbL 1.0.
See [the data notes](../DATA.md).

## Reproduce a paired file

Use Python 3.11+ with NumPy. Both inputs must be from the pinned December
26 Nevada survey, stamp 1798320081. In the neutral bake omit the two
displaced darkening taps in landscaping and parking. In a second bake
record the surviving brush at each half-sample, including the north rim
copy. Replace day RGB with red 0xdc and the four nibbles in raster order,
least significant first. Use 1 for a parked car, 2 through 4 for the
crown radius and 0 for unoccupied ground. The ordinary solar masks come
from the neutral bake.

~~~sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 tools/canopy.py INK NEUTRAL OUTPUT/canopy.bin
python3 tools/test_canopy.py --real OUTPUT/canopy.bin
blood test -k Canopy --guard
~~~

The [generator](../tools/canopy.py) checks file types, lengths, SHA-256
and registration before decoding. It refuses to overwrite a file. It
skips 10,896 non-markers and 44 marker-colored samples with an invalid
nibble in the two inner sheets. The visibility bit for each source sample
must be set, even in a tile with a neighboring roof. Recheck the brush,
overlay exclusions and visibility for a new bake before changing pins.

## CNP1

All values are little endian. A 64-byte header contains the magic, stamp,
source width and height, signed origin, block width and height, record
count, six checksums and a reserved zero. Checksums are in south, north,
valley, west, Summerlin and SUN1 order. The grid covers 11,136 × 4,864
source samples from (-6243, -1664), including the survey-only center.

There are 696 × 608 blocks of 16 × 8 samples in row-major order. A
32-bit prefix table with one final sentinel indexes records, in units
of records. An empty block repeats the preceding offset. Each two-byte
record carries eight horizontal half-samples as a bit mask starting at
the leftmost bit position 0. The second byte holds the half-row in bits
4–7, lane in 2–3 and class minus one in 0–1. Keys strictly increase
within each block. No two classes can claim the same half-sample.
A CRC32C of all preceding bytes closes the file.

The reader checks the bounded regular file without following a symlink,
the edition, pinned CRC, directory and masks before use. Enable it after
loading all five matching sheets and before registering the legacy park
repair. Capture the three companion footers before trimming SUN1 and the
two western files. Missing or incompatible data leaves the existing
solar path available.

## Direct light

The [caster](../src/canopy.blood) uses the same ten-second Vegas sun as
the horizon. One brush step spans about 1.55 m using the area scale of
the survey projection. Estimated effective crown heights are one diameter,
about 6.2, 9.3 and 12.4 m. The parked-car model uses a 1.5 m roof and
sweeps the body to ground. These estimates describe the brush shapes.

Three offset samples per half-sample approximate fractional displacement.
Each phase unions occlusion across classes and masks out the original
occupied halves. Hidden survey plants under the illustration cannot cast
across its edge. Each covered half contributes up to 36/255, following
the park model. Take one maximum with the building horizon and short tips
before the ground mask, illustration fade, direct strength and one tone.
At zero strength discard the coverage. No additional night pass is needed.

Share the read-only pack across views. Exchange the coverage with its
matching horizon in lens and travel caches and reset it for proof frames.
A view retains 835,584 bytes. A rebuild uses a temporary 3,342,336-byte
field and visits only blocks in the crop and its upstream margin.
Repeated quantized rays at the same origin reuse the coverage.
