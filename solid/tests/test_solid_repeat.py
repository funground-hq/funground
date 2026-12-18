"""Repeat and mirror: rows, rings and reflections of a part (FS-S-032, card SOL-5)."""
from __future__ import annotations

import math

import pytest

import funground_solid as solid
from funground_solid import _engine


def test_mirror_turns_one_direction_round_and_keeps_the_volume():
    part = solid.box(10, 20, 30).translate(5, 1, 2)
    assert _engine.bounds(part.mirror("x")) == pytest.approx((-15, 1, 2, -5, 21, 32))
    assert _engine.bounds(part.mirror("y")) == pytest.approx((5, -21, 2, 15, -1, 32))
    assert _engine.bounds(part.mirror("z")) == pytest.approx((5, 1, -32, 15, 21, -2))
    for axis in "xyz":
        image = part.mirror(axis)
        assert image.volume == pytest.approx(part.volume) and image.is_printable()


def test_half_and_its_mirror_make_a_symmetrical_whole():
    half = solid.extrude([(0, 0), (30, 0), (10, 40), (0, 40)], 5)
    whole = half + half.mirror("x")
    assert whole.volume == pytest.approx(2 * half.volume)
    assert _engine.bounds(whole)[0] == pytest.approx(-_engine.bounds(whole)[3])


def test_a_mirror_is_a_mirror_not_a_turn():
    """An L is not the same as itself turned: a mirrored L sits where no turn could put it."""
    ell = solid.box(20, 5, 5) + solid.box(5, 15, 5)
    mirrored = ell.mirror("x").translate(20, 0, 0)
    assert (mirrored & solid.box(5, 15, 5).translate(15, 0, 0)).volume == pytest.approx(5 * 15 * 5)


def test_row_places_each_copy_further_on():
    peg = solid.box(2, 2, 2)
    row = peg.row(5, x=10)
    assert _engine.bounds(row) == pytest.approx((0, 0, 0, 42, 2, 2))
    assert row.volume == pytest.approx(5 * 8)
    grid = peg.row(4, x=5).row(3, y=5, z=1)
    assert grid.volume == pytest.approx(12 * 8)
    assert _engine.bounds(grid)[3:] == pytest.approx((17, 12, 4))
    assert peg.row(1, x=99).volume == pytest.approx(8)


def test_a_grid_of_holes_takes_away_each_hole():
    hole = solid.cylinder(10, 3).translate(10, 10, -1)
    plate = solid.box(68, 44, 4) - hole.row(5, x=12).row(3, y=12)
    one = math.pi * 1.5 ** 2 * 4
    assert 68 * 44 * 4 - plate.volume == pytest.approx(15 * one, rel=0.01)
    assert plate.is_printable()


def test_ring_spaces_copies_evenly_round_the_circle():
    spoke = solid.box(2, 2, 2).translate(-1, 9, 0)
    four = spoke.ring(4)
    assert _engine.bounds(four) == pytest.approx((-11, -11, 0, 11, 11, 2), abs=1e-6)
    assert four.volume == pytest.approx(4 * 8)
    teeth = solid.box(3, 5, 6).translate(-1.5, 21, 0).ring(24)
    assert teeth.volume == pytest.approx(24 * 90, rel=1e-6)


def test_ring_over_part_of_a_circle_puts_copies_at_both_ends():
    marker = solid.box(2, 2, 2).translate(10, -1, 0)
    arc = marker.ring(3, degrees=180)                         # at 0, 90 and 180 degrees
    assert _engine.bounds(arc) == pytest.approx((-12, -1, 0, 12, 12, 2), abs=1e-6)


def test_a_ring_of_copies_says_each_approximation_once():
    gear = solid.cylinder(5, 38) + solid.cylinder(5, 4).translate(0, 15, 0).ring(12)
    texts = [line.text for line in solid.mesh_resource(gear).approximations]
    assert len(texts) == len(set(texts))


@pytest.mark.parametrize("count", [0, -1, 2.5, "3", True])
def test_count_is_a_whole_number_1_or_more(count):
    with pytest.raises(ValueError, match="whole number, 1 or more"):
        solid.box(1, 1, 1).row(count, x=2)
    with pytest.raises(ValueError, match="whole number, 1 or more"):
        solid.box(1, 1, 1).ring(count)


def test_mirror_and_ring_say_what_they_take():
    with pytest.raises(ValueError, match='"x", "y" or "z"'):
        solid.box(1, 1, 1).mirror("left")
    with pytest.raises(ValueError, match="more than 0 and at most 360"):
        solid.box(1, 1, 1).ring(3, degrees=400)
