"""The overhang check (FS-S-013, card FAB-5 "overhangs"): faces leaning out more than 45° past upright need support."""
from __future__ import annotations

import pytest

from funground import solid

from test_solid_checks import traceable


def _overhangs(part):
    (line,) = [l for l in solid.check(part, "Prusa MK4") if l.subject == "overhangs"]
    assert traceable(line) == [], line.text
    return line


def _tee():
    """A T: a post with a bar across its top, whose underside hangs over nothing."""
    return solid.box(10, 10, 20).translate(10, 0, 0) + solid.box(30, 10, 4).translate(0, 0, 20)


@pytest.mark.parametrize("name, part", [
    ("a T, whose bar's underside is a flat ceiling", _tee()),
    ("a ball on the bed, whose underside curls in", solid.sphere(40).translate(0, 0, 10)),
    ("a wide cone on its point, whose sides lean 63°", solid.cylinder(10, 40, top_diameter=0).rotate(180, 0, 0).translate(0, 0, 10)),
])
def test_each_kind_of_overhang_is_a_problem(name, part):
    line = _overhangs(part)
    assert line.kind == "diagnostic", name
    assert "lean out more than 45° past upright" in line.text and "need supports" in line.text


@pytest.mark.parametrize("name, part", [
    ("a box: its underside is on the bed", solid.box(20, 20, 20)),
    ("a cone on its base", solid.cylinder(20, 20, top_diameter=0)),
    ("a narrow cone on its point: its sides lean 27°", solid.cylinder(20, 20, top_diameter=0).rotate(180, 0, 0).translate(0, 0, 20)),
    ("a step cut at exactly 45°", solid.extrude([(0, 0), (20, 0), (20, 10), (30, 20), (0, 20)], 10)
     .rotate(90, 0, 0).translate(0, 10, 0)),
    ("the T upside down, bar on the bed", _tee().rotate(180, 0, 0).translate(0, 0, 24)),
])
def test_parts_that_print_without_support_pass(name, part):
    line = _overhangs(part)
    assert line.kind == "result", (name, line.text)


def test_it_says_how_much_how_steep_and_where():
    text = _overhangs(_tee()).text
    assert text.startswith("200 mm² of faces lean out more than 45° past upright, up to 90° (90° is a flat ceiling), "
                           "at 20 mm up")
    cone = _overhangs(solid.cylinder(10, 40, top_diameter=0).rotate(180, 0, 0).translate(0, 0, 10)).text
    assert "up to 63°" in cone and "between 0 and 10 mm up" in cone          # atan(20 / 10) = 63.4°


def test_turning_the_part_is_the_way_out():
    assert _overhangs(_tee()).kind == "diagnostic"
    assert _overhangs(_tee().rotate(180, 0, 0).translate(0, 0, 24)).kind == "result"
