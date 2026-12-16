"""The thin-wall check (FS-S-012, card FAB-5 "thin walls"): each kind of thin part has a solid that fails it."""
from __future__ import annotations

from pathlib import Path

import pytest

from funground import solid
from funground_solid import _model

from test_solid_checks import traceable


def _walls(part, printer="Prusa MK4"):
    (line,) = [l for l in solid.check(part, printer) if l.subject == "thin walls"]
    assert traceable(line) == [], line.text
    return line


def _cup(wall, floor=2):
    return solid.cylinder(40, 20) - solid.cylinder(40, 20 - wall).move(0, 0, floor)


@pytest.mark.parametrize("name, part", [
    ("a cup with a 0.5 mm wall", _cup(0.5)),
    ("a cup with a 0.4 mm floor", _cup(2, floor=0.4)),
    ("a 0.5 mm fin on a plate", solid.box(30, 30, 3) + solid.box(0.5, 30, 20).move(15, 0, 3)),
    ("a 0.5 mm pin on a plate", solid.box(30, 30, 3) + solid.cylinder(20, 0.25).move(15, 15, 3)),
])
def test_each_kind_of_thin_part_is_a_problem(name, part):
    line = _walls(part)
    assert line.kind == "diagnostic", name
    assert line.text.startswith("walls thinner than 0.8 mm (two widths of a 0.4 mm nozzle): the thinnest is about")


@pytest.mark.parametrize("name, part", [
    ("a box", solid.box(20, 20, 20)),
    ("a ball, whose top layers are small", solid.sphere(10)),
    ("a cone, whose tip is a point", solid.cylinder(20, 10, top_radius=0)),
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


def test_the_twisted_vase_example_has_the_wall_it_says(monkeypatch, tmp_path):
    """The check found the example's wall 0.45 mm thin on one side of each bump; the example now keeps it."""
    import importlib.util
    root = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location("funground_tests_conftest", root / "tests" / "conftest.py")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")
    monkeypatch.chdir(tmp_path)
    made = []
    monkeypatch.setattr(_model.Solid, "save", lambda self, path, *a, **k: made.append(self))
    runner.run_sketch(root / "examples" / "make" / "solid" / "twisted_vase.py", frames=1)
    assert _walls(made[0]).kind == "result"
