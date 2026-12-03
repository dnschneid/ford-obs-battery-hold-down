# Reference measurements

Measured from an OEM group 65 hold-down. The defaults in
[`src/holddown/params.py`](../src/holddown/params.py) reproduce this part; narrower-battery sizes
change only the battery side.

## OEM group 65 part

- **Envelope:** 3.3" long, 1.4" tall, 1.2" thick at the top.
- **Battery side:** a vertical toe 0.45" tall, then a 45° ledge (0.25" in, 0.25" up) that bears
  on the battery foot, then vertical to the top. The top edge has a 0.1" chamfer.
- **Grip dots** on the ledge: two staggered rows, 0.04" diameter and 0.02" tall, 0.27" apart in
  each row, rows 0.13" apart.
- **Carrier side:** a face that leans outward going up and rests on the carrier's slanted wall.
  It meets the base with a 3/16" radius. The base is 0.375" flat from the toe to that radius,
  and the straight part of the slanted face is about 1.335" long (the model gives 1.329").
- **Locating grooves:** two half-round grooves, 3/8" diameter and 0.112" deep, run up the
  slanted face for the carrier's locating columns. The OEM ribs are 0.7825" from each end, but
  grooves there don't line up with the carrier; 0.8425" (1.615" apart) does.
- **Bolt hole:** 0.4" at the top, tapering to 0.35" at the bottom. At the top, the hole edge is
  ~0.44" from the carrier-side edge and ~0.33" from the battery-side edge. The hole leans ~3.7°
  with its bottom toward the battery, leaving only 0.035" of wall between the hole and the toe
  face at the bottom. This roughly matches the seat slope, so the bolt sits square to the seat.
- **Base channel:** 0.6" wide, 0.1" deep, running front to back under the hole. Its side walls
  have a 3/16" radius, which narrows the channel toward its ceiling.
- **Bolt seat:** a 0.785" × 0.89" recess around the hole top. It slopes from flush on the battery
  side to 0.08" deep on the carrier side, roughly square to the leaning hole.
- **Not modeled:** the OEM's cored pockets and ribs are molding features. The printed part is
  solid, and its strength comes from the slicer's walls and infill.

## Narrower-battery sizes

- The bolt hole, base heel, slanted face, grooves and bolt seat stay put. The toe, ledge and
  overhang move toward the battery by the offset, so the wall between the hole and the toe
  grows by the same amount (0.385" on the H5-H7 part).
- The top chamfer grows by the offset (up to 0.55"), which keeps the OEM top face and eases the
  part in past the battery.
- Offsets come from BCI nominal widths, measured against a 7.375" group 65 (BCI lists group 65
  at 7 1/2"). Test-fitting an H7 showed the nominal +0.5" is too thick and +0.35" fits; H5 and
  H6 use the same EN case foot, so they get the same correction.
- All sizes assume a hold-down foot like group 65's, about 0.45" tall where the ledge meets it.
