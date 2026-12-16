"""Print checks and printers by name (FS-S-011, cards FAB-19 and FAB-5 "fits the bed")."""
from __future__ import annotations

import re
import warnings

import pytest

from funground import solid
from funground.capabilities import FungroundWarning
from funground_solid import _checks, _honest

_NUMBER = re.compile(r"(?<![\w.#+-])-?\d+(?:\.\d+)?")


def traceable(line) -> list[str]:
    """ADR-P3 §4: the numbers in a sentence that none of its values accounts for, rounded as shown. Empty is good."""
    missing = []
    for shown in _NUMBER.findall(line.text):
        decimals = len(shown.split(".")[1]) if "." in shown else 0
        if not any(round(v.value, decimals) == float(shown) for v in line.values):
            missing.append(shown)
    return missing


def _all_lines():
    parts = [solid.box(20, 20, 20), solid.box(300, 20, 3), solid.box(200, 240, 30), solid.box(20, 20, 300),
             solid.cylinder(10, 3.14159)]
    for part in parts:
        for name in solid.printers():
            for material in ("PLA", "PETG", "ABS", "ASA", "TPU"):
                yield from solid.check(part, name, material)
        own = solid.printer(bed=(123.456, 200, 200), nozzle=0.6)
        yield from solid.check(part, own, "ABS")


# -- printers by name -------------------------------------------------------------------------------------------------

def test_printers_are_listed_and_found_by_name_whatever_the_capitals_and_spaces():
    names = solid.printers()
    assert "Prusa MK4" in names and len(names) >= 6
    assert solid.printer("prusa mk4") is solid.printer("Prusa  MK4") is solid.printer("PRUSA-MK4")
    assert solid.printer("Prusa MK4").bed == (250, 210, 220) and solid.printer("Prusa MK4").nozzle == 0.4


def test_an_unknown_printer_says_the_closest_name_and_the_whole_list():
    with pytest.raises(ValueError, match="Did you mean 'Prusa MK4'.*It knows: Prusa MK4"):
        solid.printer("Prusa MK3")


def test_your_own_printer_is_given_by_its_numbers():
    mine = solid.printer(bed=(200, 180, 150), nozzle=0.6)
    assert mine.bed == (200, 180, 150) and mine.nozzle == 0.6 and mine.nozzle_max is None
    assert solid.printer().name == "a typical printer"
    with pytest.raises(TypeError, match="not both"):
        solid.printer("Prusa MK4", bed=(1, 1, 1))
    with pytest.raises(TypeError, match="bed size too"):
        solid.printer(nozzle_max=250)
    with pytest.raises(ValueError, match="bigger than 0"):
        solid.printer(bed=(0, 10, 10))


# -- fits the bed: each outcome has a solid that shows it ------------------------------------------------------------

def test_a_part_that_fits_passes_with_its_size_and_the_beds():
    (line,) = [l for l in solid.check(solid.box(60, 24, 6), "Prusa MK4") if l.subject == "fits the bed"]
    assert line.kind == "result" and line.text == "fits the bed: 60 x 24 x 6 mm on a 250 x 210 x 220 mm bed"


def test_a_part_too_big_for_the_bed_is_a_problem_with_its_limit_and_where_the_limit_comes_from():
    result = solid.check(solid.box(300, 20, 3), "Prusa MINI+")
    (line,) = result.problems
    assert not result.ok and line.subject == "fits the bed" and line.kind == "diagnostic"
    assert "300 x 20 x 3 mm" in line.text and "180 x 180 x 180 mm" in line.text
    assert "(typical for this printer, not yet checked: check yours)" in line.text
    assert any(v.name == "bed.width" and v.source == "the maker's published figure, not yet checked (FS-S-011)"
               for v in line.values)
    assert solid.printer("Prusa MINI+").label == "typical"


