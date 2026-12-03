import math

import cadquery as cq
import pytest

from holddown import SIZES, Params, make_part
from holddown.params import MM_PER_IN as U
from holddown.part import dot_positions, print_oriented
from holddown.sizes import by_name

P = Params()


@pytest.fixture(scope="module", params=SIZES, ids=lambda s: s.name)
def sized(request):
    p = request.param.params()
    return p, make_part(p).val()


@pytest.fixture(scope="module")
def part() -> cq.Solid:
    return make_part(P).val()


def _inside(solid: cq.Solid, x: float, y: float, z: float) -> bool:
    return solid.isInside(cq.Vector(x * U, y * U, z * U), 1e-4)


def test_single_valid_solid(sized):
    _, s = sized
    assert s.isValid()
    assert len(s.Solids()) == 1


def test_overall_size(sized):
    p, s = sized
    bb = s.BoundingBox()
    assert bb.xlen == pytest.approx((P.top_t + p.offset) * U, abs=0.01)
    assert bb.ylen == pytest.approx(P.length * U, abs=0.01)
    assert bb.zlen == pytest.approx(P.height * U, abs=0.01)
    assert bb.zmin == pytest.approx(0, abs=1e-3)


def test_group65_matches_oem():
    """The reference part keeps the OEM's measured profile."""
    assert P.offset == 0
    assert P.slant_len == pytest.approx(1.335, abs=0.02)  # measured
    (x_toe, _), *_ = P.outline()
    assert x_toe + P.ledge_run - P.x_top_outer == pytest.approx(P.top_t)


def test_h7_offset():
    assert by_name("H7").params().offset == pytest.approx(0.35)  # fit-tested


def test_chamfer_grows_with_offset():
    """Wider parts keep the OEM top face; the extra width is all below the chamfer."""
    for s in SIZES:
        p = s.params()
        top_edge = p.outline()[4][0]
        if p.chamfer < p.max_chamfer:
            assert top_edge == pytest.approx(P.outline()[4][0])
        assert p.chamfer >= P.top_chamfer
    assert by_name("H7").params().chamfer == pytest.approx(0.45)


def test_only_battery_side_moves():
    a, b = Params(), by_name("H7").params()
    assert a.slant == b.slant and a.x_heel == b.x_heel and a.seat_x == b.seat_x
    for (xa, za), (xb, zb) in zip(a.outline()[:3], b.outline()[:3]):
        assert xb - xa == pytest.approx(b.offset) and za == zb


def test_rejects_wide_or_far():
    with pytest.raises(ValueError, match="wider than the reference"):
        Params(width=7.5).validate()
    with pytest.raises(ValueError, match="offset"):
        Params(width=6.0).validate()


def test_hole_through(sized):
    p, s = sized
    for z in (0.05, p.channel_depth + 0.01, p.height / 2, p.height - 0.01):
        assert not _inside(s, p.hole_x(z), 0, z)
    # Wall around the hole at mid height.
    z = p.height / 2
    r, x = p.hole_r(z), p.hole_x(z)
    assert _inside(s, x + r + 0.02, 0, z) and _inside(s, x - r - 0.02, 0, z)


def test_hole_matches_oem():
    h = P.height
    assert P.hole_x(h) - P.x_top_outer == pytest.approx(0.655, abs=0.02)  # carrier
    assert P.ledge_run + P.hole_to_toe == pytest.approx(0.545, abs=0.02)  # battery
    zc = P.channel_depth
    assert P.x_toe - P.hole_x(zc) - P.hole_r(zc) == pytest.approx(0.035)
    assert 3 < P.hole_tilt < 4.5
    # Narrower batteries get a thicker battery-side wall; the hole doesn't move.
    h7 = by_name("H7").params()
    assert h7.hole_x(zc) == P.hole_x(zc)
    assert h7.x_toe - h7.hole_x(zc) - h7.hole_r(zc) == pytest.approx(0.035 + h7.offset)


def test_channel(part):
    z = P.channel_depth / 2
    for x in (P.x_heel + 0.02, P.x_toe - 0.02):  # open across the full base
        assert not _inside(part, x, 0.2, z)
        assert _inside(part, x, P.channel_w / 2 + 0.02, z)
    assert _inside(part, P.x_toe - 0.02, 0.2, P.channel_depth + 0.01)


def test_seat_slopes_down_to_carrier_side(part):
    lo, hi = P.seat_x
    h = P.height
    assert not _inside(part, lo + 0.01, 0.3, h - P.seat_drop + 0.01)
    assert _inside(part, lo - 0.02, 0.3, h - 0.01)             # outer lip
    assert _inside(part, hi - 0.01, 0.3, h - 0.005)            # flush end


def test_locating_grooves(part):
    xb, (ux, uz), _ = P.slant
    nx, nz = P.slant_normal
    y = P.length / 2 - P.groove_from_end
    mid = P.slant_len / 2 + P.slant[2]
    x0, z0 = xb + ux * mid, uz * mid
    for sy in (-y, y):
        d = P.groove_depth
        assert not _inside(part, x0 - nx * (d - 0.01), sy, z0 - nz * (d - 0.01))
        assert _inside(part, x0 - nx * (d + 0.01), sy, z0 - nz * (d + 0.01))
    assert _inside(part, x0 - nx * 0.01, 0, z0 - nz * 0.01)   # face intact between


def test_dots(part):
    pts = dot_positions(P)
    assert len(pts) == 23
    ys = sorted(y for _, y, _ in pts)
    assert ys[-1] <= P.length / 2 - P.dot_end_margin
    s = math.sqrt(0.5)
    for x, y, z in pts:  # the dot tip is solid, just past it isn't
        assert _inside(part, x + s * (P.dot_h - 0.005), y, z - s * (P.dot_h - 0.005))
        assert not _inside(part, x + s * (P.dot_h + 0.005), y, z - s * (P.dot_h + 0.005))


def test_print_orientation(part):
    """Top face down on the bed, flat; the part only narrows going up."""
    flipped = print_oriented(cq.Workplane(obj=part), P).val()
    bb = flipped.BoundingBox()
    assert bb.zmin == pytest.approx(0, abs=1e-3)
    assert bb.zmax == pytest.approx(P.height * U, abs=1e-3)
    bed = [f for f in flipped.Faces()
           if f.geomType() == "PLANE" and abs(f.Center().z) < 1e-3 and f.normalAt().z < -0.99]
    seat = (P.seat_x[1] - P.seat_x[0]) * P.seat_w
    top = (P.x_toe + P.ledge_run - P.chamfer - P.x_top_outer) * P.length
    assert sum(f.Area() for f in bed) / U**2 == pytest.approx(top - seat, rel=0.03)
