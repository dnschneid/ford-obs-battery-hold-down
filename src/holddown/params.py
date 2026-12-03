"""Design parameters, in inches. Geometry is built in mm (see part.py).

Frame, looking at the end of the part with the battery to the right:
  x: across the part, + toward the battery. x = 0 is the bolt hole axis at the top face.
  y: along the part (parallel to the battery's long side), centered.
  z: up. z = 0 is the base, which sits on the tray floor.

The profile, battery side (right) from the base up: a vertical toe face, a 45 deg ledge
that presses down and back on the battery's hold-down foot, then the vertical overhang
face up to a chamfered top. Carrier side (left): a rounded heel, then a face that leans
outward as it rises and bears on the carrier's slanted wall, so tightening the bolt
wedges the part (and the battery) back toward the carrier's rear latch.

A narrower battery's front face sits further from the bolt. Only the battery side moves:
the hole, base heel and slanted face stay where the carrier wants them, and the toe,
ledge and overhang shift toward the battery by `offset`.
"""

import math
from dataclasses import dataclass

MM_PER_IN = 25.4


@dataclass(frozen=True)
class Params:
    # --- Battery ---
    width: float = 7.375          # battery front-to-back, including the hold-down foot
    ref_width: float = 7.375      # the group 65 battery the OEM hold-down fits
    offset_margin: float = 0.0    # extra shift toward the battery, beyond the width change

    # --- Profile (as measured on the OEM group 65 part) ---
    length: float = 3.3
    height: float = 1.4
    top_t: float = 1.2            # thickness at the top
    toe_h: float = 0.45           # vertical toe face, base to the 45 deg ledge
    ledge_run: float = 0.25       # ledge goes this far toward the battery...
    ledge_rise: float = 0.25      # ...while rising this much
    top_chamfer: float = 0.1      # battery-side top edge (group 65)
    chamfer_growth: float = 1.0   # extra chamfer per inch of offset; 1 keeps the OEM top face
    max_chamfer: float = 0.55     # leaves some vertical overhang face above the ledge
    base_flat: float = 0.375      # flat base from the toe face to the heel radius
    heel_r: float = 3 / 16        # base-to-slanted-face radius
    hole_to_toe: float = 0.295    # hole axis at the top face to the toe face (group 65)

    # --- Bolt hole ---
    hole_d_top: float = 0.4
    hole_d_bottom: float = 0.35
    # The hole leans: its bottom is closer to the battery. The OEM wall between the hole
    # and the toe face, where the hole exits the channel ceiling, is this thin.
    hole_wall_bottom: float = 0.035

    # --- Base channel, under the hole, open front and back ---
    channel_w: float = 0.6        # at the base
    channel_depth: float = 0.1
    channel_r: float = 3 / 16     # side walls; narrows the channel toward its ceiling

    # --- Bolt seat: sloped recess in the top around the hole ---
    seat_w: float = 0.785         # along y
    seat_drop: float = 0.08       # depth at the carrier-side end; flush at the battery end
    seat_lip: float = 0.155       # top rim left on each side of the seat

    # --- Locating grooves in the slanted face, for the carrier's round columns ---
    groove_d: float = 0.375
    groove_depth: float = 0.112   # into the face, normal to it
    groove_from_end: float = 0.8425  # lines up with the carrier (OEM ribs: 0.7825)

    # --- Grip dots on the 45 deg ledge ---
    dots: bool = True
    dot_d: float = 0.04
    dot_h: float = 0.02
    dot_pitch: float = 0.27       # along y, within a row
    dot_row_gap: float = 0.13     # between the two staggered rows
    dot_end_margin: float = 0.15

    min_wall: float = 0.03        # the OEM's own battery-side wall at the hole bottom is 0.035
    max_offset: float = 1.0       # bolt has ~2" of thread; keep the part sane

    # --- Derived ---
    @property
    def offset(self) -> float:
        return self.ref_width - self.width + self.offset_margin

    @property
    def chamfer(self) -> float:
        """Battery-side top chamfer: grows with the offset to ease insertion."""
        return min(self.top_chamfer + self.chamfer_growth * self.offset, self.max_chamfer)

    @property
    def x_toe(self) -> float:
        return self.hole_to_toe + self.offset

    @property
    def x_top_outer(self) -> float:
        """Carrier-side top corner; fixed relative to the hole."""
        return self.hole_to_toe + self.ledge_run - self.top_t

    @property
    def x_heel(self) -> float:
        """Where the base flat meets the heel radius; fixed relative to the hole."""
        return self.hole_to_toe - self.base_flat

    @property
    def slant(self) -> tuple[float, tuple[float, float], float]:
        """Slanted face: (x of its virtual corner with the base, unit direction up the
        face, distance from that corner to the heel radius tangent points)."""
        xt, h, r = self.x_top_outer, self.height, self.heel_r

        def tangent_dist(xb: float) -> float:
            alpha = math.atan2(h, xt - xb)  # interior angle between base and face
            return r / math.tan(alpha / 2)

        lo, hi = self.x_heel - 2 * r - 1, self.x_heel
        for _ in range(100):  # solve xb + tangent_dist(xb) = x_heel
            mid = (lo + hi) / 2
            if mid + tangent_dist(mid) > self.x_heel:
                hi = mid
            else:
                lo = mid
        xb = (lo + hi) / 2
        n = math.hypot(xt - xb, h)
        return xb, ((xt - xb) / n, h / n), tangent_dist(xb)

    @property
    def slant_len(self) -> float:
        """Straight part of the slanted face, above the heel radius."""
        xb, _, d = self.slant
        return math.hypot(self.x_top_outer - xb, self.height) - d

    @property
    def slant_normal(self) -> tuple[float, float]:
        """Outward unit normal of the slanted face (points away from the part)."""
        _, (ux, uz), _ = self.slant
        return -uz, ux

    def outline(self) -> list[tuple[float, float]]:
        """(x, z) corners of the profile, battery-side bottom first, counterclockwise.
        The heel corner is replaced by an arc between the last two points."""
        xt, h = self.x_toe, self.height
        xo = xt + self.ledge_run
        xb, (ux, uz), d = self.slant
        return [
            (xt, 0),
            (xt, self.toe_h),
            (xo, self.toe_h + self.ledge_rise),
            (xo, h - self.chamfer),
            (xo - self.chamfer, h),
            (self.x_top_outer, h),
            (xb + ux * d, uz * d),   # heel radius starts
            (self.x_heel, 0),        # heel radius ends
        ]

    def hole_x(self, z: float) -> float:
        """Hole axis x at height z; fixed relative to the carrier, like the hole top."""
        zc, h = self.channel_depth, self.height
        x_low = self.hole_to_toe - self.hole_wall_bottom - self.hole_r(zc)
        return x_low * (h - z) / (h - zc)

    @property
    def hole_tilt(self) -> float:
        """Degrees the hole axis leans from vertical (bottom toward the battery)."""
        return math.degrees(math.atan2(self.hole_x(0) - self.hole_x(self.height), self.height))

    def hole_r(self, z: float) -> float:
        r0, r1 = self.hole_d_bottom / 2, self.hole_d_top / 2
        return r0 + (r1 - r0) * z / self.height

    def outer_x(self, z: float) -> float:
        """x of the carrier-side surface at height z."""
        r = self.heel_r
        xb, (ux, uz), d = self.slant
        if z <= uz * d:
            return self.x_heel - math.sqrt(max(r * r - (r - z) ** 2, 0))
        return xb + ux / uz * z

    def inner_x(self, z: float) -> float:
        """x of the battery-side surface at height z (ignoring the top chamfer)."""
        return self.x_toe + min(max(z - self.toe_h, 0) * self.ledge_run / self.ledge_rise,
                                self.ledge_run)

    @property
    def seat_x(self) -> tuple[float, float]:
        """x span of the bolt seat; fixed relative to the hole (as on the OEM part)."""
        return (self.x_top_outer + self.seat_lip,
                self.hole_to_toe + self.ledge_run - self.seat_lip)

    @property
    def channel_ceiling_half_w(self) -> float:
        r, dep = self.channel_r, self.channel_depth
        return self.channel_w / 2 - math.sqrt(r * r - (r - dep) ** 2)

    def validate(self) -> None:
        def need(ok: bool, msg: str) -> None:
            if not ok:
                raise ValueError(msg)

        need(self.chamfer <= self.height - self.toe_h - self.ledge_rise,
             "top chamfer runs into the ledge")
        need(self.offset >= 0, f"battery wider than the reference ({self.width} > {self.ref_width})")
        need(self.offset <= self.max_offset, f"offset {self.offset:.3f} > {self.max_offset}")
        need(self.channel_r >= self.channel_depth, "channel_r must be >= channel_depth")
        need(self.channel_ceiling_half_w > 0, "channel too narrow for its wall radius")
        need(self.channel_w / 2 > self.hole_r(self.channel_depth),
             "hole must exit through the channel ceiling")
        # The hole exits at the channel ceiling: check the walls there, and at the top.
        for z in (self.channel_depth, self.height - self.seat_drop):
            r, x = self.hole_r(z), self.hole_x(z)
            need(self.outer_x(z) + self.min_wall <= x - r,
                 f"hole too close to carrier face at z={z}")
            need(x + r + self.min_wall <= self.inner_x(z) + 1e-9,
                 f"hole too close to battery side at z={z}")
        lo, hi = self.seat_x
        need(lo < -self.hole_d_top / 2 and hi > self.hole_d_top / 2, "seat must surround the hole")
        need(self.slant[2] > 0 and self.slant_len > 0, "heel radius too big")
        need(self.groove_depth < self.groove_d / 2, "groove deeper than its radius")
        dot_span = self.ledge_rise * math.sqrt(2)
        need(self.dot_row_gap + self.dot_d < dot_span, "dot rows don't fit on the ledge")
