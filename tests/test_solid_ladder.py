"""The learner ladder for solids, run end to end (FS-S-007, FS-S-008, FS-S-009; charter §9).

Each rung's path is run the way its lesson asks a learner to: change a value and see the effect (30 minutes),
predict, measure and explain the difference (3 hours), design, check the balance, hand over to physics, save and
read back (3 days). Needs funground-solid (D-224), as the other solid examples do.
"""
from __future__ import annotations

import math
import re
import runpy
import zipfile

import pytest

pytest.importorskip("funground_solid")

import funground as f
from conftest import ROOT
from funground import solid

FOLDER = ROOT / "examples" / "make" / "solid"


def _load(name, tmp_path, monkeypatch, replace=None):
    """Run a sketch's top level (not its window), with one value changed as a learner would change it."""
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(f, "run", lambda *a, **k: None)
    source = (FOLDER / name).read_text(encoding="utf-8")
    if replace:
        old, new = replace
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    path = tmp_path / name
    path.write_text(source, encoding="utf-8")
    return runpy.run_path(str(path))


def _numbers(readout):
    ml = float(re.search(r"holds (\d+) ml", readout).group(1))
    grams = float(re.search(r"(\d+) g of PLA", readout).group(1))
    return ml, grams


# -- 30 minutes: change one value, see the effect --------------------------------------------------------------------

def test_spark_reads_out_what_the_cup_holds_and_weighs(tmp_path, monkeypatch):
    sketch = _load("cup_spark.py", tmp_path, monkeypatch)
    assert sketch["readout"] == "holds 222 ml · 64 g of PLA if printed solid · printable: True"


def test_spark_says_what_its_numbers_assume(tmp_path, monkeypatch):
    weight, holds = _load("cup_spark.py", tmp_path, monkeypatch)["assumptions"]
    assert weight.startswith("weight (typical): PLA at 1.24 g/cm³, 100% solid") and "infill weighs less" in weight
    assert holds.startswith("holds: filled to the brim, inside the flat-sided wall")


def test_design_says_its_numbers_are_predictions(tmp_path, monkeypatch):
    weight, lean = _load("cup_profile.py", tmp_path, monkeypatch)["ASSUMPTIONS"]
    assert weight.startswith("weight (typical)") and lean.startswith("lean (your prediction)")


@pytest.mark.parametrize("change, holds, weighs", [
    (("WALL = 2.5 ", "WALL = 4 "), "less", "more"),
    (("HEIGHT = 80 ", "HEIGHT = 120 "), "more", "more"),
    (("FLARE = 6 ", "FLARE = 0 "), "less", "less"),
], ids=["thicker wall", "taller", "straight sides"])
def test_spark_one_change_moves_the_numbers_the_right_way(tmp_path, monkeypatch, change, holds, weighs):
    before = _numbers(_load("cup_spark.py", tmp_path, monkeypatch)["readout"])
    after = _numbers(_load("cup_spark.py", tmp_path, monkeypatch, change)["readout"])
    for b, a, way in zip(before, after, (holds, weighs)):
        assert (a < b) if way == "less" else (a > b)


def test_spark_the_numbers_on_the_lesson_page(tmp_path, monkeypatch):
    """docs/solid/ladder/30_minutes.md and README.md quote this change."""
    after = _load("cup_spark.py", tmp_path, monkeypatch, ("WALL = 2.5 ", "WALL = 4 "))["readout"]
    assert _numbers(after) == (201, 90)


# -- 3 hours: predict, measure, explain the difference ---------------------------------------------------------------

def test_predict_the_flat_sides_explain_the_whole_difference(tmp_path, monkeypatch):
    sketch = _load("cup_predict.py", tmp_path, monkeypatch)
    rows = sketch["rows"]
    assert [n for n, _, _ in rows] == [8, 16, 64, 256]
    for n, predicted, measured in rows:
        assert measured < predicted
        assert predicted - measured == pytest.approx(sketch["cut_off"](n), abs=1e-6)   # millilitres
    differences = [p - m for _, p, m in rows]
    assert differences == sorted(differences, reverse=True)


def test_predict_the_formula_is_the_frustum(tmp_path, monkeypatch):
    sketch = _load("cup_predict.py", tmp_path, monkeypatch)
    r1, r2, h = 27.5, 33.5, 76
    assert sketch["predicted"]() == pytest.approx(math.pi * h * (r1 * r1 + r1 * r2 + r2 * r2) / 3 / 1000)


