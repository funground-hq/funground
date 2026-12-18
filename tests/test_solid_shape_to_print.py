"""From a shape to a print, run as its pages say (FS-S-022; docs/solid/shape_to_print/).

The 30-minute page's key tag and the 3-hour page's worked answers: every line a page quotes is checked here, so a
change to the solid library that changes an answer fails a test, not a learner. Needs funground-solid (D-224).
"""
from __future__ import annotations

import math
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


# -- 3 days: a phone stand in parts that fit -------------------------------------------------------------------------

STAND = ["1. the ledge is 10.16 mm wide; the back's top is 73.4 mm up",
         "1. the phone goes 0.0 mm³ into the stand",
         "2. with 0.2 mm clearance the tabs and slots overlap by 0.0 mm³",
         "2. with -0.2 mm (slots smaller than tabs) they overlap by 61.44 mm³",
         "3. cheek 1: [70.0, 73.4, 4.0] mm, ok",
         "3. cheek 2: [70.0, 73.4, 4.0] mm, ok",
         "3. bar 1: [68.0, 10.0, 6.0] mm, ok",
         "3. bar 2: [68.0, 10.0, 6.0] mm, ok",
         "3. all four: 32 g of PLA if printed solid (1.24 g/cm³, typical)",
         "3. saved phone_stand.3mf: four parts, apart, flat on the bed"]
FIT = ["slot 1: 6.2 x 4.2 mm, a gap of 0.1 mm each side",
       "slot 2: 6.4 x 4.4 mm, a gap of 0.2 mm each side",
       "slot 3: 6.6 x 4.6 mm, a gap of 0.3 mm each side",
       "slot 4: 6.8 x 4.8 mm, a gap of 0.4 mm each side",
       "plate: ok",
       "key: ok"]


def test_the_stand_prints_what_the_3_day_page_says(tmp_path, monkeypatch, capsys):
    _sketch, out = _load("phone_stand.py", tmp_path, monkeypatch, capsys)
    assert [line for line in out.splitlines() if line[:2] in {"1.", "2.", "3."}] == STAND
    page = _page("3_days.md")
    for answer in STAND:
        assert answer in page, answer


def test_the_fit_test_prints_what_the_3_day_page_says(tmp_path, monkeypatch, capsys):
    _sketch, out = _load("fit_test.py", tmp_path, monkeypatch, capsys)
    assert [line for line in out.splitlines() if line.startswith(("slot", "plate", "key"))] == FIT
    page = _page("3_days.md")
    for answer in FIT:
        assert answer in page, answer


def test_the_clash_is_what_the_rectangles_predict(tmp_path, monkeypatch, capsys):
    sketch, _out = _load("phone_stand.py", tmp_path, monkeypatch, capsys)
    tab, tight = 6 * 4, (6 - 0.4) * (4 - 0.4)
    assert sketch["tight"] == pytest.approx(4 * (tab - tight) * 4)
    assert "**61.44 mm³**" in _page("3_days.md")


def test_the_phone_rests_on_the_stand_and_a_narrow_ledge_puts_it_into_the_lip(tmp_path, monkeypatch, capsys):
    sketch, _out = _load("phone_stand.py", tmp_path, monkeypatch, capsys)
    stand = sketch["near"] + sketch["far"]
    assert (sketch["phone"] & stand).volume == pytest.approx(0, abs=1e-6)
    assert (sketch["phone"].translate(0, -0.2, 0) & stand).volume > 1        # lower, it would go in: it rests on the ledge
    narrow, _out = _load("phone_stand.py", tmp_path, monkeypatch, capsys,
                         replace=("ledge = PHONE * math.sin(lean) + 2", "ledge = PHONE * math.sin(lean) - 1"))
    assert round((narrow["phone"] & narrow["near"] + narrow["far"]).volume, 1) == 10.4
    assert "goes 10.4 mm³ into the lip" in _page("3_days.md")


def test_each_tab_sits_in_its_slot(tmp_path, monkeypatch, capsys):
    sketch, _out = _load("phone_stand.py", tmp_path, monkeypatch, capsys)
    for one, (x, y) in zip(sketch["bars"], sketch["SLOTS"]):
        column = solid.box(6, 4, 100).translate(x - 3, y - 2, -10)      # the tab's outline, right across the stand
        assert (one & column).volume == pytest.approx(6 * 4 * 68)


