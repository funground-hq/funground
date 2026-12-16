"""From a shape to a print, run as its pages say (FS-S-022; docs/solid/shape_to_print/).

The 30-minute page's key tag and the 3-hour page's worked answers: every line a page quotes is checked here, so a
change to the solid library that changes an answer fails a test, not a learner. Needs funground-solid (D-224).
"""
from __future__ import annotations

import runpy
import shutil

import pytest

pytest.importorskip("funground_solid")

import funground as f
from conftest import ROOT
from funground import solid

FOLDER = ROOT / "examples" / "make" / "solid"
PAGES = ROOT / "docs" / "solid" / "shape_to_print"


def _load(name, tmp_path, monkeypatch, capsys, replace=None):
    """Run a sketch's top level (not its window), with one value changed as a learner would change it."""
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(f, "show", lambda *a, **k: None)
    source = (FOLDER / name).read_text(encoding="utf-8")
    if replace:
        old, new = replace
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    path = tmp_path / name
    path.write_text(source, encoding="utf-8")
    for drawing in FOLDER.glob("*.svg"):
        shutil.copy(drawing, tmp_path / drawing.name)
    capsys.readouterr()
    found = runpy.run_path(str(path))
    return found, capsys.readouterr().out


def _page(name):
    return (PAGES / name).read_text(encoding="utf-8")


# -- 30 minutes: draw, lift, check, lay flat, save ------------------------------------------------------------------

def test_the_tag_standing_needs_supports_and_laid_flat_needs_none(tmp_path, monkeypatch, capsys):
    sketch, out = _load("cloud_tag.py", tmp_path, monkeypatch, capsys)
    assert "size: [63.0, 4.0, 39.0] mm, printable: True" in out
    standing, flat = solid.check(sketch["standing"]), solid.check(sketch["flat"])
    (overhang,) = [line for line in standing.problems if line.subject == "overhangs"]
    assert overhang.text.startswith("110 mm² of faces lean out more than 45° past upright, up to 88°")
    assert ".lay_flat() turns it" in overhang.text
    assert not flat.problems
    assert "saved cloud_tag.3mf: [63.0, 39.0, 4.0] mm" in out
    assert (tmp_path / "cloud_tag.3mf").stat().st_size > 0


def test_the_30_minute_page_quotes_what_the_sketch_prints(tmp_path, monkeypatch, capsys):
    _sketch, out = _load("cloud_tag.py", tmp_path, monkeypatch, capsys)
    page = _page("30_minutes.md")
    assert "size: [63.0, 4.0, 39.0] mm, printable: True" in page
    assert "  ok          fits the bed: 63 x 4 x 39 mm on a 220 x 220 x 250 mm bed" in out
    assert "  ok          fits the bed: 63 x 4 x 39 mm on a 220 x 220 x 250 mm bed" in page
    assert "110 mm² of faces lean out more than 45° past upright, up to 88°, between 0 and 15 mm up" in out
    assert "110 mm² of faces lean out more than 45° past upright, up to 88°, between 0 and 15 mm up" in page
    assert "63 × 39 × 4 mm" in page


def test_a_tag_0_6_mm_thick_has_walls_too_thin(tmp_path, monkeypatch, capsys):
    sketch, _out = _load("cloud_tag.py", tmp_path, monkeypatch, capsys, replace=("THICK = 4 ", "THICK = 0.6 "))
    (walls,) = [line for line in solid.check(sketch["flat"]).problems if line.subject == "thin walls"]
    assert "the thinnest is about 0.6 mm" in walls.text
    assert "*the thinnest is about 0.6 mm*" in _page("30_minutes.md")


@pytest.mark.parametrize("hole, opens", [(14, False), (16, True)])
def test_a_hole_16_mm_across_opens_the_cloud_and_14_does_not(hole, opens, tmp_path, monkeypatch, capsys):
    _load("cloud_tag.py", tmp_path, monkeypatch, capsys, replace=("HOLE = 6 ", f"HOLE = {hole} "))
    cloud = (f.path().circle(20, 30, 28).union(f.path().circle(38, 22, 34))      # the sketch's cloud, before its hole
             .union(f.path().circle(56, 30, 26)).union(f.path().rect(14, 28, 50, 16, 8)))
    ring = solid.extrude(f.path().circle(14, 32, hole), 1)
    inside = (solid.extrude(cloud, 1) & ring).volume
    assert (inside < ring.volume - 0.5) == opens         # part of the hole lies outside the cloud: it is open


# -- 3 hours: an SVG at true size, a stamp, a lithophane, the checks, the slicer --------------------------------------

ANSWERS = ["1. the leaf is 36.0 x 18.0 mm",
           "2. its area is 401.0 mm²; pressing it 1 mm deep takes away 401.0 mm³",
           "3. the window is 0.8 mm thick at the leaf and 3.0 mm at the corner",
           "4. coaster: ok",
           "4. window: ok",
           "4. thinner window: thin walls: PROBLEM",
           "5. saved leaf_set.3mf: the coaster and the window, apart"]


def test_the_worked_answers_are_what_the_3_hour_page_says(tmp_path, monkeypatch, capsys):
    _sketch, out = _load("leaf_set.py", tmp_path, monkeypatch, capsys)
    assert [line for line in out.splitlines() if line[:2] in {"1.", "2.", "3.", "4.", "5."}] == ANSWERS
    page = _page("3_hours.md")
    for answer in ANSWERS:
        assert answer in page, answer


def test_the_leaf_area_is_a_little_under_the_formula_because_curves_become_lines(tmp_path, monkeypatch, capsys):
    sketch, _out = _load("leaf_set.py", tmp_path, monkeypatch, capsys)
    formula = 2 * (2 / 3 * 36 * 9) - 24 * 1.2
    assert formula == pytest.approx(403.2)
    assert sketch["area"] < formula
    assert sketch["area"] == pytest.approx(formula, rel=0.01)
    assert "**403.2 mm²**" in _page("3_hours.md")


def test_the_set_is_saved_as_two_named_coloured_parts(tmp_path, monkeypatch, capsys):
    import zipfile
    _load("leaf_set.py", tmp_path, monkeypatch, capsys)
    with zipfile.ZipFile(tmp_path / "leaf_set.3mf") as z:
        model = z.read("3D/3dmodel.model").decode()
    assert model.count("<object ") == 2
    assert 'name="coaster"' in model and 'name="window"' in model


def test_the_pages_mark_the_names_as_provisional():
    for page in ("README.md", "30_minutes.md", "3_hours.md"):
        assert "D-222" in _page(page), page
    for name in ("lay_flat", "check", "stamp", "lithophane", "svg_shape", "solid.save([...])"):
        assert f"`{name}`" in _page("README.md"), name
