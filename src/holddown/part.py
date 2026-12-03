"""Geometry: Params (inches) -> solid (mm). See params.py for the frame."""

import math

import cadquery as cq

from .params import MM_PER_IN, Params

U = MM_PER_IN
_E = 1.0  # mm; cutters run this far past the surfaces they open


def _v(x: float, y: float, z: float) -> cq.Vector:
    return cq.Vector(x * U, y * U, z * U)


def body(p: Params) -> cq.Workplane:
    """The extruded profile, without features."""
    pts = p.outline()
    *poly, heel_start, heel_end = pts
    # Midpoint of the heel arc, centered at (x_heel, heel_r).
    cx, cz, r = p.x_heel, p.heel_r, p.heel_r
    a0 = math.atan2(heel_start[1] - cz, heel_start[0] - cx)
    am = (a0 + -math.pi / 2) / 2
    mid = (cx + r * math.cos(am), cz + r * math.sin(am))
    mm = lambda q: (q[0] * U, q[1] * U)  # noqa: E731
    return (
        cq.Workplane("XZ")
        .polyline([mm(q) for q in poly + [heel_start]])
        .threePointArc(mm(mid), mm(heel_end))
        .close()
        .extrude(p.length / 2 * U, both=True)
    )


def hole(p: Params) -> cq.Solid:
    """Tapered bolt hole along its leaning axis."""
    z0, z1 = -0.1, p.height + 0.1
    a, b = _v(p.hole_x(z0), 0, z0), _v(p.hole_x(z1), 0, z1)
    return cq.Solid.makeCone(p.hole_r(z0) * U, p.hole_r(z1) * U, (b - a).Length, a, b - a)


def channel(p: Params) -> cq.Solid:
    """Base channel under the hole, running front to back (along x)."""
    a, dep, r = p.channel_w / 2, p.channel_depth, p.channel_r
    yc = p.channel_ceiling_half_w
    # Wall arc centered at (yc, dep - r): from the mouth (a, 0) up to the ceiling (yc, dep).
    am = (math.atan2(-(dep - r), a - yc) + math.pi / 2) / 2
    mid = (yc + r * math.cos(am), dep - r + r * math.sin(am))
    e = _E / U
    pts = [(a, -e), (a, 0)]
    wp = (
        cq.Workplane("YZ")
        .polyline([(y * U, z * U) for y, z in pts])
        .threePointArc((mid[0] * U, mid[1] * U), (yc * U, dep * U))
        .lineTo(-yc * U, dep * U)
        .threePointArc((-mid[0] * U, mid[1] * U), (-a * U, 0))
        .lineTo(-a * U, -e * U)
        .close()
    )
    return wp.extrude(3 * U, both=True).val()  # well past both sides


def seat(p: Params) -> cq.Solid:
    """Recess around the hole top, sloping down toward the carrier side."""
    lo, hi = p.seat_x
    h, e = p.height, _E / U
    pts = [(lo, h - p.seat_drop), (hi, h), (hi, h + e), (lo, h + e)]
    return (cq.Workplane("XZ").polyline([(x * U, z * U) for x, z in pts]).close()
            .extrude(p.seat_w / 2 * U, both=True).val())


def grooves(p: Params) -> list[cq.Solid]:
    """Half-round grooves in the slanted face for the carrier's locating columns."""
    xb, (ux, uz), _ = p.slant
    nx, nz = p.slant_normal
    r = p.groove_d / 2
    back = r - p.groove_depth          # axis sits this far outside the face
    run = math.hypot(p.x_top_outer - xb, p.height)
    y = p.length / 2 - p.groove_from_end
    out = []
    for sy in (-y, y):
        start = _v(xb + nx * back - ux, sy, nz * back - uz)
        out.append(cq.Solid.makeCylinder(r * U, (run + 2) * U, start, cq.Vector(ux, 0, uz)))
    return out


def dot_positions(p: Params) -> list[tuple[float, float, float]]:
    """Dot centers (x, y, z) on the 45 deg ledge face: two staggered rows."""
    s = math.hypot(p.ledge_run, p.ledge_rise)
    sx, sz = p.ledge_run / s, p.ledge_rise / s      # up the ledge
    mx, mz = p.x_toe + p.ledge_run / 2, p.toe_h + p.ledge_rise / 2
    n_a = int((p.length - 2 * p.dot_end_margin) / p.dot_pitch) + 1
    pts = []
    for row, off in ((-1, 0.0), (1, 0.5)):
        n = n_a - (1 if off else 0)
        g = row * p.dot_row_gap / 2
        for i in range(n):
            y = (i - (n - 1) / 2) * p.dot_pitch
            pts.append((mx + sx * g, y, mz + sz * g))
    return pts


def dots(p: Params) -> list[cq.Solid]:
    s = math.hypot(p.ledge_run, p.ledge_rise)
    n = cq.Vector(p.ledge_rise / s, 0, -p.ledge_run / s)  # outward: toward battery, down
    embed = 0.01
    return [cq.Solid.makeCylinder(p.dot_d / 2 * U, (p.dot_h + embed) * U,
                                  _v(x, y, z) - n * embed * U, n)
            for x, y, z in dot_positions(p)]


def print_oriented(part: cq.Workplane, p: Params) -> cq.Workplane:
    """Flip the part onto its top face for printing: the widest flat face goes on the bed and
    the part narrows as it rises, so nothing curls up into the nozzle. Layers stay horizontal."""
    flipped = part.val().rotate(cq.Vector(), cq.Vector(0, 1, 0), 180)
    return cq.Workplane(obj=flipped.translate(cq.Vector(0, 0, p.height * U)))


def make_part(p: Params = Params()) -> cq.Workplane:
    p.validate()
    part = body(p)
    if p.dots:
        part = part.union(cq.Workplane(obj=cq.Compound.makeCompound(dots(p))))
    cutters = [hole(p), channel(p), seat(p), *grooves(p)]
    # Fuse first: a compound of overlapping cutters makes an invalid cut.
    return part.cut(cq.Workplane(obj=cutters[0].fuse(*cutters[1:]))).clean()
