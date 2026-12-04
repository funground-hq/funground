"""The box library (S-396, S-409; contract BX1 to BX6; guide project 12): `from funground import box`.

Joints, loose faces, hinges, holes and engraving on lettered faces, the files it saves, and the three sketches of
examples/make/box/ run as printed. Brought from spike 37, where the same faces matched gallery projects/10 and the
maintainer's maker box part by part.
"""
from __future__ import annotations

import pytest

import funground as f
from conftest import ROOT, reset_funground, run_sketch
from funground import box
from funground.box import CLEARANCE, NEIGHBOURS, Box

FOLDER = ROOT / "examples" / "make" / "box"
SKETCHES = {"first_box.py": ["first_box"], "sun_box.py": ["sun_box_plywood", "sun_box_acrylic"],
            "pencil_box.py": ["pencil_box"], "kerf_test.py": ["kerf_test"]}
ASSEMBLY = {"first_box.py": "first_box", "sun_box.py": "sun_box", "pencil_box.py": "pencil_box"}   # D-205


def area(builder) -> float:
    """The area of a path made of straight lines (curves are taken by their end points: close enough for circles
    only as a check that nothing is missing, which is why holes are compared by their bounds below)."""
    total, start, last = 0.0, None, None
    for seg in builder.geometry.segments:
        kind = seg[0]
        if kind == "move":
            start = last = seg[1]
        elif kind in ("line", "cubic"):
            point = seg[-1]
            total += last[0] * point[1] - point[0] * last[1]
            last = point
        elif kind == "close" and start is not None:
            total += last[0] * start[1] - start[0] * last[1]
            last = start
    return abs(total) / 2


def lie(shape, turn: int, mirror: bool):
    """The shape turned and mirrored, moved back so its bounds start at (0, 0)."""
    shape = shape.rotate(turn)
    if mirror:
        shape = shape.scale(-1, 1)
    x, y, _, _ = shape.bounds()
    return shape.translate(-x, -y)


def best_match(mine, theirs) -> tuple[float, float]:
    """(xor area in mm2, largest bounds difference in mm) for the best of the eight ways mine can lie."""
    results = []
    for turn in (0, 90, 180, 270):
        for mirror in (False, True):
            a = lie(mine, turn, mirror)
            ab, tb = a.bounds(), theirs.bounds()
            results.append((area(a ^ theirs), max(abs(p - q) for p, q in zip(ab, tb))))
    return min(results)


def cut_shape(b: Box, letter: str):
    """The face's outline with its cuts (the hinges' and the face's own) taken out, as save() cuts it, kerf aside."""
    shape = b.outline(letter)
    face = b._faces.get(letter)
    for hole in b._hinge_holes(letter) + (face.holes if face else []):
        shape = shape - hole
    return shape


def make(width=100, depth=80, height=60, t=3, kerf=0.2):
    b = Box()
    b.size(width, depth, height)
    b.material("MDF", thickness=t, kerf=kerf)
    return b


def test_needs_size_and_material():
    with pytest.raises(RuntimeError, match="size and material"):
        Box().check()


def test_iso_letters_and_sizes():
    b = make()
    assert [b.size_of(x) for x in "ABCDEF"] == [(100, 60), (100, 80), (80, 60), (80, 60), (100, 80), (100, 60)]
    inside = Box()
    inside.size(94, 74, 54, inside=True)
    inside.material("MDF", thickness=3, kerf=0.2)
    assert inside.size_of("A") == (100, 60)


def test_views_are_consistent():
    """Each face is a neighbour of each of its neighbours, and opposite faces never meet."""
    for a, around in NEIGHBOURS.items():
        assert len(set(around)) == 4
        for b in around:
            assert a in NEIGHBOURS[b]
    for a, b in ("AF", "BE", "CD"):
        assert b not in NEIGHBOURS[a]


def test_every_shared_side_fits():
    """Where two faces meet, the bands each owns along the side fill it exactly: no overlap, no gap."""
    b = make(160, 100, 65)
    b.join("BA BC", "butt")
    for a in "ABCDEF":
        w, h = b.size_of(a)
        for other, length in zip(NEIGHBOURS[a], (w, h, w, h)):
            pieces = sorted([(round(x, 6), round(x + s, 6)) for x, s in b._pieces(length, a, other)] +
                            [(round(x, 6), round(x + s, 6)) for x, s in b._pieces(length, other, a)])
            assert pieces[0][0] == 3 and pieces[-1][1] == length - 3, (a, other)
            assert all(p[1] == q[0] for p, q in zip(pieces, pieces[1:])), (a, other)