def test_a_part_that_fits_only_turned_says_so_and_passes():
    (line,) = [l for l in solid.check(solid.box(200, 240, 30), "Prusa MK4") if l.subject == "fits the bed"]
    assert line.kind == "result" and "quarter turn" in line.text


def test_a_part_too_tall_is_a_problem():
    (line,) = solid.check(solid.box(20, 20, 300), "Prusa MK4").problems
    assert line.text.startswith("too tall for the printer: 300 mm tall") and "220 mm" in line.text


# -- material ---------------------------------------------------------------------------------------------------------

def test_a_material_that_needs_a_closed_case_is_a_problem_on_an_open_printer_and_fine_in_a_closed_one():
    open_ = solid.check(solid.box(20, 20, 20), "Prusa MK4", "ABS")
    closed = solid.check(solid.box(20, 20, 20), "Bambu Lab P1S", "ABS")
    assert [l.subject for l in open_.problems] == ["material"] and "warp" in open_.problems[0].text
    assert closed.ok


def test_a_nozzle_too_cool_for_the_material_is_a_problem():
    cool = solid.printer(bed=(200, 200, 200), nozzle_max=220)
    (line,) = solid.check(solid.box(20, 20, 20), cool, "PETG").problems
    assert "230 to 250 °C" in line.text and "220 °C" in line.text


def test_an_unknown_temperature_is_said_as_unknown_not_passed():
    result = solid.check(solid.box(20, 20, 20), solid.printer(bed=(200, 200, 200)))
    assert result.ok
    assert any(l.subject == "material" and l.kind == "unknown" for l in result.unknowns)


def test_an_unknown_material_is_refused_with_the_list():
    with pytest.raises(ValueError, match="It knows: PLA, PETG"):
        solid.check(solid.box(20, 20, 20), "Prusa MK4", "nylon")


# -- the honest model ----------------------------------------------------------------------------------------------

def test_checks_not_built_yet_are_unknown_never_passed():
    result = solid.check(solid.box(20, 20, 20), "Prusa MK4")
    unknown = {l.subject for l in result.unknowns}
    assert {"thin walls", "overhangs", "the slicer"} <= unknown
    assert result.ok and "0.8 mm (two nozzle widths)" in str(result)


def test_every_line_is_an_explanation_and_every_number_in_it_is_in_its_values():
    seen = 0
    for line in _all_lines():
        assert isinstance(line, _honest.Explanation) and line.kind in ("result", "diagnostic", "unknown")
        assert traceable(line) == [], line.text
        seen += 1
    assert seen > 900


def test_numbers_are_shown_to_three_figures_without_exponents():
    assert [_checks.sig(x) for x in (300, 3.14159, 0.0008, 12345.6, 0.1)] == ["300", "3.14", "0.0008", "12346", "0.1"]


def test_printing_a_check_reads_as_a_list():
    text = str(solid.check(solid.box(300, 20, 3), "Prusa MINI+"))
    assert text.splitlines()[0] == "on Prusa MINI+, in PLA:"
    assert "  PROBLEM     too big for the bed" in text and "  not checked " in text


def test_an_empty_solid_is_refused():
    with pytest.raises(ValueError, match="empty"):
        solid.check(solid.box(10, 10, 10) - solid.box(20, 20, 20).move(-5, -5, -5), "Prusa MK4")


# -- flagged before export -----------------------------------------------------------------------------------------

def test_save_with_a_printer_warns_about_each_problem_and_still_saves(tmp_path):
    path = tmp_path / "long.3mf"
    with pytest.warns(FungroundWarning, match="before printing long.3mf: fits the bed: too big for the bed"):
        solid.box(300, 20, 3).save(str(path), printer="Bambu Lab A1 mini")
    assert path.exists()


def test_save_without_a_printer_or_without_problems_is_silent(tmp_path):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        solid.box(300, 20, 3).save(str(tmp_path / "a.stl"))
        solid.box(20, 20, 3).save(str(tmp_path / "b.stl"), printer="Prusa MK4")
