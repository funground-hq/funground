"""Lay it flat (FS-S-015, FAB-18): turn a solid onto the side that prints best, using the overhang measure."""
from __future__ import annotations

import pytest

from funground import solid
from funground_solid import _engine, _orient

from test_solid_checks import traceable


def _tee():
    return solid.box(10, 10, 20).translate(10, 0, 0) + solid.box(30, 10, 4).translate(0, 0, 20)


def _overhang(part) -> float:
    return _orient.measure(*_engine.arrays(part))["overhang"]


def _line(part):
    (line,) = [l for l in solid.check(part) if l.subject == "overhangs"]
    assert traceable(line) == [], line.text
    return line


@pytest.mark.parametrize("name, part", [
    ("a T standing up", _tee()),
    ("a wide cone on its point", solid.cylinder(10, 40, top_diameter=0).rotate(180, 0, 0).translate(0, 0, 10)),
    ("an L bracket on its end", (solid.box(40, 20, 4) + solid.box(4, 20, 30)).rotate(0, 90, 0)),
    ("a mushroom", solid.cylinder(20, 6) + solid.cylinder(4, 20).translate(0, 0, 20)),
])
def test_a_part_that_needs_supports_as_it_stands_is_laid_where_it_needs_none(name, part):
    assert _overhang(part) > 100, name
    flat = part.lay_flat()
    assert _overhang(flat) == 0, name
    assert flat.volume == pytest.approx(part.volume, rel=1e-9)
    assert _engine.bounds(flat)[2] == pytest.approx(0, abs=1e-9)


def test_a_box_lies_on_its_biggest_face():
    size = solid.box(10, 20, 30).lay_flat().size
    assert size[2] == pytest.approx(10) and sorted(size) == pytest.approx([10, 20, 30])


def test_a_part_no_side_can_help_stays_as_it_is_and_check_says_supports_needed():
    ball = solid.sphere(20).translate(0, 0, 10)
    assert _orient.best(ball)[0] == (0.0, 0.0, 0.0)
    assert ball.lay_flat().size == pytest.approx(ball.size)
    assert _line(ball).text.endswith("no other side needs less, so supports needed")


def test_check_points_to_lay_flat_when_another_side_is_better_and_passes_once_it_is_laid():
    assert _line(_tee()).text.endswith("On another side it needs none: .lay_flat() turns it")
    assert _line(_tee().lay_flat()).kind == "result"


def test_when_every_side_needs_some_check_gives_the_best_sides_area():
    # a T on a post with a ball on top: every side leaves the ball's underside, or more, hanging
    part = _tee() + solid.sphere(12).translate(15, 5, 30)
    text = _line(part).text
    assert "On its best side it needs" in text or "so supports needed" in text


def test_down_brings_any_direction_straight_down():
    for n in [(0, 0, 1), (1, 0, 0), (0, -1, 0), (0.3, -0.5, 0.8), (-0.2, 0.1, -0.97), (0, 0, -1)]:
        r = _orient._rotation(*_orient.down(n))
        length = sum(x * x for x in n) ** 0.5
        turned = [sum(r[i][k] * n[k] / length for k in range(3)) for i in range(3)]
        assert turned == pytest.approx([0, 0, -1], abs=1e-9), n


def test_the_rotation_matches_the_engines_turn():
    part = solid.box(10, 20, 30)
    for turn in [(90, 0, 0), (0, 90, 0), (30, 40, 50)]:
        r = _orient._rotation(*turn)
        points, _ = _engine.arrays(part)
        mine = points.dot([[r[i][j] for i in range(3)] for j in range(3)])
        engine, _ = _engine.arrays(part.rotate(*turn))
        assert [float(v) for v in mine.min(0)] == pytest.approx([float(v) for v in engine.min(0)], abs=1e-5)
