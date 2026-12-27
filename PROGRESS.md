# Las Vegas development log

## 27 December 2026

### East and south map edges

The join now follows local changes in the ground instead of cutting a straight line across the city. Both hosts use the same path at every hour. We checked 24 map views across noon, sunset and night, camera limits in eight directions and a restart at the airport. The white roof on Trump Tower stays visible at night. A planned Linux update can carry a preview through a single restart. A normal launch still follows Las Vegas time.

### Walking parties and flights

Hotel guests now share a walking pace and leave space for each other on bends. Their first departure and final room arrival are unchanged. The two center reference frames changed by 778 and 361 pixels with City 1. Every difference was inside the old or new footprints of a walking party.

Late aircraft observations no longer pull a fading flight forward. A short delay can be absorbed while the lamp is fully lit. Longer gaps finish the previous fade and require two fresh positions. The airport view reuses unchanged ground and restores the last aircraft marks before projecting new ones. On the original Strip, a row mask tracks the figures and fountain spray that need erasing.

The combined code passed 327 Linux tests and 318 portable tests. Four fixed images and two 56-frame window runs passed with the updated walker positions. The Apple silicon host compiled to ARM64 objects. A native window check is still due for this revision.

### North Strip pedestrians

Ten short routes around Wynn, Encore, Fashion Show, Treasure Island, Palazzo and the Venetian add up to 28 walking slots. Guests keep the same small glyph, pause, walk in groups and return to their rooms. The two new decks follow the road occlusion masks. Occupancy is simulated.

The new paths passed 315 Linux tests and 307 portable tests. The shared and Linux renderers produced matching reference frames. Compared with the map merge, changes in the two City 1 proofs were confined to the north Strip.

### Integration checks

The combined window and map passed 313 Linux tests and 305 portable tests. The original center proofs held with the same artwork, prepared margins and timetable. Native macOS testing of this combined revision is still open. The Apple silicon entry compiled into ARM64 objects on Linux.

The headless Wayland check reached the far corner (+4154, +1408), restored the airport (+3438, +986), recovered a backup and retained the position across a missing map. The offline map check compared all samples in 24 views. The airport ground reference and aircraft now share one projection.

### Earlier branch checks

- [The Mac window](https://github.com/xberenguer/mini-world-blood/pull/7) shares the simulation and ASCII renderer with Linux. All 232 release tests passed on both ARM64 targets. Both fixed RGB proofs matched the Linux reference twice. The resizable Mac window and a headless Sway layer animated and restarted. The physical Retina panel used 1× backing. Tests also exercised 2× coordinate conversion.
- The local [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) dated 26 December yielded 51,245 ways and 388,888 point references in the Strip and airport region. The Blood importer produced both exposures of a 3456 × 1536 map. The counts depend on the extract date. See [map preparation and limitations](MAP.md).

- [Southern coverage](https://github.com/xberenguer/mini-world-blood/issues/2) passed 240 release tests on macOS and ARM64 Linux. Two independent map preparations and the three 2560 × 1664 seam proofs matched byte for byte. The camera check covered 15 views. The original center proofs still matched #1. A headless Wayland pointer test reached (+320, +224) with a corner click and (+2560, +1408) with a drag, then reset the clock and relaunched. The Mac test exercised earlier, later, live, four camera choices and resizing.

### Parallel renderer comparison

The combined build passed 318 Linux tests and 309 portable tests. The new map colors change all four southern sunset views while preserving the eight noon and night views byte for byte. The extended camera recovered its position after a restart and a missing map. The AppKit build still needs a native check after integration.

The [second map revision](https://github.com/xberenguer/mini-world-blood/commit/6144988f3167356f7504887561fda39074493783) passed 303 native tests on each platform and 296 shared tests. Its macOS checks exercised resizing and the detached menu. The subsequent integration keeps its three-channel twilight on both sides of each join. An independent per-channel calculation now checks all sampled pixels at sunset. The return-trip test checks every output pixel after moving the camera, scrolling and returning to live time.

### Parallel macOS and Linux verification

[The map follow-up](https://github.com/xberenguer/mini-world-blood/pull/8) uses the same three-channel sky on either side of the original image. An independent scalar check verifies all samples in 24 views. The [round trip test](src/southtests.blood) checks every pixel on return to the original district across a clock hold, release and reset.

The [parallel build](https://github.com/xberenguer/mini-world-blood/commit/240561145e9acae195244ae6aba817e95a111f6a) passed 316 tests on both ARM64 hosts with the north Strip changes from 254f1b1. Independent preparations, 12 southern RGB images and both center proofs matched byte for byte. The portable suite passed 308 tests, four fixed proofs and two 56-frame motion runs. The Mac presented 96 updates at four sizes twice, passed all LV menu actions, and changed 180/180 city frames. Eleven city frames exceeded 16.67 ms during concurrent builds. A separate local test sent AppKit key events directly through the focused window handler and verified both holds, both releases and live reset. Physical backing was 1×. Coordinate tests covered 1× and 2×.

Headless Sway accepted a corner click, drag, clock hold, release and live reset. A temporary private history rejected a second writer and restored the camera at (+2560, +1408) on restart. No personal history was read or saved.

### Next checks

1. Run the merged menu and window tests on macOS, including a physical 2× display. Record display cadence separately from renderer and upload costs.
2. [Airport operations](https://github.com/xberenguer/mini-world-blood/issues/3) need continuous aircraft identity through landing and taxi, with test cases for missing and stale reports.
3. [Venue crowds](https://github.com/xberenguer/mini-world-blood/issues/5) need a verified event time, an arrival route, parking, a departure queue and quiet-day and midnight checks.
4. [Performance](https://github.com/xberenguer/mini-world-blood/issues/6) needs matched frames for the center, pan limits, traffic, twilight and fountains. Measure projection, scene and presentation costs independently and compare pixels and state.

Keep the source art, map extracts, generated caches, local feeds, history, credentials and test captures outside Git. Record reproducible checks and public sources here or in the linked notes.
