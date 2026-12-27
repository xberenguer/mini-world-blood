# Las Vegas development log

## 27 December 2026

### Verified

- [The Mac window](https://github.com/xberenguer/mini-world-blood/pull/7) shares the simulation and ASCII renderer with Linux. All 232 release tests passed on both ARM64 targets. Both fixed RGB proofs matched the Linux reference twice. The resizable Mac window and a headless Sway layer animated and restarted. The physical Retina panel used 1× backing. Tests also exercised 2× coordinate conversion.
- The local [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) dated 26 December yielded 51,245 ways and 388,888 point references in the Strip and airport region. The Blood importer produced both exposures of a 3456 × 1536 map. The counts depend on the extract date. See [map preparation and limitations](MAP.md).
- [Southern coverage](https://github.com/xberenguer/mini-world-blood/issues/2) passed 240 release tests on macOS and ARM64 Linux. Two independent map preparations and the three 2560 × 1664 seam proofs matched byte for byte. The camera check covered 15 views. The original center proofs still matched #1. A headless Wayland pointer test reached (+320, +224) with a corner click and (+2560, +1408) with a drag, then reset the clock and relaunched. The Mac test exercised earlier, later, live, four camera choices and resizing.

### Recheck with the shared renderer

- The Mac window landed in [main at 7f81546](https://github.com/xberenguer/mini-world-blood/commit/7f815468ea6a053e3e97c73a99dd8e8fb9215c75). [The map](https://github.com/xberenguer/mini-world-blood/pull/8) now shares the new clock, room lights, traffic, three-channel twilight, camera controls and redraw paths. Normal Mac arrows step by one minute and accelerate when held. The Mac desktop menu keeps one-hour jumps and live reset. Linux bindings are unchanged.
- Both ARM64 hosts passed all 303 tests. The portable package passed 296, both 56-frame runs and all four proofs with `python3 tools/vegas_check.py --rgb strip.rgb`. Center proofs without a timetable match a clean 7f81546 build. The two independently baked maps and the three southern proofs matched between systems. A new [return test](src/southtests.blood) compares the extended window and a center-only window pixel by pixel across a hold, release and reset.
- AppKit presented two 96-update runs at four sizes. The detached menu passed all seven actions. `--city-check` changed 180/180 frames, and `--motion-check` found no outliers. Headless Sway exercised a corner tap, a drag to the southern limit, time changes and restart on Linux. A temporary Linux history accepted one writer, rejected a concurrent writer, exercised key-down, repeat, release and reset, and restored the camera at (+2560, +1408) on restart. These checks use virtual Wayland output and a 1× Mac backing surface.

### Next checks

1. Verify that new airport and crowd activity respects the shared clock and stays inside the right districts. Keep original center proofs stable until a documented visible change is intended.
2. [Airport operations](https://github.com/xberenguer/mini-world-blood/issues/3) need continuous aircraft identity through landing and taxi, with test cases for missing and stale reports.
3. [Venue crowds](https://github.com/xberenguer/mini-world-blood/issues/5) need a verified event time, an arrival route, parking, a departure queue and quiet-day and midnight checks.
4. [Performance](https://github.com/xberenguer/mini-world-blood/issues/6) needs matched frames for the center, pan limits, traffic, twilight and fountains. Measure projection, scene and presentation costs independently and compare pixels and state.

Keep the source art, map extracts, generated caches, local feeds, history, credentials and test captures outside Git. Record reproducible checks and public sources here or in the linked notes.
