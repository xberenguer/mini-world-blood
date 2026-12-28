# Mini World Blood

## Always render the entire city in ASCII

Every visible scene on macOS, Linux, the web and in the GitHub gallery must
use the shared printable ASCII font (32 through 126). Every 5 by 7 cell
contains one glyph with at most one ink and one background colour. A flat
cell is a space. Only the first and last rows of the full display are clipped.

Apply this rule to every building, person, vehicle, screen, reflection,
light, shadow, effect, credit and animation frame. Mark all foreground
changes for the final ASCII pass. Finish compositing before that pass.
Never draw pixels, sprites, video, text or watermarks over the finished
grid. Keep the simulation and scene rendering in shared Blood code.

* Check scene changes with `./projector --ascii-check` on the prepared
  valley and exercise the changed subject in a final frame. Include moving
  and stationary cameras when either path could change.
* Publish only full-cell crops of the public survey in `docs/gallery`.
  Regenerate them with `tools/gallery.sh render`. Run `tools/gallery.sh check`
  on every gallery change. An unmatched cell in any frame blocks publication.
  See [the verification instructions](DEVELOPMENT.md#ascii-gallery).
* Keep artwork, local maps, personal data, observations, media packs,
  credentials, saved state and intermediate captures out of Git.
