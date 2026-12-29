# Boulder Beach and Hemenway ground

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797364800000,25032,-9710"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-harbor-noon.webp?v=28r2" alt="Exposed shoreline and rows of slips at Hemenway Harbor." width="690"></a>

Use the public harbor view to locate the shoreline. The extra ground samples below require the optional companion.

The optional BBD1 companion adds daylight ground materials to detailed tiles and
the neutral overview baker. Place the same `boulder.bin` beside `mead.bin` for
both. Rebuild the day overview when adding or removing it. The night endpoint
is unchanged. Keep the pack and source media outside Git.

## Registration and composition

The [atlas loader](../src/valleyload.blood) requires the original checked ridge,
successful LMD1 application, checked BSN1 and the expanded VRD1/VST1 road pair.
Missing or incompatible inputs leave the existing ground alone. The
[reader](../src/boulder.blood) checks 60,348 bytes, edition identifiers, the
CRC32C trailer `7010683e` and ordered tile and row bounds. File SHA-256 is
`ddfa9d11745012039580b98f6b60a299246e7176597a32b2ab193a79b40a0563`.

A 64-byte little-endian header precedes 16 palette slots, 16 tile entries
and 14,990 four-byte runs. Each run stores a 16-bit local start, length minus
one and a byte pairing material 1–14 with coverage 1–15. The 49,150 samples
exclude wet interpolation taps, dock reservations, registered structures and
vegetation in this edition. Coverage uses a 4 × 4 grid. The pack contains
no photographic texture or shadows.

On four tiles, save up to 24,625 live ground colors before BSN1 for mixing
under the ramp and graded surfaces. Apply the runs after BSN1 and before
lamps, harbor detail and raised surfaces. Painted roads and reserved lot
samples take priority. Apply the current basin and lot shade once to each
incoming color and retain the existing light on the underlying surface.
The layer changes neither routing nor water classification.

## Evidence and limits

- Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0, from the [December 26, 2026 Nevada extract](MOUNTAINSTREETS.md).
  Clip the campground branches to way 542460594 and RV circulation to
  542460595. Individual RV stalls, occupancy and campsite assignments remain
  unverified. Where widths are unknown, the 3.6 m one-lane, 5 m service and
  2 m foot strokes are display estimates.
- USDA NAIP neighborhood statistics from May 16 and 19, 2024, USGS 3DEP
  and modified Copernicus Sentinel data from December 10, 15, 22 and 25,
  2026 support material estimates. The upper hardstand along way 14293714
  has about 520 m of supported length and 48–62 m width with roughly
  10–15 m edge uncertainty. The lower approach follows mapped lines only.
  No active launch limit is inferred. Parking way 305098686 is tagged
  ground. The earth tone on 305098685 is an estimate.

Run `blood test --release --guard -k "Boulder "` for the synthetic cases in
[bouldertests.blood](../src/bouldertests.blood). They require no map files.
