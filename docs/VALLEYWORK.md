# Coordinating the larger Las Vegas map

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437724000,6072,365"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sunset-roads.webp?v=vegas1" alt="Street lighting outlines the original eastern survey near Sunset Park." width="630"></a>

[Inspect the existing city](https://xberenguer.github.io/mini-world-blood/#view=1798437724000,6072,365) · This public replay is inside the old boundary. The outer terrain requires the regional files below.

The current city, its Linux host and the mountain branch can advance
independently. Check the latest commits on `main`, `vegas-dev` and
`codex/vegas-mountain-map` before taking a task. Change this table if
a task moves. A handoff stays open until the receiving build passes.

| Work | Where to make the change | Handoff |
| --- | --- | --- |
| Elevation, land cover, seasonal data, shared outer renderer, Lake Mead and macOS camera | Mountain branch | Publish the preparation recipe, dates, coordinate transform and file hashes. Keep source rasters and packs outside Git. |
| Linux camera, resource limits, edge travel, old-to-new road registration and fallback tests | Linux integration | Consume the shared renderer and the same verified packs. Return any rendering issues with a location, time and reproduction. |
| Strip traffic, signal queues and the animated README day | City integration | Keep these changes separate from terrain, with independent counts and frame checks. |

Use topic branches. Fetch before integration, inspect overlapping files and
bring both heads forward without force pushing. Coordinate any changes to
the shared projection, clock, pack format or release tooling before editing.
Keep the existing city available while validating the larger one.

## Open terrain handoff

At mountain revision `17ae2b2`, the Linux side has reproduced both road
files byte for byte from the December 26, 2026 Nevada OpenStreetMap
extract. It still needs the matching elevation and seasonal files. The
preferred handoff is a reproducible preparation tool with pinned inputs.
Where private transfer is already authorized, stage complete files outside
the checkout in `~/.local/share/mini-world-blood/staging/mountain-17ae2b2/`
on the receiving Linux host. Include a SHA-256 manifest and provenance.
Keep incomplete transfers and unreleased data out of active installations.

| Input | Bytes | Identifier at this revision | Linux check |
| --- | ---: | --- | --- |
| `ridge.bin` | 352,548,900 | CRC32C `c44aa639` | Pending |
| `season.bin` | 4,149,144 | CRC32C `7b5ad122` | Pending |
| `mountain-roads.bin` | 2,149,888 | SHA-256 `3cdbf2b86f988a9e30b528a4347b888cd71f42b2cfd50ff228a46a1288ab0a13` | Matched |
| `mountain-streets.bin` | 1,665,044 | SHA-256 `009acc00dbc9a9b7d121dcc4cca4590998e6ad8b319199f0c6fbc78756fc0b59` | Matched |

Before promoting, check the four city edges and corners, both half-sample
offsets, major roads and residential streets, camera home, a trip from the
Strip to Lake Mead and back, and missing or incompatible packs. Compare
night, winter and summer images in the final ASCII display. Report gaps
where a street is absent or obscured. A matching projection alone cannot
certify visible continuity.
