"""The thin-wall check (FS-S-012, card FAB-5 "thin walls"): each kind of thin part has a solid that fails it."""
from __future__ import annotations

import pytest

from funground import solid

from test_solid_checks import traceable


def _walls(part, printer="Prusa MK4"):
    (line,) = [l for l in solid.check(part, printer) if l.subject == "thin walls"]
    assert traceable(line) == [], line.text
    return line


def _cup(wall, floor=2):
    return solid.cylinder(40, 40) - solid.cylinder(40, 40 - 2 * wall).translate(0, 0, floor)


@pytest.mark.parametrize("name, part", [
    ("a cup with a 0.5 mm wall", _cup(0.5)),
    ("a cup with a 0.4 mm floor", _cup(2, floor=0.4)),
    ("a 0.5 mm fin on a plate", solid.box(30, 30, 3) + solid.box(0.5, 30, 20).translate(15, 0, 3)),
    ("a 0.5 mm pin on a plate", solid.box(30, 30, 3) + solid.cylinder(20, 0.5).translate(15, 15, 3)),
])
def test_each_kind_of_thin_part_is_a_problem(name, part):
    line = _walls(part)
    assert line.kind == "diagnostic", name
    assert line.text.startswith("walls thinner than 0.8 mm (two widths of a 0.4 mm nozzle): the thinnest is about")


@pytest.mark.parametrize("name, part", [
    ("a box", solid.box(20, 20, 20)),
    ("a ball, whose top layers are small", solid.sphere(20)),
    ("a cone, whose tip is a point", solid.cylinder(20, 20, top_diameter=0)),
    ("a cup with a 2 mm wall", _cup(2)),
])
def test_thick_parts_pass_even_where_one_direction_is_narrow(name, part):
    line = _walls(part)
    assert line.kind == "result", (name, line.text)
    assert line.text.startswith("no wall thinner than 0.8 mm")


def test_it_measures_how_thin_and_where():
    assert "the thinnest is about 0.5 mm, between 2 and 40 mm up" in _walls(_cup(0.5)).text
    assert "the thinnest is about 0.4 mm, between 0 and 0.4 mm up" in _walls(_cup(2, floor=0.4)).text


def test_the_limit_is_two_widths_of_the_printers_own_nozzle():
    part = _cup(1.0)
    assert _walls(part, solid.printer(bed=(200, 200, 200), nozzle=0.4)).kind == "result"
    wide = _walls(part, solid.printer(bed=(200, 200, 200), nozzle=0.6))
    assert wide.kind == "diagnostic" and "thinner than 1.2 mm" in wide.text
    assert [v.source for v in wide.values if v.name == "wall.min"] == ["two widths of your printer's nozzle"]


def test_save_with_a_printer_warns_about_a_thin_wall(tmp_path):
    with pytest.warns(Warning, match="thin walls: walls thinner than 0.8 mm"):
        _cup(0.5).save(str(tmp_path / "cup.3mf"), printer="Prusa MK4")

