"""Before printing, a saved file says what was not checked (FS-S-033, card SOL-13), in core's honest model."""
from __future__ import annotations

import warnings

import pytest

import funground_solid as solid
from funground.core_contracts import honest as core
from funground_solid import _checks, _honest


def _saved(capsys, part, path, **options):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        part.save(str(path), **options)
    return capsys.readouterr().out.splitlines(), [str(w.message) for w in caught]


def test_the_solid_library_uses_cores_honest_model():
    assert _honest.Explanation is core.Explanation and _honest.Assumption is core.Assumption
    assert _honest.Value is core.Value


@pytest.mark.parametrize("ending", [".3mf", ".stl"])
def test_without_a_printer_a_saved_file_says_the_checks_did_not_run(capsys, tmp_path, ending):
    out, warned = _saved(capsys, solid.box(20, 20, 5), tmp_path / f"tag{ending}")
    assert warned == []
    assert out[0].startswith(f"tag{ending}, not checked: whether it fits the bed")
    assert "thick enough" in out[0] and "overhangs" in out[0] and "printer=" in out[0]
    assert out[1] == f"tag{ending}, not checked: {_checks.ALWAYS_UNKNOWN}"


def test_a_glb_is_for_looking_at_so_it_says_nothing(capsys, tmp_path):
    out, warned = _saved(capsys, solid.box(20, 20, 5), tmp_path / "tag.glb")
    assert out == [] and warned == []


def test_with_a_printer_the_checks_ran_so_only_what_none_checks_is_said(capsys, tmp_path):
    printer = solid.printers()[0]
    out, warned = _saved(capsys, solid.box(20, 20, 5), tmp_path / "tag.3mf", printer=printer)
    assert warned == []
    assert not any("fits the bed" in line for line in out)
    assert f"tag.3mf, not checked: {_checks.ALWAYS_UNKNOWN}" in out


def test_with_a_printer_a_problem_warns_and_the_unknowns_still_print(capsys, tmp_path):
    printer = solid.printers()[0]
    too_big = solid.box(2000, 20, 5)
    out, warned = _saved(capsys, too_big, tmp_path / "big.3mf", printer=printer)
    assert any(w.startswith("before printing big.3mf:") for w in warned)
    assert f"big.3mf, not checked: {_checks.ALWAYS_UNKNOWN}" in out


def test_several_solids_in_one_file_say_each_unknown_once(capsys, tmp_path):
    parts = [solid.box(10, 10, 5), solid.box(10, 10, 5)]
    solid.save(parts, str(tmp_path / "two.3mf"), printer=solid.printers()[0])
    out = capsys.readouterr().out.splitlines()
    assert out.count(f"two.3mf, not checked: {_checks.ALWAYS_UNKNOWN}") == 1


def test_every_sentence_is_an_unknown_and_its_numbers_are_traced():
    """ADR-014 § 4: core's untraced() on each line the export prints, and on a full check's lines."""
    lines = _checks.not_checked_without_printer()
    lines += list(solid.check(solid.box(30, 0.3, 20)).lines)        # a thin wall: a problem, with its numbers
    assert all(line.kind in core.KINDS for line in lines)
    assert all(line.kind == "unknown" for line in _checks.not_checked_without_printer())
    for line in lines:
        assert core.untraced(line) == [], str(line)
