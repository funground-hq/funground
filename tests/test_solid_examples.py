"""The sketches of examples/make/solid/ run as printed and save what they say (S-455 spike).

They need funground-solid (D-224); without it they are skipped, as the models examples are without funground-ml."""
from __future__ import annotations

import pytest

pytest.importorskip("funground_solid")    # a separate install (D-224): CI runs this after funground-solid

from conftest import ROOT, run_sketch

FOLDER = ROOT / "examples" / "make" / "solid"
SKETCHES = {"name_tag.py": ["name_tag.3mf"],
            "pencil_pot.py": ["pencil_pot.3mf", "pencil_pot.png"],     # hollow (FS-S-034, SOL-7)
            "twisted_vase.py": ["twisted_vase.3mf", "twisted_vase.png"],
            "parametric_box.py": ["parametric_box.3mf", "parametric_box.png"],
            "noise_coaster.py": ["noise_coaster.3mf", "noise_coaster.png"],
            "massing_study.py": ["massing_study.3mf", "massing_study.png"],
            "house_section.py": ["house_section.3mf", "house_section.png"],
            "pebble_stamp.py": ["pebble_stamp.3mf", "pebble_stamp.png"],
            "moon_lithophane.py": ["moon_lithophane.3mf", "moon_lithophane.png"],
            "bag_hook.py": ["bag_hook.3mf", "bag_hook.png"],
            "square_to_round_planter.py": ["square_to_round_planter.3mf", "square_to_round_planter.png"],
            "cloud_tag.py": ["cloud_tag.3mf", "cloud_tag.png"],      # shape to print (FS-S-022): test_solid_shape_to_print.py
            "leaf_set.py": ["leaf_set.3mf", "leaf_set.png"],
            "phone_stand.py": ["phone_stand.3mf", "phone_stand.png"],
            "fit_test.py": ["fit_test.3mf", "fit_test.png"],
            "board_tray.py": ["board_tray.3mf", "board_tray.png"],     # example helpers (FS-S-025)
            "sketch_to_solid.py": ["flower_button.3mf", "spinning_top.3mf", "sketch_to_solid.png"],  # FS-S-028
            "repeat_and_mirror.py": ["gear_blank.3mf", "peg_plate.3mf", "bracket.3mf", "repeat_and_mirror.png"],  # SOL-5
            "servo_stand_in.py": ["servo_pockets.3mf", "servo_stand_in.3mf", "rocker_foot.3mf",
                                  "sg90_stand_in.3mf", "imu_mount.3mf", "servo_stand_in.png"],   # SOL-30
            "tea_set.py": ["tea_set.glb", "tea_set.3mf", "tea_set.png"],     # parts to and from Blender
            "cup_spark.py": ["cup_spark.3mf"],             # the learner ladder (FS-S-007 to 009): tests/test_solid_ladder.py
            "cup_predict.py": [],
            "cup_profile.py": []}


def test_every_sketch_in_the_folder_is_checked():
    assert sorted(p.name for p in FOLDER.glob("*.py")) == sorted(SKETCHES)


@pytest.mark.parametrize("name", sorted(SKETCHES))
def test_sketches_run_and_save_their_files(name, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")
    monkeypatch.chdir(tmp_path)
    sketch = tmp_path / name
    sketch.write_text((FOLDER / name).read_text(encoding="utf-8"), encoding="utf-8")
    for drawing in FOLDER.glob("*.svg"):         # a drawing a sketch reads, such as leaf.svg, sits beside it
        (tmp_path / drawing.name).write_bytes(drawing.read_bytes())
    run_sketch(sketch, frames=2)
    for saved in SKETCHES[name]:
        assert (tmp_path / saved).stat().st_size > 0, saved
    assert "printable: False" not in capsys.readouterr().out


@pytest.mark.parametrize("name", sorted(n for n, files in SKETCHES.items() if any(f.endswith(".3mf") for f in files)))
def test_each_saved_object_has_walls_a_typical_printer_can_print(name, tmp_path, monkeypatch):
    """The thin-wall check (FS-S-012) on what each example saves. It found the twisted vase's wall 0.45 mm thin on
    one side of each bump, where the example promised 2 mm; the example now keeps its wall."""
    from funground import solid
    from funground_solid import _files
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")
    monkeypatch.chdir(tmp_path)
    made = []
    # part.save() and solid.save([...]) both end here: one entry per solid saved
    monkeypatch.setattr(_files, "save_parts", lambda parts, path: made.extend(one for one, _n, _c in parts))
    run_sketch(FOLDER / name, frames=1)
    assert made, name
    for part in made:
        (walls,) = [line for line in solid.check(part) if line.subject == "thin walls"]
        assert walls.kind == "result", (name, walls.text)


def test_the_bag_hook_lies_flat_and_is_as_thick_as_its_bar(tmp_path, monkeypatch, capsys):
    """sweep() (FS-S-035): a path drawn on the bed keeps the bar's up as up, so the hook prints lying down,
    THICK mm tall."""
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")
    monkeypatch.chdir(tmp_path)
    run_sketch(FOLDER / "bag_hook.py", frames=1)
    out = capsys.readouterr().out
    assert "printable: True" in out
    assert ", 5.0] mm" in out


def test_what_the_pages_say_about_letter_heights_is_true():
    """FS-S-030: name_tag.py and the learner page said f.text_size(12) made letters 12 mm tall; capitals are 8.75.
    They now say about 8.7 mm, and point to solid.text_shape(), whose capitals are the height asked for."""
    import funground as f
    from funground import solid
    f.size(200, 200)
    f.text_size(12)
    assert f.text_path("H", 0, 0).bounds()[3] == pytest.approx(8.7, abs=0.1)
    assert "capitals about 8.7 mm tall" in (FOLDER / "name_tag.py").read_text(encoding="utf-8")
    learners = (ROOT / "docs" / "solid" / "learners.md").read_text(encoding="utf-8")
    assert "letters 12 mm tall" not in learners and 'solid.text_shape("Asha", 12' in learners
    assert solid.text_shape("HI", 12, style="bold").bounds()[1] == pytest.approx(-12, abs=0.01)   # capitals: 12 mm
    assert solid.text_shape("Asha", 12).bounds()[1] < -12      # an h reaches above a capital


def test_repeat_and_mirror_makes_each_part_in_under_ten_lines():
    """SOL-5's criterion: a gear blank and a grid of holes in under ten lines each (the bracket too)."""
    text = (FOLDER / "repeat_and_mirror.py").read_text(encoding="utf-8")
    sections = text.split("# -- ")[1:]
    assert len(sections) == 3
    for section in sections:
        code = [line for line in section.split("\n")[1:] if line.strip() and not line.strip().startswith("#")]
        code = [line for line in code if not line.startswith(("print(", "      f\"", "f.")) and ".save(" not in line]
        assert len(code) < 10, (section.split("\n")[0], code)


def test_the_planter_blends_from_its_square_foot_to_its_round_rim(tmp_path, monkeypatch, capsys):
    """blend() (FS-S-036): the foot is the square's 70 mm, the top is the rim's 88 mm across, 90 mm up."""
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")
    monkeypatch.chdir(tmp_path)
    run_sketch(FOLDER / "square_to_round_planter.py", frames=1)
    out = capsys.readouterr().out
    assert "[88.0, 88.0, 90.0] mm" in out and "printable: True" in out
