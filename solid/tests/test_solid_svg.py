"""A drawing from another program becomes a shape at true millimetres (FS-S-014, card SOL-25 split 1).

The files in svg/ are described in svg/README.md. funground.svg was made by funground itself:

    PX = 96 / 25.4
    f.size(378, 189); f.background("white"); f.fill("black"); f.no_stroke()
    plate = f.path(); plate.rect(10 * PX, 10 * PX, 80 * PX, 30 * PX)
    hole = f.path(); hole.circle(30 * PX, 25 * PX, 10 * PX)
    f.draw_path(plate - hole); f.save("funground.svg")
"""
from __future__ import annotations

import math
import warnings
from pathlib import Path

import pytest

from funground import solid
from funground.capabilities import FungroundWarning
from funground.paths import PathBuilder

FILES = Path(__file__).parent / "svg"
PLATE = (10.0, 10.0, 80.0, 30.0)                         # x, y, width, height in mm
VOLUME = 80 * 30 - math.pi * 5 ** 2                      # a 1 mm plate with its 10 mm hole, mm³
IN_PIXELS = {"funground.svg", "figma.svg", "sketch.svg", "illustrator_points.svg", "illustrator_px_knockout.svg"}
ALL = sorted(p.name for p in FILES.glob("*.svg"))


def _read(name, **kwargs):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        shape = solid.svg_shape(str(FILES / name), **kwargs)
    return shape, [w for w in caught if issubclass(w.category, FungroundWarning)]


def test_the_set_has_ten_files_from_drawing_programs_and_each_is_described():
    readme = (FILES / "README.md").read_text(encoding="utf-8")
    assert len(ALL) >= 10
    assert all(f"`{name}`" in readme for name in ALL)


@pytest.mark.parametrize("name", ALL)
def test_each_file_comes_in_at_its_true_size_in_millimetres(name):
    shape, _ = _read(name)
    assert isinstance(shape, PathBuilder)                # the same kind of object as f.path() and f.text_path()
    assert shape.bounds() == pytest.approx(PLATE, abs=0.01)


@pytest.mark.parametrize("name", ALL)
def test_each_file_keeps_its_hole(name):
    shape, _ = _read(name)
    assert solid.extrude(shape, 1).volume == pytest.approx(VOLUME, rel=0.001)


@pytest.mark.parametrize("name", ALL)
def test_a_file_in_pixels_warns_with_the_size_it_read_and_one_in_real_units_does_not(name):
    _, warned = _read(name)
    if name in IN_PIXELS:
        (w,) = warned
        assert "gives its size in pixels" in str(w.message) and "80 x 30 mm" in str(w.message)
    else:
        assert warned == []


def test_illustrator_pixels_are_points_and_everyone_elses_are_css_pixels():
    _, (illustrator,) = _read("illustrator_points.svg")
    _, (figma,) = _read("figma.svg")
    assert "72 pixels to the inch, as Adobe Illustrator writes them" in str(illustrator.message)
    assert "96 pixels to the inch, as CSS and most programs count them" in str(figma.message)


def test_width_sets_the_size_keeps_the_proportions_and_silences_the_warning():
    shape, warned = _read("figma.svg", width=40)
    assert warned == []
    x, y, w, h = shape.bounds()
    assert (w, h) == pytest.approx((40, 15), abs=0.01) and (x, y) == pytest.approx((5, 5), abs=0.01)
    with pytest.raises(ValueError, match="a number above 0"):
        solid.svg_shape(str(FILES / "figma.svg"), width=0)


def test_it_reads_the_same_way_up_from_above_as_on_the_page():
    """A drawn path's y is flipped (D-222 Q8), so the plate reads from above as it did on the page."""
    from funground_solid import _engine
    shape, _ = _read("inkscape_1x_mm.svg")
    x0, y0, _, x1, y1, _ = (round(v, 2) for v in _engine.bounds(solid.extrude(shape, 1)))
    assert (x0, x1, y0, y1) == (10, 90, -40, -10)


def test_a_white_background_is_paper_not_plastic(tmp_path):
    page = tmp_path / "page.svg"
    page.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="100mm" height="50mm" viewBox="0 0 100 50">'
                    '<rect width="100" height="50" fill="white"/><rect x="10" y="10" width="20" height="20"/></svg>')
    shape = solid.svg_shape(str(page))
    assert shape.bounds() == pytest.approx((10, 10, 20, 20), abs=0.01)


def test_a_drawing_with_nothing_to_print_says_so(tmp_path):
    blank = tmp_path / "blank.svg"
    blank.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="10mm" height="10mm" viewBox="0 0 10 10">'
                     '<rect width="10" height="10" fill="#ffffff"/><line x1="0" y1="0" x2="10" y2="10" stroke="black"/></svg>')
    with pytest.raises(ValueError, match="no filled shape and no closed outline"):
        solid.svg_shape(str(blank))


def test_a_missing_file_is_named():
    with pytest.raises(FileNotFoundError):
        solid.svg_shape("no_such_drawing.svg")


def test_a_file_beside_the_sketch_is_found_from_any_folder(tmp_path, monkeypatch):
    """A relative name is looked for next to the sketch first (contract T11/P4). The lookup used to stop inside the
    solid library's own folder, so a sketch run from another folder did not find a drawing kept beside it; nor did
    relief() and lithophane() find a picture."""
    import runpy
    sketch_folder, elsewhere = tmp_path / "sketch", tmp_path / "elsewhere"
    sketch_folder.mkdir()
    elsewhere.mkdir()
    (sketch_folder / "square.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="10mm" height="10mm" '
                                              'viewBox="0 0 10 10"><rect width="10" height="10"/></svg>')
    import funground as f
    f.size(100, 100)
    picture = f.create_graphics(4, 4)
    picture.background("white")
    picture.save(str(sketch_folder / "light.png"))
    (sketch_folder / "beside.py").write_text("from funground import solid\n"
                                             "shape = solid.svg_shape('square.svg')\n"
                                             "window = solid.lithophane('light.png', 4)\n")
    monkeypatch.chdir(elsewhere)
    found = runpy.run_path(str(sketch_folder / "beside.py"))
    assert found["shape"].bounds()[2:] == pytest.approx((10, 10))
    assert found["window"].size[0] == pytest.approx(4)