def test_the_parts_lie_apart_on_the_bed(tmp_path, monkeypatch, capsys):
    sketch, _out = _load("phone_stand.py", tmp_path, monkeypatch, capsys)
    laid = sketch["laid"]
    together = laid[0]
    for part in laid[1:]:
        together = together + part
    assert together.volume == pytest.approx(sum(part.volume for part in laid))
    assert [round(n) for n in together.size[:2]] == [145, 105]
    assert "145 × 105 mm" in _page("3_days.md")


# -- the 3-week outline's example helpers (FS-S-025): standoffs and every pair checked --------------------------------

TRAY = ["1. the tray is 66.0 x 46.0 x 14.6 mm outside",
        "2. a screw should bite 9.5 mm³ into its standoff (the formula, for round holes)",
        "2. standoff 1 and screw 1: 9.5 mm³",
        "2. standoff 2 and screw 2: 9.5 mm³",
        "2. standoff 3 and screw 3: 9.5 mm³",
        "2. standoff 4 and screw 4: 9.5 mm³",
        "3. the tray with its standoffs: ok",
        "3. saved board_tray.3mf"]


def test_the_tray_prints_only_the_bites_that_are_meant(tmp_path, monkeypatch, capsys):
    _sketch, out = _load("board_tray.py", tmp_path, monkeypatch, capsys)
    assert [line for line in out.splitlines() if line[:2] in {"1.", "2.", "3."}] == TRAY
    assert "<- a mistake" not in out


def test_each_bite_is_what_the_formula_says(tmp_path, monkeypatch, capsys):
    sketch, _out = _load("board_tray.py", tmp_path, monkeypatch, capsys)
    for _a, _b, overlap in solid.clashes(sketch["parts"]):
        assert overlap == pytest.approx(sketch["bite"], rel=0.01)       # 64 flat sides make a circle a little small
    assert "9.5 mm³" in _page("3_weeks_outline.md")


def test_a_board_hole_1_mm_off_is_found(tmp_path, monkeypatch, capsys):
    sketch, _out = _load("board_tray.py", tmp_path, monkeypatch, capsys)
    parts = dict(sketch["parts"])
    parts["screw 2"] = parts["screw 2"].translate(1, 0, 0)          # where a hole 1 mm off would put it
    found = {(a, b) for a, b, _v in solid.clashes(parts)}
    assert ("board", "screw 2") in found
    assert ("standoff 2", "screw 2") in found


def test_parts_that_only_touch_do_not_clash(tmp_path, monkeypatch, capsys):
    sketch, _out = _load("board_tray.py", tmp_path, monkeypatch, capsys)
    found = {(a, b) for a, b, _v in solid.clashes(sketch["parts"])}
    assert ("tray", "standoff 1") not in found and ("standoff 1", "board") not in found


def test_a_standoff_hole_stops_at_the_floor(tmp_path, monkeypatch, capsys):
    sketch, _out = _load("board_tray.py", tmp_path, monkeypatch, capsys)
    post = sketch["parts"]["standoff 1"]
    assert post.size == pytest.approx((6, 6, 5), abs=0.01)
    assert post.volume == pytest.approx(math.pi / 4 * (6 ** 2 - 2.5 ** 2) * 5, rel=0.01)
    assert (post & sketch["tray"]).volume == pytest.approx(0, abs=0.001)     # stands on the floor, not in it


def test_the_tray_uses_the_library_s_standoff_and_clashes(tmp_path, monkeypatch, capsys):
    """SOL-28 (FS-S-037): the two helpers moved from this sketch into the library; the sketch defines neither."""
    sketch, _out = _load("board_tray.py", tmp_path, monkeypatch, capsys)
    assert "standoff" not in sketch and "clashes" not in sketch
    assert "solid.standoff(" in (FOLDER / "board_tray.py").read_text(encoding="utf-8")


# -- SOL-30: servo pockets and a one-servo stand-in, with the numbers physics needs (FS-S-026) ------------------------

def test_the_stand_in_has_no_clash_until_the_window_is_too_small(tmp_path, monkeypatch, capsys):
    sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    assert "3. clashes with 0.3 mm clearance: none" in out
    s = sketch["SERVOS"]["MG996R"]
    squeezed = (s["length"] * s["width"] - (s["length"] - 0.6) * (s["width"] - 0.6)) * sketch["WALL"]
    assert squeezed == pytest.approx(143.52)
    assert f"[('bracket', 'servo', {squeezed:.1f})]" in out


def test_every_size_says_where_it_comes_from(tmp_path, monkeypatch, capsys):
    sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    for name, s in sketch["SERVOS"].items():
        assert s["body_source"] and s["mass_source"], name
        assert f"1. {name}: body {s['length']} x {s['width']} x {s['height']} mm" in out
    assert out.count("tabs and holes typical") == 2
    assert "(typical)" in out and "100% infill" in out