def test_butt_top_on_the_walls():
    b = make(160, 100, 65)
    b.join("BA BC BD BF", "butt")                 # the top face's four sides, the top covering
    assert best_match(b.outline("B"), f.path().rect(0, 0, 160, 100)) == (0, 0)
    assert b.outline("A").bounds() == pytest.approx((0, 3, 160, 62), abs=1e-4)


def test_butt_order_first_face_covers():
    b = make()
    b.join("AB", "butt")                          # the front's top side: the front covers the top's edge
    assert b.outline("A").bounds()[1] == 0
    assert b.outline("B").bounds()[3] == pytest.approx(77, abs=1e-4)


def test_corner_cycle_is_refused():
    b = make()
    b.join("BC CA AB", "butt")                    # top over left, left over front, front over top
    with pytest.raises(ValueError, match="go round in a circle"):
        b.check()


def test_opposite_faces_are_not_a_side():
    with pytest.raises(ValueError, match="opposite"):
        make().join("AF", "butt")
    with pytest.raises(ValueError, match="joint is one of"):
        make().join("AB", "glue")


def test_left_out():
    b = make(160, 100, 65)
    b.leave_out("B")
    assert b.faces() == list("ACDEF") and b.joint("A", "B") == "none" and "left out: B" in b.report()


def test_loose_on_lid_is_full_size_and_walls_shorter():
    b = make(120, 120, 70)
    b.loose("B", "on", material="acrylic", thickness=4, kerf=0.15)
    assert b.size_of("B") == (120, 120) and b.size_of("A") == (120, 66) and b.size_of("C") == (120, 66)
    assert best_match(b.outline("B"), f.path().rect(0, 0, 120, 120)) == (0, 0)
    assert [m[0] for m, _ in b._sheets()] == ["MDF", "acrylic"]
    assert b.joint("A", "B") == "loose"


def test_loose_in_lid_drops_between_the_walls():
    b = make(160, 100, 65)
    b.loose("B", "in", gap=0.2)
    assert b.size_of("B") == pytest.approx((160 - 6 - 0.4, 100 - 6 - 0.4))
    assert b.size_of("A") == (160, 65)             # the walls keep their height


def test_two_loose_on_faces_that_meet_are_refused():
    b = make()
    b.loose("B", "on")
    b.loose("A", "on")
    with pytest.raises(ValueError, match="both sit"):
        b.check()


def test_bought_hinge_holes_and_parts_list():
    b = make(120, 120, 70)
    b.loose("B", "on")
    b.hinge("BF", length=25, leaf=10, bolt="M2", count=2)
    lid, wall = b._hinge_holes("B"), b._hinge_holes("F")
    assert len(lid) == len(wall) == 4
    x, y, w, h = lid[0].bounds()
    assert (x + w / 2, y + h / 2) == pytest.approx((120 / 4 - 25 / 4, 6), abs=1e-3)   # 6 mm from the pin
    assert w == pytest.approx(CLEARANCE["M2"], abs=1e-3)
    x, y, w, h = wall[0].bounds()
    assert y + h / 2 == pytest.approx(3, abs=1e-3)       # the pin is the lid's 3 mm above the wall's top side
    assert "8 x M2 x 8 mm bolts and 8 M2 nuts" in b.report() and b.joint("F", "B") == "hinge"


def test_hinge_needs_a_lid_on_and_a_bought_kind():
    b = make()
    b.hinge("BF")
    with pytest.raises(ValueError, match="loose \"on\""):
        b.check()
    with pytest.raises(ValueError, match="living hinge is not built"):
        make().hinge("BF", kind="living")


def test_hole_in_a_joint_band_is_refused():
    b = make()
    face = b.face("A")
    face.circle(50, 58, 4)                         # 1 mm from the bottom side, where E joins
    with pytest.raises(ValueError, match="side AE"):
        b._check_hole("A", face.holes[0])


def test_notch_in_a_free_side_is_allowed():
    b = make()
    b.leave_out("B")
    b.face("A").rect(40, 0, 20, 3)
    shape = cut_shape(b, "A")
    assert not shape.contains(50, 1) and shape.contains(30, 1)


