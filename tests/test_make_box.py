"""The box library preview (S-396, S-408; guide project 14): examples/make/box/.

Its sketches run as printed and save their files; the library's joints, holes, lids and hinges are checked on their
own. The full tests come with S-409, when the library moves into funground.
"""
from __future__ import annotations

import importlib.util

import pytest

import funground as f
from conftest import ROOT, run_sketch

FOLDER = ROOT / "examples" / "make" / "box"
SKETCHES = {"first_box.py": ["first_box"], "sun_box.py": ["sun_box_plywood", "sun_box_acrylic"],
            "pencil_box.py": ["pencil_box"]}


def load_box():
    spec = importlib.util.spec_from_file_location("box_preview", FOLDER / "box.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


box = load_box()


def make(width=100, depth=80, height=60, t=3, kerf=0.2):
    b = box.Box()
    b.size(width, depth, height)
    b.material("MDF", thickness=t, kerf=kerf)
    return b


@pytest.mark.parametrize("name", sorted(SKETCHES))
def test_sketches_run_and_save_their_files(name, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    sketch = tmp_path / name
    sketch.write_text((FOLDER / name).read_text(encoding="utf-8"), encoding="utf-8")
    (tmp_path / "box.py").write_text((FOLDER / "box.py").read_text(encoding="utf-8"), encoding="utf-8")
    run_sketch(sketch, frames=2)
    for base in SKETCHES[name]:
        for kind in ("pdf", "svg", "dxf"):
            assert (tmp_path / f"{base}.{kind}").stat().st_size > 0, f"{base}.{kind}"
    assert "Saved" in capsys.readouterr().out


def test_views_are_consistent():
    for a, around in box.NEIGHBOURS.items():
        assert len(set(around)) == 4 and all(a in box.NEIGHBOURS[b] for b in around)
    for a, b in ("AF", "BE", "CD"):
        assert b not in box.NEIGHBOURS[a]


def test_sizes_by_face_letter():
    b = make()
    assert [b.size_of(x) for x in "ABCDEF"] == [(100, 60), (100, 80), (80, 60), (80, 60), (100, 80), (100, 60)]


def test_every_shared_side_fits():
    """Where two faces meet, the bands each owns along the side fill it exactly: no overlap, no gap."""
    b = make(160, 100, 65)
    b.join("BA BC", "butt")
    for a in "ABCDEF":
        w, h = b.size_of(a)
        for other, length in zip(box.NEIGHBOURS[a], (w, h, w, h)):
            pieces = sorted([(round(x, 6), round(x + s, 6)) for x, s in b._pieces(length, a, other)] +
                            [(round(x, 6), round(x + s, 6)) for x, s in b._pieces(length, other, a)])
            assert pieces[0][0] == 3 and pieces[-1][1] == length - 3, (a, other)
            assert all(p[1] == q[0] for p, q in zip(pieces, pieces[1:])), (a, other)


def test_loose_lid_and_its_sheet():
    b = make(120, 120, 70)
    b.loose("B", "on", material="acrylic", thickness=4, kerf=0.15)
    b.sheet("A4", material="acrylic")
    assert b.size_of("B") == (120, 120) and b.size_of("A") == (120, 66)
    assert [b._sheet_size(m) for m, _ in b._sheets()] == [(420, 297), (297, 210)]


def test_hinges():
    b = make(120, 120, 70)
    b.loose("B", "on")
    b.hinge("BF", bolt="M2")
    assert len(b._hinge_holes("B")) == len(b._hinge_holes("F")) == 4
    assert "8 x M2 x 8 mm bolts and 8 M2 nuts" in b.report()
    t = make(120, 120, 70)
    t.loose("B", "on")
    t.hinge("BF", kind="thread")
    assert len(t._hinge_holes("B")) == 11 and "elastic cord" in t.report()


def test_hole_in_a_joint_band_is_refused():
    b = make()
    face = b.face("A")
    face.circle(50, 58, 4)                      # 1 mm from the bottom side, where E joins
    with pytest.raises(ValueError, match="side AE"):
        b._check_hole("A", face.holes[0])


def test_cuts_follow_turning():
    face = make().face("A")
    face.translate(50, 30)
    face.rotate(90)
    face.rect(-10, -2, 20, 4)
    assert face.holes[0].bounds() == pytest.approx((48, 20, 4, 20), abs=1e-3)


def test_the_files_are_red_cuts_and_blue_engraving(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    f.size(400, 300)
    b = make()
    face = b.face("A")
    face.circle(50, 30, 10)
    face.engrave()
    face.text("hi", 50, 45)
    b.save("box_test")
    svg = (tmp_path / "box_test.svg").read_text(encoding="utf-8")
    assert 'stroke="rgb(100%, 0%, 0%)"' in svg and 'fill="rgb(0%, 0%, 100%)"' in svg
    dxf = (tmp_path / "box_test.dxf").read_text(encoding="utf-8")
    assert "\nRED\n" in dxf and "\nBLUE\n" in dxf
