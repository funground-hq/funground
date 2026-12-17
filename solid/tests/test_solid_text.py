"""A word becomes a shape whose capitals are a true height in mm (FS-S-030, card SOL-25 split 3)."""
from __future__ import annotations

import pytest

import funground as f
import funground_solid as solid
from funground import api
from funground.paths import PathBuilder
from funground.sketch import Sketch


@pytest.fixture(autouse=True)
def fresh_canvas():
    api.use_sketch(Sketch())
    f.size(200, 200)
    yield
    api.use_sketch(Sketch())


def test_a_capital_is_the_height_asked_for_in_every_style():
    for style in ("normal", "bold", "italic", "bold_italic"):
        _x, y, _w, h = solid.text_shape("H", 10, style=style).bounds()
        assert (y, h) == pytest.approx((-10, 10), abs=0.01), style


def test_text_size_alone_gives_smaller_capitals_which_is_why_this_exists():
    f.text_size(12)
    assert f.text_path("H", 0, 0).bounds()[3] == pytest.approx(8.75, abs=0.05)
    assert solid.text_shape("H", 12).bounds()[3] == pytest.approx(12, abs=0.01)


def test_it_sits_on_its_baseline_from_x_0_and_tails_go_below():
    x, y, w, h = solid.text_shape("Hg", 10).bounds()
    assert 0 <= x < 2 and y == pytest.approx(-10, abs=0.01)
    assert y + h > 2                                         # the g's tail, below the baseline


def test_the_canvas_text_settings_are_left_as_they_were():
    f.text_size(30)
    f.text_align("center", "center")
    f.text_style("italic")
    before = f.text_path("Hi", 50, 50).bounds()
    solid.text_shape("Hello", 5, style="bold")
    assert f.text_path("Hi", 50, 50).bounds() == pytest.approx(before)


def test_the_same_word_is_the_same_shape_whatever_the_sketch_set():
    first = solid.text_shape("Asha", 8).bounds()
    f.text_size(70)
    f.text_align("right", "top")
    assert solid.text_shape("Asha", 8).bounds() == pytest.approx(first)


def test_a_second_line_goes_below_and_spacing_spreads_them():
    one = solid.text_shape("A", 10).bounds()
    two = solid.text_shape("A\nB", 10).bounds()
    wide = solid.text_shape("A\nB", 10, spacing=2).bounds()
    assert two[1] == pytest.approx(one[1]) and two[3] > 20 and wide[3] > two[3] + 10


def test_holes_in_letters_stay_holes_when_lifted():
    o = solid.text_shape("O", 10)
    lifted = solid.extrude(o, 2)
    x, y, w, h = o.bounds()
    assert lifted.volume < 0.6 * w * h * 2                   # a ring, not a filled oval


def test_the_three_sources_give_the_same_path_object(tmp_path):
    """The card's criterion: an SVG file, a sketch's drawing and a word all give a PathBuilder, in mm."""
    word = solid.text_shape("Hi", 10)
    f.fill("black")
    f.rect(0, 0, 20, 10)                                     # a number is a mm (Q-S1 default)
    drawn = solid.sketch_shape()
    page = tmp_path / "plate.svg"
    page.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="40mm" height="20mm" viewBox="0 0 40 20">'
                    '<rect x="5" y="5" width="20" height="10"/></svg>')
    filed = solid.svg_shape(str(page))
    assert all(type(shape) is PathBuilder for shape in (word, drawn, filed))
    assert drawn.bounds()[2:] == pytest.approx((20, 10), abs=0.01)
    assert filed.bounds()[2:] == pytest.approx((20, 10), abs=0.01)
    for shape in (word, drawn, filed):
        assert solid.extrude(shape, 1).is_printable()


@pytest.mark.parametrize("height", [0, -3, "10", True])
def test_height_must_be_a_number_above_0(height):
    with pytest.raises(ValueError, match="capital letters' height in mm"):
        solid.text_shape("Hi", height)


def test_empty_text_says_so():
    with pytest.raises(ValueError, match="no text"):
        solid.text_shape("  ", 10)


def test_it_needs_no_window_and_draws_nothing():
    """A script that only makes solids never calls f.size(); text_shape() must still work there."""
    api.use_sketch(Sketch())
    assert solid.text_shape("Hi", 10).bounds()[3] > 9
    assert len(api.canvas_sketch().frame.ops) == 0
