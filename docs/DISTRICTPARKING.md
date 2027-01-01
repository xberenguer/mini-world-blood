# Parked paint on exposed South District lots

<a href="gallery/readme-silverton.webp"><img src="gallery/readme-silverton.webp" alt="The parking aisles south of Bass Pro Shops at Silverton"></a>

Use the rows south of the store for orientation. Check the individual parked cars with the desktop canopy layer loaded.

The [district loader](../src/district.blood) runs the parking check
after registering both survey blocks and before clearing covered marks.

Both projections and the checked SDT1 bytes must still be available.
Run once before the view caches. The [helper](../src/districtparking.blood)
borrows the two registered day sheets and writes each district block
separately. It includes the original canopy cleanup. Calling that cleanup
first would discard registration and the brush positions.

## What survives

* The [survey brush](../src/streetscape.blood) has three class 1 marks
  at offsets (0,0), (1,0) and (2,1) in half-samples. Require all three
  in the checked [CNP1](CANOPY.md) and reject any additional mark in the
  enclosing rectangle plus one half-sample on every side.
* Require four plain LOT quarters per touched source pixel, each with
  zero rise, plan 6 and detail 0, except for the Bass Pro case below. A single aisle or mixed edge rejects
  the whole brush. Require full day and night coverage, a grade receiver,
  no face and the exact projected plain lot day color. Skip the shared
  block collar, the active SilverSite rectangle and the padded bounds of
  [timed resort rows](RESORTPARKING.md), including the Luxor frontage.
* Blend 160/256 (62.5%) of the original neutral day RGB into the plain
  lot once per distinct pixel. The plate stores a four-quarter average.
  Separate vehicle RGB, occupancy and identities cannot be recovered.
  Keep the night exposure and coverage unchanged. No new vehicle, lamp,
  fixed shadow or frame pass is created.
* Keep only the original three cast bits for an accepted brush through
  the usual canopy cleanup. Sun direction and strength still come from
  the shared renderer. The sparse list of bit addresses expires at
  installation. Missing or mismatched companions leave the existing
  fallback in control.

## Bass Pro Shops

On lot 196508109 check all four quarters against seven banks between
the mapped aisles, north of the rotated short row. Compare each against
its own computed paint and retain stripe contrast. Reject the access
lanes and cross drive. Ten isolated existing brushes survive across 22
day samples in the revised survey. These marks have no individual fleet
information. [Coverage checks](../src/districtparktests.blood) include
the two different row accents. Inspect pan (4230,3770) at `1783192525000`.

## Review

The [independent tests](../src/districtparkingtests.blood) use synthetic
records and both source layouts. Check the two tile seams, shared-byte
cleanup, fragmented and mixed marks, masked receivers, repeated taps,
timed rows and fallback. Run the existing district canopy tests too.

At `1782068400000`, compare the outlets at pan (4156,2690), field 64,
near full-frame pixel (1127,961), then (4254,2898), field 128, near
(1107,688). The candidate starts at world half-sample (5358,3587).
The pale dividers are an aggregate treatment of surveyed parking rows.
The [row calculation](../src/districtlots.blood) uses the directions of
aisles in lots 143873364, 296779944, 222072048, 196825913, 1348713603 and
303451688. Kitty Hawk has a tighter interval near 15.9 m. The other banks
are about 18.7–19.2 m. The nominal 2.78 m stall spacing and paint strength
are estimates. The registered approach has no new traffic or lamp path
for these marks. Retain the dark aisle cut and the surrounding planted beds.

Compare Town Square south at (2955,2305), field 64. Keep aisle and
unmarked cells separate from brush cells in the comparison. Inspect
the final ASCII through zoom changes, late sun and night. Check the
Luxor frontage near source (1325,900) for a single timed parking layer.

The registration is specific to Las Vegas. Other regions need their
own matching neutral survey, brush evidence and ownership exclusions.
