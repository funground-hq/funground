"""One outline turning into another as it rises (FS-S-036, card SOL-7 split 3, "blend between profiles"): volumes,
matching corners, and the plain errors for outlines that cannot blend."""
from __future__ import annotations

import math

import pytest

from funground import solid
from funground_solid import _blend

SQUARE = [(-20, -20), (20, -20), (20, 20), (-20, 20)]


def circle(r, step=5):
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, step)]


def star(points, outer, inner, turn=0.0):
    return [((outer if i % 2 == 0 else inner) * math.cos(math.pi * i / points + turn),
             (outer if i % 2 == 0 else inner) * math.sin(math.pi * i / points + turn)) for i in range(2 * points)]


def test_a_shape_blended_into_itself_is_an_extrude():
    assert solid.blend([SQUARE, SQUARE], [0, 10]).volume == pytest.approx(solid.extrude(SQUARE, 10).volume)


def test_two_circles_make_a_cone_with_its_top_cut_off():
    cup = solid.blend([circle(20), circle(10)], [0, 30])
    sides = 72
    flat = sides * math.sin(2 * math.pi / sides) / (2 * math.pi)    # a circle of 72 flat sides covers this share
    assert cup.volume == pytest.approx(math.pi * 30 * (20 ** 2 + 20 * 10 + 10 ** 2) / 3 * flat)


def test_a_square_into_a_circle_has_the_prismatoid_volume():
    """Straight sides between matched points: the area of a slice grows as a square of the height, so
    h / 6 x (bottom + 4 x middle + top) is exact."""
    low, high = _blend.rings([SQUARE, circle(15)])
    middle = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(low, high)]
    expected = 60 / 6 * (_blend._area(low) + 4 * _blend._area(middle) + _blend._area(high))
    pot = solid.blend([SQUARE, circle(15)], [0, 60])
    assert pot.volume == pytest.approx(expected)
    assert pot.size == pytest.approx((40, 40, 60))
    assert pot.is_printable()


def test_a_square_meets_a_circle_corner_to_45_degrees():
    low, high = _blend.rings([SQUARE, circle(15)])
    assert len(low) == len(high)
    corner = min(range(len(low)), key=lambda i: math.dist(low[i], (20, 20)))
    assert math.dist(low[corner], (20, 20)) < 1e-9
    assert math.degrees(math.atan2(high[corner][1], high[corner][0])) == pytest.approx(45)


def test_every_corner_of_every_outline_is_kept():
    for ring, outline in zip(_blend.rings([SQUARE, star(5, 20, 10)]), [SQUARE, star(5, 20, 10)]):
        for corner in outline:
            assert any(math.dist(corner, p) < 1e-9 for p in ring)


def test_three_outlines_blend_in_turn():
    form = solid.blend([star(5, 20, 10), circle(14), star(5, 20, 10, math.pi / 5)], [0, 20, 40])
    assert form.size[2] == pytest.approx(40)
    assert form.is_printable()


def test_outlines_drawn_either_way_round_blend_the_same():
    assert solid.blend([SQUARE, SQUARE[::-1]], [0, 10]).volume == pytest.approx(16000)


def test_a_blend_off_the_bed_starts_at_its_first_height():
    assert solid.blend([SQUARE, circle(15)], [5, 25]).size[2] == pytest.approx(20)


def test_a_mirror_image_would_cross_and_says_so():
    ell = [(0, 0), (30, 0), (30, 10), (10, 10), (10, 30), (0, 30)]
    with pytest.raises(ValueError, match="from outline 0 to outline 1, the sides would cross"):
        solid.blend([ell, [(-x, y) for x, y in ell]], [0, 20])


def test_an_outline_that_crosses_itself_says_so():
    bow = [(0, 0), (30, 20), (30, 0), (0, 10)]          # a bow tie, one wing bigger
    with pytest.raises(ValueError, match="outline 1 crosses itself"):
        solid.blend([SQUARE, bow], [0, 10])


def test_an_outline_with_a_hole_says_to_take_one_from_the_other():
    ring = [SQUARE, [(-5, -5), (-5, 5), (5, 5), (5, -5)]]
    with pytest.raises(ValueError, match="no holes"):
        solid.blend([SQUARE, ring], [0, 10])


@pytest.mark.parametrize("heights, words", [([0, 0], "higher than the one before"),
                                            ([10, 0], "higher than the one before")])
def test_heights_go_up(heights, words):
    with pytest.raises(ValueError, match=words):
        solid.blend([SQUARE, circle(15)], heights)


@pytest.mark.parametrize("shapes, heights", [([SQUARE], [0]), (SQUARE, [0, 1]), ([SQUARE, SQUARE], [0]),
                                             ([SQUARE, SQUARE], 10)])
def test_shapes_and_heights_are_lists_that_match(shapes, heights):
    with pytest.raises(TypeError):
        solid.blend(shapes, heights)


def test_typed_points_are_exact():
    assert solid.mesh_resource(solid.blend([SQUARE, circle(15)], [0, 60])).exact


def test_a_flower_and_a_circle_are_matched_by_angle():
    """Both go round their middle without turning back, so partners lie on one line out from the middle: no twist."""
    flower = [((20 + 4 * math.cos(6 * a)) * math.cos(a), (20 + 4 * math.cos(6 * a)) * math.sin(a))
              for a in (2 * math.pi * i / 144 for i in range(144))]
    low, high = _blend.rings([flower, circle(30)])
    for a, b in zip(low, high):
        assert math.atan2(a[1], a[0]) == pytest.approx(math.atan2(b[1], b[0]), abs=1e-9)


def test_an_outline_that_turns_back_round_its_middle_is_matched_by_length():
    hook = [(0, 0), (30, 0), (30, 30), (-30, 30), (-30, -20), (10, -20), (10, -10), (-20, -10), (-20, 20), (20, 20),
            (20, 10), (0, 10)]
    low, high = _blend.rings([hook, hook])
    assert len(low) == len(high) and solid.blend([hook, hook], [0, 5]).volume == pytest.approx(
        solid.extrude(hook, 5).volume)
