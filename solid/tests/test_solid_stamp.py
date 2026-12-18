"""Stamp a drawing onto a solid (FS-S-016, card SOL-26): raised, pressed in, or cut through, on any side."""
from __future__ import annotations

import warnings
from pathlib import Path

import pytest

import funground as f
from funground import solid
from funground.capabilities import FungroundWarning
from funground_solid import _engine

from test_solid_checks import traceable

SQUARE = [(-5, -5), (5, -5), (5, 5), (-5, 5)]
# a bar, and a mark above its right end: where the mark ends up says which way round the drawing reads
MARKED = [[(-10, -2), (10, -2), (10, 2), (-10, 2)], [(6, 4), (10, 4), (10, 8), (6, 8)]]
SVG = Path(__file__).parent / "svg"


def _added(before, after):
    return after - before


@pytest.mark.parametrize("how, change, height", [("raised", 100, 5), ("pressed", -100, 4), ("through", -400, 4)])
def test_a_drawing_is_raised_pressed_in_or_cut_through_by_depth(how, change, height):
    plate = solid.box(40, 20, 4, center=True)
    stamped = plate.stamp(SQUARE, 1, how)
    assert stamped.volume - plate.volume == pytest.approx(change, rel=1e-6)    # 10 x 10 mm, 1 mm deep (or 4: through)
    assert stamped.size == pytest.approx((40, 20, height))
    assert stamped.is_printable()


def test_depth_is_a_parameter():
    plate = solid.box(40, 20, 4)
    assert plate.stamp(SQUARE, 0.4, "pressed").volume == pytest.approx(plate.volume - 40, rel=1e-6)
    assert plate.stamp(SQUARE, 2).size[2] == pytest.approx(6)


# where the mark lands on each side: the drawing reads as seen standing in front of that side, up being up
# (for the top, up is the back; the bottom is the top turned over towards you)
@pytest.mark.parametrize("side, mark", [
    ("top", (1, 1, 1)), ("bottom", (1, -1, -1)), ("front", (1, -1, 1)),
    ("back", (-1, 1, 1)), ("right", (1, 1, 1)), ("left", (-1, -1, 1)),
])
def test_on_each_side_the_drawing_reads_as_you_see_that_side(side, mark):
    cube = solid.box(60, 60, 60, center=True)
    added = _added(cube, cube.stamp(MARKED, 2, side=side))
    x0, y0, z0, x1, y1, z1 = _engine.bounds(added)
    outward = {"top": (2, 1), "bottom": (2, -1), "front": (1, -1), "back": (1, 1), "right": (0, 1), "left": (0, -1)}
    axis, sign = outward[side]
    low, high = (x0, y0, z0)[axis], (x1, y1, z1)[axis]
    assert (low, high) == pytest.approx((30, 32) if sign > 0 else (-32, -30))      # 2 mm proud of that face
    octants = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                corner = solid.box(40, 40, 40).translate(-40 if sx < 0 else 0, -40 if sy < 0 else 0, -40 if sz < 0 else 0)
                octants[(sx, sy, sz)] = (added & corner).volume
    assert octants[mark] == pytest.approx(32)           # the 4 x 4 mark, 2 mm proud, and none of the bar
    assert sorted(round(v) for v in octants.values()) == [0, 0, 0, 0, 0, 32, 80, 80]   # the bar: two halves below


def test_at_moves_the_drawing_from_the_middle_of_the_side():
    plate = solid.box(40, 20, 4)
    added = _added(plate, plate.stamp(SQUARE, 1, at=(8, -3)))
    x0, y0, _, x1, y1, _ = _engine.bounds(added)
    assert ((x0 + x1) / 2, (y0 + y1) / 2) == pytest.approx((28, 7))


def test_on_a_curved_top_the_stamp_follows_the_surface():
    ball = solid.sphere(40)
    raised = _added(ball, ball.stamp(SQUARE, 1))
    pressed = ball - ball.stamp(SQUARE, 1, "pressed")
    # the stamp starts where the ball's surface is at its corners (5, 5), well below the ball's top, 20 mm
    assert _engine.bounds(raised)[2] == pytest.approx((20 ** 2 - 5 ** 2 - 5 ** 2) ** 0.5, abs=0.1)
    assert _engine.bounds(raised)[5] == pytest.approx(21, abs=0.01)
    assert raised.volume == pytest.approx(100, rel=1e-3) and pressed.volume == pytest.approx(100, rel=1e-3)


def test_text_and_an_svg_drawing_can_be_stamped():
    f.text_size(8)
    tag = solid.box(50, 20, 3)
    named = tag.stamp(f.text_path("Asha", 0, 0), 0.6, "pressed")
    assert 0 < tag.volume - named.volume < 50 * 20 * 0.6
    logo = solid.svg_shape(str(SVG / "inkscape_1x_mm.svg"), width=40)
    cut = tag.stamp(logo, 1, "through")
    assert cut.is_printable() and cut.volume < tag.volume


def test_a_drawing_past_the_edge_says_how_much_is_not_stamped():
    with pytest.warns(FungroundWarning, match=r"only 25% of the drawing lands on the top"):
        solid.box(10, 10, 2).stamp([(0, 0), (20, 0), (20, 5), (0, 5)], 0.5, at=(10, 0))
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        solid.box(30, 30, 2).stamp(SQUARE, 0.5)                                    # all of it lands: no warning


def test_the_stamp_marks_every_surface_facing_its_side_as_its_line_says():
    cup = solid.cylinder(20, 30) - solid.cylinder(20, 26).translate(0, 0, 2)
    pressed = cup.stamp(SQUARE, 1, "pressed")
    assert cup.volume - pressed.volume == pytest.approx(100, rel=1e-6)            # all in the cup's inner floor
    lines = [str(a) for a in solid.mesh_resource(pressed).approximations]
    assert any("inner floors too" in line for line in lines)


def test_the_stamps_lines_are_honest_and_traceable():
    pressed = solid.cylinder(5, 20).stamp([(0, 0), (4, 0), (4, 4)], 0.45, "pressed")
    lines = solid.mesh_resource(pressed).approximations
    assert [traceable(a) for a in lines] == [[]] * len(lines)
    depth = [a for a in lines if "depth" in a.text]
    assert depth and depth[0].values[0].value == 0.45 and depth[0].label == "simplified"
    assert any("round side" in a.text for a in lines)                         # the solid's own lines are kept
    through = solid.box(20, 20, 2).stamp(SQUARE, 1, "through")
    assert not any("depth" in a.text for a in solid.mesh_resource(through).approximations)


@pytest.mark.parametrize("kwargs, error", [
    ({"how": "embossed"}, ValueError), ({"side": "up"}, ValueError), ({"depth": 0}, ValueError),
    ({"at": 3}, TypeError), ({"shape": "a"}, TypeError),
])
def test_a_mistake_is_said_plainly(kwargs, error):
    args = {"shape": SQUARE, "depth": 1, **kwargs}
    with pytest.raises(error):
        solid.box(20, 20, 2).stamp(**args)


def test_the_solid_itself_is_unchanged():
    plate = solid.box(40, 20, 4)
    plate.stamp(SQUARE, 1)
    assert plate.volume == pytest.approx(3200)
