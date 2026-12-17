"""A flat shape carried along a path in space (FS-S-035, card SOL-7 split 2): sizes, volumes, closed loops, and the
plain errors for a path that would make the solid cross itself."""
from __future__ import annotations

import math

import pytest

from funground import solid
from funground_solid import _sweep

from test_solid_checks import traceable

SQUARE = [(-2, -2), (2, -2), (2, 2), (-2, 2)]           # 4 mm across: area 16 mm², reaches 2.83 mm from its middle


def _hoop(radius, step=5, z=0.0):
    return [(radius * math.cos(math.radians(a)), radius * math.sin(math.radians(a)), z) for a in range(0, 360, step)]


def _spring(radius=10, pitch=8, turns=3, step=10):
    return [(radius * math.cos(math.radians(a)), radius * math.sin(math.radians(a)), a / 360 * pitch)
            for a in range(0, turns * 360 + 1, step)]


def test_a_straight_sweep_up_is_an_extrude():
    swept = solid.sweep(SQUARE, [(0, 0, 0), (0, 0, 10)])
    assert swept.volume == pytest.approx(solid.extrude(SQUARE, 10).volume)
    assert swept.size == pytest.approx((4, 4, 10))
    assert swept.is_printable()


def test_a_straight_sweep_along_the_bed_lies_down():
    swept = solid.sweep(SQUARE, [(0, 0), (30, 0)])
    assert swept.size == pytest.approx((30, 4, 4))
    assert swept.volume == pytest.approx(16 * 30)


def test_a_closed_hoop_is_a_ring_of_the_shape():
    ring = solid.sweep(SQUARE, _hoop(30), closed=True)
    true_ring = 16 * 2 * math.pi * 30                     # Pappus: area times the distance its middle travels
    assert ring.volume == pytest.approx(true_ring, rel=0.005)
    assert ring.size == pytest.approx((64, 64, 4), abs=0.1)
    assert ring.is_printable()


def test_a_closed_path_may_repeat_its_start_at_its_end():
    hoop = _hoop(30)
    assert solid.sweep(SQUARE, hoop + hoop[:1], closed=True).volume == pytest.approx(
        solid.sweep(SQUARE, hoop, closed=True).volume)


def test_a_closed_tilted_loop_does_not_twist_its_shape_apart():
    """A loop not in one plane leaves some spin over when it comes back; it is shared out so the ends meet."""
    loop = [(30 * math.cos(math.radians(a)), 20 * math.sin(math.radians(a)), 8 * math.sin(math.radians(2 * a)))
            for a in range(0, 360, 5)]
    swept = solid.sweep(SQUARE, loop, closed=True)
    assert swept.is_printable()
    assert swept.volume > 0


def test_a_spring_is_one_solid_with_the_right_volume():
    wire = [(1.5 * math.cos(i / 16 * math.tau), 1.5 * math.sin(i / 16 * math.tau)) for i in range(16)]
    spring = solid.sweep(wire, _spring())
    length = 3 * math.hypot(2 * math.pi * 10, 8)          # three turns of a helix
    area = 0.5 * 16 * 1.5 ** 2 * math.sin(math.tau / 16)
    assert spring.volume == pytest.approx(area * length, rel=0.01)
    assert spring.is_printable()


def test_holes_in_the_shape_stay_holes():
    tube = [[(-3, -3), (3, -3), (3, 3), (-3, 3)], [(-1, -1), (-1, 1), (1, 1), (1, -1)]]
    swept = solid.sweep(tube, [(0, 0, 0), (0, 0, 10)])
    assert swept.volume == pytest.approx((36 - 4) * 10)


def test_the_shape_does_not_spin_about_a_flat_path():
    """Along a path on the bed the shape's up stays up: a flat strip swept round a bend stays flat."""
    strip = [(-5, -0.5), (5, -0.5), (5, 0.5), (-5, 0.5)]   # 10 wide, 1 tall
    bend = [(40 * math.cos(math.radians(a)), 40 * math.sin(math.radians(a))) for a in range(0, 91, 5)]
    assert solid.sweep(strip, bend).size[2] == pytest.approx(1)


@pytest.mark.parametrize("path, closed, words", [
    ([(0, 0, 0)], False, "at least 2 points"),
    ([(0, 0), (10, 0)], True, "at least 3 points"),
    ([(0, 0), (0, 0), (10, 0)], False, "the same"),
    ([(0, 0), (10, 0), (0, 0.01)], False, "straight back"),
])
def test_a_path_that_cannot_be_swept_says_why(path, closed, words):
    with pytest.raises(ValueError, match=words):
        solid.sweep(SQUARE, path, closed=closed)


@pytest.mark.parametrize("path", [5, [5, 6], [(0, 0, 0, 0)], ["a", "b"]])
def test_a_path_that_is_not_points_is_a_type_error(path):
    with pytest.raises(TypeError):
        solid.sweep(SQUARE, path)


def test_closed_is_true_or_false():
    with pytest.raises(TypeError, match="True or False"):
        solid.sweep(SQUARE, _hoop(30), closed="yes")


def test_a_bend_too_tight_for_the_shape_names_the_bend():
    with pytest.raises(ValueError, match=r"bend at point 1 \(10, 0, 0\) turns 90 degrees"):
        solid.sweep(SQUARE, [(0, 0, 0), (10, 0, 0), (10, 1, 0), (0, 1, 0)])


def test_the_same_bend_with_room_is_fine():
    assert solid.sweep(SQUARE, [(0, 0, 0), (10, 0, 0), (10, 10, 0), (0, 10, 0)]).is_printable()


def test_a_path_that_comes_back_close_to_itself_says_where():
    with pytest.raises(ValueError, match=r"comes back within 0\.5 mm of itself"):
        solid.sweep(SQUARE, [(0, 0), (20, 0), (20, 20), (0, 20), (0, 0.5)])


def test_a_spring_whose_turns_touch_is_an_error():
    with pytest.raises(ValueError, match="comes back within"):
        solid.sweep(SQUARE, _spring(pitch=3))


def test_a_smooth_path_has_one_honest_line_for_its_bends():
    resource = solid.mesh_resource(solid.sweep(SQUARE, _hoop(30), closed=True))
    lines = [str(line) for line in resource.approximations]
    assert lines == ["the swept path is straight between its points; at its sharpest bend, 5 degrees, the shape is "
                     "set square to neither straight: the solid there is at most 0.00269 mm thinner than the shape"]
    assert all(traceable(line) == [] for line in resource.approximations)


def test_a_straight_sweep_is_exact():
    assert solid.mesh_resource(solid.sweep(SQUARE, [(0, 0, 0), (0, 0, 10)])).exact


def test_frames_are_square_to_the_path_and_to_each_other():
    tangents, normals, binormals = _sweep.frames(_sweep.check_path(_spring(), False), False)
    for t, n, b in zip(tangents, normals, binormals):
        assert math.hypot(*t) == pytest.approx(1) and math.hypot(*n) == pytest.approx(1)
        assert _sweep._dot(t, n) == pytest.approx(0, abs=1e-9)
        assert math.hypot(*b) == pytest.approx(1)