def test_centre_of_mass_is_right_for_shapes_whose_centre_is_known(tmp_path, monkeypatch, capsys):
    sketch, _out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    com = sketch["centre_of_mass"]
    assert com(solid.box(10, 20, 30).translate(5, 0, 0)) == pytest.approx((10, 10, 15), abs=1e-4)
    # an L: a 30 x 10 x 10 bar and a 10 x 10 x 20 post on one end; by hand, x = (3000*15 + 2000*5) / 5000 = 11
    ell = solid.box(30, 10, 10) + solid.box(10, 10, 20).translate(0, 0, 10)
    assert com(ell) == pytest.approx((11, 5, (3000 * 5 + 2000 * 20) / 5000), abs=1e-4)


def test_the_masses_are_the_volumes_at_the_stated_density(tmp_path, monkeypatch, capsys):
    sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    assert "4. foot: 47.6 g, centre of mass (0.0600, 0.0400, 0.0020) m" in out      # 120 x 80 x 4 mm at 1.24 g/cm³
    for name in ("bracket", "body"):
        grams = sketch[name].volume / 1000 * sketch["PLA"]
        assert f"4. {name}: {grams:.1f} g" in out


def test_the_printed_parts_lie_apart_and_print_without_problems(tmp_path, monkeypatch, capsys):
    sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    laid = sketch["laid"]
    together = laid[0]
    for part in laid[1:]:
        together = together + part
    assert together.volume == pytest.approx(sum(part.volume for part in laid))
    assert all(sketch["corner"](part)[2] == pytest.approx(0, abs=1e-3) for part in laid)
    for name in ("foot", "bracket", "body"):
        assert f"5. {name}, as it prints: ok" in out


# -- SOL-31: a rocker foot, 100 mm in radius, that rests on its curve (FS-S-027) --------------------------------------

def test_the_rocker_foot_weighs_what_its_cross_section_says(tmp_path, monkeypatch, capsys):
    sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    r, half, top = 100, 60, 24
    under_the_arc = 2 * half * r - 2 * (half / 2 * math.sqrt(r ** 2 - half ** 2) + r ** 2 / 2 * math.asin(half / r))
    grams = (2 * half * top - under_the_arc) * 80 / 1000 * 1.24           # 765.0 mm² under the arc, 80 mm deep
    assert sketch["rocker"].volume / 1000 * 1.24 == pytest.approx(grams, rel=0.002)
    assert "6. the rocker foot: [120.0, 80.0, 24.0] mm, clashes: none" in out


def test_the_figure_rests_on_its_curve(tmp_path, monkeypatch, capsys):
    sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    assert sketch["gz"] < sketch["ROCKER"]
    assert "stable, it rolls back when tipped" in out
    lowest = sketch["corner"](sketch["rocker"])
    assert lowest[2] == pytest.approx(0, abs=1e-3)                    # it touches the bed ...
    middle = solid.box(2, 80, 1).translate(59, 0, 0)
    assert (sketch["rocker"] & middle).volume > 0                     # ... in the middle of its length, under the top


def test_the_solid_rocker_is_the_self_righting_contrast(tmp_path, monkeypatch, capsys):
    """The solid rocker carrying the MG996R stand-in is stable: held still it never falls. Physics' stand-in (below)
    is the opposite, which is what a controller needs."""
    _sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    assert "6. all of it: 317 g, centre of mass 27.0 mm up" in out and "stable, it rolls back when tipped" in out
    assert "6. so this one is a self-righting toy" in out


def test_the_rocker_foot_prints_upside_down_without_supports(tmp_path, monkeypatch, capsys):
    _sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    assert "6. rocker foot, as it prints (upside down): ok" in out
    assert (tmp_path / "rocker_foot.3mf").stat().st_size > 0


def test_physics_sg90_stand_in_has_its_ankle_at_the_rockers_middle(tmp_path, monkeypatch, capsys):
    """Physics' DD-017 stand-in: an SG90 and a body block 30 x 220 x 20 mm, the ankle 100 mm over the lowest point."""
    sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    ax, _ay, az = sketch["small"]["axis"]
    assert (ax, az) == pytest.approx((60, 100))
    for name in ("runner 1", "runner 2"):
        runner = sketch["figure"][name]
        assert sketch["corner"](runner)[2] == pytest.approx(0, abs=1e-3)
        assert (runner & solid.box(2, 80, 1).translate(59, 0, 0)).volume > 0       # it touches the bed under the ankle
    assert "clashes: none" in out.split("7. the ankle is at")[1].splitlines()[0]