# -- 3 days: design it, check its balance, drop it, print it ---------------------------------------------------------

def _balance_from_mesh(cup):
    """The balance height in mm, from the mesh itself: a sum over tetrahedra from the origin."""
    vertices, triangles = solid.mesh_resource(cup)
    volume = moment = 0.0
    for i, j, k in triangles.tolist():
        a, b, c = (vertices[i].tolist(), vertices[j].tolist(), vertices[k].tolist())
        v = (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
             + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
        volume += v
        moment += v * (a[2] + b[2] + c[2]) / 4
    return moment / volume * 1000                                  # metres to mm


def test_design_clicks_become_millimetres(tmp_path, monkeypatch):
    sketch = _load("cup_profile.py", tmp_path, monkeypatch)
    assert sketch["to_mm"](40 + 30 * 4, 440 - 60 * 4) == (30.0, 60.0)
    assert sketch["to_mm"](40 + 4 * 12.3, 440) == (12.5, 0.0)


def test_design_the_balance_point_from_the_profile_matches_the_mesh(tmp_path, monkeypatch):
    sketch = _load("cup_profile.py", tmp_path, monkeypatch)
    profile = sketch["PROFILE"]
    assert sketch["balance"](profile) == pytest.approx(_balance_from_mesh(sketch["make_cup"](profile)), rel=0.01)


def test_design_a_wider_base_leans_further(tmp_path, monkeypatch):
    sketch = _load("cup_profile.py", tmp_path, monkeypatch)
    narrow = [(0, 0), (20, 0), (32, 60), (28, 60), (17, 4), (0, 4)]
    wide = [(0, 0), (40, 0), (32, 60), (28, 60), (36, 4), (0, 4)]
    assert sketch["lean"](wide) > sketch["lean"](narrow)


def test_design_the_numbers_on_the_lesson_page(tmp_path, monkeypatch):
    """docs/solid/ladder/3_days.md quotes these."""
    sketch = _load("cup_profile.py", tmp_path, monkeypatch)
    assert sketch["report"](sketch["PROFILE"]) == "65 g of PLA if printed solid · leans 49° before it tips · printable: True"
    wide = [(0, 0), (40, 0), (32, 60), (28, 60), (36, 4), (0, 4)]
    assert f"{sketch['lean'](wide):.0f}" == "61"


def test_the_three_day_path_end_to_end(tmp_path, monkeypatch):
    sketch = _load("cup_profile.py", tmp_path, monkeypatch)
    profile = sketch["PROFILE"]
    cup = sketch["make_cup"](profile)
    assert cup.is_printable()
    resource = solid.mesh_resource(cup)                                    # day 2: what physics takes
    assert resource.units == "m" and not resource.exact
    assert any("48 steps" in str(line) for line in resource.approximations)
    cup.save(tmp_path / "cup_profile.3mf")                                 # day 3: what the slicer reads
    with zipfile.ZipFile(tmp_path / "cup_profile.3mf") as z:
        model = z.read("3D/3dmodel.model").decode()
    assert 'unit="millimeter"' in model
    points = [tuple(float(v) for v in m) for m in re.findall(r'x="([^"]+)" y="([^"]+)" z="([^"]+)"', model)]
    tris = [tuple(int(v) for v in m) for m in re.findall(r'v1="(\d+)" v2="(\d+)" v3="(\d+)"', model)]
    volume = sum(
        (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
        for a, b, c in ((points[i], points[j], points[k]) for i, j, k in tris))
    assert volume == pytest.approx(cup.volume, rel=1e-3)                  # the file holds the cup that was weighed


def test_the_three_day_path_hands_over_to_physics(tmp_path, monkeypatch):
    three = pytest.importorskip("funground_physics.three")                # physics' own repository: skipped without it
    sketch = _load("cup_profile.py", tmp_path, monkeypatch)
    cup = sketch["make_cup"](sketch["PROFILE"])
    world = three.World()
    body = world.mesh((0, 0, 0.005), solid.mesh_resource(cup), collide="pieces", density=1.24,
                      volume=cup.volume / 1e9)
    assert body.mass * 1000 == pytest.approx(cup.volume / 1000 * 1.24, rel=1e-6)
