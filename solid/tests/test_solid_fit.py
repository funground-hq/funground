"""A standoff to screw a board to, and every pair of parts that overlap (FS-S-037, card SOL-28)."""
from __future__ import annotations

import math

import pytest

from funground import solid
from funground_solid import _engine


def test_a_standoff_is_a_post_with_a_pilot_hole_through_it():
    post = solid.standoff(5)
    assert post.size == pytest.approx((6, 6, 5), abs=0.01)
    assert post.volume == pytest.approx(math.pi / 4 * (6 ** 2 - 2.5 ** 2) * 5, rel=0.01)
    assert _engine.bounds(post) == pytest.approx((-3, -3, 0, 3, 3, 5), abs=0.01)     # its middle at (0, 0), on the bed


def test_a_standoff_takes_its_post_and_pilot_across():
    assert solid.standoff(8, 7, 3).volume == pytest.approx(math.pi / 4 * (7 ** 2 - 3 ** 2) * 8, rel=0.01)


@pytest.mark.parametrize("args, words", [((5, 6, 6), "narrower than the post"), ((5, 6, 8), "narrower"),
                                         ((0,), "height"), ((5, 6, 0), "pilot")])
def test_a_standoff_that_cannot_be_says_why(args, words):
    with pytest.raises(ValueError, match=words):
        solid.standoff(*args)


def test_a_screw_bites_its_standoff_by_the_ring_between_thread_and_pilot():
    post = solid.standoff(5).translate(0, 0, 2)
    screw = solid.cylinder(6, 3).translate(0, 0, 2.6)        # 4.4 mm of it below the board, in the post
    ((a, b, overlap),) = solid.clashes({"standoff": post, "screw": screw})
    assert (a, b) == ("standoff", "screw")
    assert overlap == pytest.approx(math.pi / 4 * (3 ** 2 - 2.5 ** 2) * 4.4, rel=0.01)


def test_parts_that_only_touch_or_stand_apart_do_not_clash():
    floor = solid.box(20, 20, 2)
    parts = {"floor": floor, "post": solid.standoff(5).translate(10, 10, 2),
             "beside": solid.box(2, 2, 2).translate(20, 0, 0), "far": solid.box(1, 1, 1).translate(50, 50, 50)}
    assert solid.clashes(parts) == []


def test_clashes_come_largest_first_and_unpack_as_tuples():
    big, small = solid.box(10, 10, 10), solid.box(2, 2, 2).translate(9, 9, 9)
    found = solid.clashes({"a": big, "b": small, "c": solid.box(5, 5, 5)})
    assert [(c.a, c.b) for c in found] == [("a", "c"), ("a", "b")]
    assert [round(v, 3) for _a, _b, v in found] == [125, 1]


def test_a_list_of_parts_is_named_by_its_place():
    assert [(c.a, c.b) for c in solid.clashes([solid.box(4, 4, 4), solid.box(4, 4, 4).translate(2, 0, 0)])] == [
        ("part 1", "part 2")]


@pytest.mark.parametrize("parts", ["box", 5, {"a": 5}])
def test_clashes_takes_solids(parts):
    with pytest.raises(TypeError):
        solid.clashes(parts)