def test_physics_sg90_stand_in_weighs_what_its_volumes_say_at_both_fills(tmp_path, monkeypatch, capsys):
    sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    body = sketch["small"]["body"]
    assert body.size == pytest.approx((30, 20, 220), abs=0.01)
    hole = math.pi * ((4.8 + 0.6) / 2) ** 2 * 20                     # the shaft's hole through the block
    assert body.volume == pytest.approx(30 * 20 * 220 - hole, rel=0.002)
    assert sketch["deck"].volume == pytest.approx(60 * 70 * 3)
    for name, part in sketch["figure"].items():
        full = part.volume / 1000 * 1.24
        assert f"7. 100% infill: {name}: {full:.1f} g" in out
        assert f"7. FILL, 30%: {name}: {full * 0.3:.1f} g" in out


def test_physics_sg90_stand_in_falls_when_the_servo_is_held_still(tmp_path, monkeypatch, capsys):
    """The opposite of the solid rocker above: top-heavy, so a controller has something to learn."""
    sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    assert all(height > sketch["ROCKER"] for height in sketch["heights"].values())
    lines = [line for line in out.splitlines() if "all of it, with the servo's 9 g" in line]
    assert len(lines) == 2 and all("UNSTABLE: held still, it falls" in line for line in lines)


def test_physics_sg90_stand_in_prints_without_supports_and_lies_apart(tmp_path, monkeypatch, capsys):
    sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    for name in sketch["as_printed"]:
        assert f"7. {name}, as it prints: ok" in out
    laid = [sketch["at"](sketch["as_printed"][n], *sketch["spots"][n]) for n in sketch["spots"]]
    together = laid[0]
    for part in laid[1:]:
        together = together + part
    assert together.volume == pytest.approx(sum(part.volume for part in laid))


def test_servo_stand_ins_corner_helper_reads_the_librarys_bounds(tmp_path, monkeypatch, capsys):
    """FS-S-031 (SOL-29): corner() now uses part.bounds(); it must agree with reading the triangles, as it once did."""
    sketch, _out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    for part in list(sketch["figure"].values()) + [sketch["rocker"], sketch["bracket"].lay_flat()]:
        points = solid.mesh_resource(part).vertices.tolist()
        from_triangles = tuple(min(p[axis] for p in points) * 1000 for axis in range(3))
        assert sketch["corner"](part) == pytest.approx(from_triangles, abs=0.01)
        assert part.bounds()[3:] == pytest.approx(part.size)


def test_imu_mount_sits_at_the_body_blocks_centre_with_the_chips_axes_on_the_bodys(tmp_path, monkeypatch, capsys):
    """FS-S-029: the GY-521's middle at the body block's centre of mass, 95.3 mm above the ankle, its face parallel to
    the body's outer face, its long edge along x; the trough stops above the shaft's hole."""
    sketch, out = _load("servo_stand_in.py", tmp_path, monkeypatch, capsys)
    body, mount = sketch["small"]["body"], sketch["mount"]
    _ax, _ay, az = sketch["small"]["axis"]
    assert sketch["bz"] - az == pytest.approx(95.3, abs=0.05)
    assert sketch["bx"] == pytest.approx(60, abs=0.01)
    x0, y0, z0 = sketch["corner"](mount)
    w, d, h = mount.size
    assert y0 + d == pytest.approx(sketch["corner"](body)[1], abs=1e-3)      # its back on the body's outer face
    assert (mount & body).volume == pytest.approx(0, abs=1e-6)
    assert x0 + w / 2 == pytest.approx(60, abs=0.01)                          # square to the body: centred in x
    assert d == pytest.approx(sketch["PLATE"] + sketch["POST"])               # the board stands off level
    assert z0 == pytest.approx(az + 8, abs=0.01)                              # the screw in the horn stays reachable
    line = next(line for line in out.splitlines() if line.startswith("8. the sensor mount"))
    assert "95.3 mm above the ankle" in line and "clashes: none" in line
    grams = mount.volume / 1000 * 1.24
    assert f"8. 100% infill: sensor mount: {grams:.2f} g" in out
    assert f"8. FILL, 30%: sensor mount: {grams * 0.3:.2f} g" in out
    assert "8. sensor mount, as it prints (on its back): ok" in out
    assert (tmp_path / "imu_mount.3mf").exists()