def test_cuts_follow_translate_rotate_push_pop():
    face = make().face("A")
    face.translate(50, 30)
    face.rotate(90)
    face.rect(-10, -2, 20, 4)                      # turned upright about (50, 30)
    face.push()
    face.translate(100, 0)
    face.pop()
    face.circle(0, 15, 4)                          # after the pop, still turned: 15 down the turned y is 15 left
    assert face.holes[0].bounds() == pytest.approx((48, 20, 4, 20), abs=1e-3)
    x, y, w, h = face.holes[1].bounds()
    assert (x + w / 2, y + h / 2) == pytest.approx((35, 30), abs=1e-3)


def test_lines_cut_and_engrave_only_shapes():
    face = make().face("A")
    face.line(10, 10, 90, 10)
    assert len(face.lines) == 1 and not face.holes
    with pytest.raises(RuntimeError, match="can only be engraved"):
        face.arc(50, 30, 10, 10, 0, 90)
    with pytest.raises(RuntimeError, match="leave the face"):
        face.reset_matrix()
    with pytest.raises(AttributeError, match="a face has no"):
        face.size(10, 10)


def test_faces_start_clean_each_frame():
    b = make()
    b.face("A").circle(50, 30, 4)
    assert len(b.face("A").holes) == 1            # the same frame: the same face
    b._frame = -5                                 # as if a new frame had begun
    assert b.face("A").holes == []


def test_sheet_too_small():
    b = make(300, 200, 150)
    b.sheet("A4")
    with pytest.raises(ValueError, match="do not fit"):
        b.check()


