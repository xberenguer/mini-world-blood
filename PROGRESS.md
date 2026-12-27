# Las Vegas development log

## 27 December 2026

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

### Next checks

1. Check the combined build on macOS at both screen scales, including window resizing, sustained arrow holds, live reset, the camera menu and the airport view.
2. [Airport operations](https://github.com/xberenguer/mini-world-blood/issues/3) need continuous aircraft identity through landing and taxi, with test cases for missing and stale reports.
3. [Venue crowds](https://github.com/xberenguer/mini-world-blood/issues/5) need a verified event time, an arrival route, parking, a departure queue and quiet-day and midnight checks.
4. [Performance](https://github.com/xberenguer/mini-world-blood/issues/6) needs matched frames for the center, pan limits, traffic, twilight and fountains. Measure projection, scene and presentation costs independently and compare pixels and state.

Keep the source art, map extracts, generated caches, local feeds, history, credentials and test captures outside Git. Record reproducible checks and public sources here or in the linked notes.