def test_save_writes_one_set_per_material(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    f.size(400, 300)
    b = make(100, 80, 60)
    b.loose("B", "on", material="acrylic", kerf=0.15)
    face = b.face("A")
    face.circle(50, 30, 10)
    face.engrave()
    face.text("hi", 50, 45)
    b.save("good")
    for name in ("good_MDF", "good_acrylic"):
        for kind in ("pdf", "svg", "dxf"):
            assert (tmp_path / f"{name}.{kind}").stat().st_size > 0
    svg = (tmp_path / "good_MDF.svg").read_text()
    assert 'stroke="rgb(100%, 0%, 0%)"' in svg and 'fill="rgb(0%, 0%, 100%)"' in svg   # red cut, blue engraved


def test_added_handle_on_a_loose_lid_and_refused_on_a_joined_side():
    b = make(160, 100, 65)
    b.loose("B", "in")
    face = b.face("B")
    face.add()
    face.rect(-18.2, 21.8, 25.2, 50, 7)
    left, top, right, bottom = b._extent("B")
    assert left == pytest.approx(-18.2) and right == pytest.approx(153.6)
    assert (cut_shape(b, "B") | face.adds[0]).contains(-10, 40)
    joined = make()
    face = joined.face("A")
    face.add()
    face.rect(-5, 20, 10, 10)                     # out past the front's left side, where C joins
    with pytest.raises(ValueError, match="reaches out past its side AC"):
        joined._check_added("A", face.adds[0])
    with pytest.raises(RuntimeError, match="only a closed shape"):
        face.line(0, 0, 10, 10)


def test_a_material_can_have_its_own_sheet():
    b = make(160, 100, 65)
    b.loose("B", "in", material="acrylic")
    b.sheet("A4", material="acrylic")
    assert [b._sheet_size(m) for m, _ in b._sheets()] == [(420, 297), (297, 210)]


def test_thread_hinge_holes_and_cord():
    b = make(120, 120, 70)
    b.loose("B", "on")
    b.hinge("BF", kind="thread", hole=2, pitch=10, inset=6)
    lid, wall = b._hinge_holes("B"), b._hinge_holes("F")
    assert len(lid) == len(wall) == 11                         # 120 mm side, clear of 3 + 5 mm at each end
    centres = sorted(round(h.bounds()[0] + h.bounds()[2] / 2, 3) for h in lid)
    assert centres[0] == pytest.approx(10) and centres[-1] == pytest.approx(110)
    assert all(round(h.bounds()[1] + h.bounds()[3] / 2, 3) == pytest.approx(6) for h in lid)   # 6 from the corner
    assert all(round(h.bounds()[1] + h.bounds()[3] / 2, 3) == pytest.approx(3) for h in wall)  # less the lid's 3
    assert "11 holes of 2 mm" in b.report() and "elastic cord" in b.report()


@pytest.mark.parametrize("name", sorted(SKETCHES))
def test_sketches_run_and_save_their_files(name, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    sketch = tmp_path / name
    sketch.write_text((FOLDER / name).read_text(encoding="utf-8"), encoding="utf-8")
    run_sketch(sketch, frames=2)
    for base in SKETCHES[name]:
        for kind in ("pdf", "svg", "dxf"):
            assert (tmp_path / f"{base}.{kind}").stat().st_size > 0, f"{base}.{kind}"
    if name in ASSEMBLY:
        assert (tmp_path / f"{ASSEMBLY[name]}_assembly.pdf").stat().st_size > 0
    assert "Saved" in capsys.readouterr().out


def label_texts(b, letter, face=None):
    """The labels a face gets, each as its bounds, with the face's size and thickness."""
    return [label.bounds() for label in b._labels(letter, face)]


def test_a_plain_face_is_labelled_with_its_letter_and_the_faces_it_meets():
    """D-205: its letter and "to X" for each side where a face of the box meets it, inside the joints' bands."""
    f.size(400, 300)
    b = make()
    w, h = b.size_of("A")
    labels = label_texts(b, "A")
    assert len(labels) == 5                                       # A, to B, to D, to E, to C
    for x, y, across, down in labels:
        assert 3 < x and x + across < w - 3 and 3 < y and y + down < h - 3
    b.leave_out("B")
    assert len(label_texts(b, "A")) == 4                          # no "to B" once B is left out


def test_a_face_that_engraves_gets_no_labels_but_one_that_only_cuts_does():
    f.size(400, 300)
    b = make()
    face = b.face("A")
    face.circle(50, 30, 10)                                       # a hole in the middle: the letter moves off it
    hx, hy, hw, hh = face.holes[0].bounds()
    assert all(x + across < hx or x > hx + hw or y + down < hy or y > hy + hh
               for x, y, across, down in label_texts(b, "A", face))
    assert len(label_texts(b, "A", face)) == 5
    face.engrave()
    face.text("hi", 50, 45)
    assert face.engraved and label_texts(b, "A", face) == []


def test_the_pencil_box_lid_has_a_tab_over_the_front_notch(tmp_path, monkeypatch):
    """pencil_box.py shows all three modes: a notch cut in the front, a tab added to the lid, the name engraved."""
    monkeypatch.chdir(tmp_path)
    run_sketch(FOLDER / "pencil_box.py", frames=1)
    sketch_box = box._box                                       # the box the sketch made
    (tab,) = sketch_box._faces["B"].adds
    x, y, across, down = tab.bounds()
    lid_width, lid_depth = sketch_box.size_of("B")
    assert y + down == pytest.approx(lid_depth + 12)             # 12 mm out past the lid's front edge
    assert y < lid_depth                                          # and joined to the lid
    (notch,) = sketch_box._faces["A"].holes
    nx, ny, n_across, n_down = notch.bounds()
    assert x + across / 2 == pytest.approx(lid_width / 2) == pytest.approx(nx + n_across / 2)   # over the notch


def test_the_module_adds_nothing_to_f():
    assert "box" not in f._PUBLIC_NAMES and not hasattr(f, "size_of")


def test_the_dxf_has_a_layer_for_cuts_and_one_for_engraving(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    f.size(400, 300)
    b = make()
    face = b.face("A")
    face.circle(50, 30, 10)
    face.engrave()
    face.text("hi", 50, 45)
    b.save("layers")
    dxf = (tmp_path / "layers.dxf").read_text(encoding="utf-8")
    assert {"RED", "BLUE"} <= set(dxf.splitlines())


def test_each_sketch_starts_with_a_new_box():
    """Play runs one sketch after another in the same Python: a lid or hinge must not carry over (S-409)."""
    box.size(100, 80, 60)
    box.material("MDF", thickness=3, kerf=0.2)
    box.leave_out("B")
    assert box.faces() == list("ACDEF")
    reset_funground()                          # what a new run does: a new sketch
    with pytest.raises(RuntimeError):
        box.check()                            # no size or material yet
    box.size(100, 80, 60)
    box.material("MDF", thickness=3, kerf=0.2)
    assert box.faces() == list("ABCDEF")
