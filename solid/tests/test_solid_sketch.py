"""What a sketch has drawn becomes a shape at true millimetres (FS-S-028, card SOL-25 split 2)."""
from __future__ import annotations

import math

import pytest

import funground as f
import funground_solid as solid
from funground import api
from funground.sketch import Sketch


@pytest.fixture(autouse=True)
def fresh_canvas():
    api.use_sketch(Sketch())
    yield
    api.use_sketch(Sketch())


def _ring():
    """A 50 mm disc with a 10 mm hole, centred at (30, 30) mm, on a coloured background: a number is a mm."""
    f.size(400, 300)
    f.background("navy")
    f.fill("black")
    f.circle(30, 30, 50)
    f.fill("white")
    f.circle(30, 30, 10)


def test_a_drawing_in_mm_comes_out_at_its_true_size_with_its_hole():
    _ring()
    shape = solid.sketch_shape()
    assert shape.bounds() == pytest.approx((5, 5, 50, 50), abs=0.01)
    ring = solid.extrude(shape, 4)
    assert ring.volume == pytest.approx(4 * math.pi * (25 ** 2 - 5 ** 2), rel=0.002)


def test_the_background_is_paper_whatever_its_colour():
    f.size(400, 300)
    f.background("tomato")
    f.fill("black")
    f.rect(10, 10, 20, 5)
    assert solid.sketch_shape().bounds() == pytest.approx((10, 10, 20, 5), abs=0.01)


def test_a_number_is_a_millimetre_and_width_sets_the_size():
    """Q-S1's default: as in every solid, a number is a millimetre."""
    f.size(400, 300)
    f.fill("black")
    f.rect(0, 0, 72, 36)
    assert solid.sketch_shape().bounds() == pytest.approx((0, 0, 72, 36), abs=0.01)
    assert solid.sketch_shape(width=60).bounds() == pytest.approx((0, 0, 60, 30), abs=0.01)
    with pytest.raises(ValueError, match="a number above 0"):
        solid.sketch_shape(width=0)


def test_unit_pt_reads_a_drawing_sized_with_f_mm_at_its_true_size():
    f.size(400, 300)
    f.fill("black")
    f.rect(0, 0, 72, 36)                                     # 72 points is an inch
    assert solid.sketch_shape(unit="pt").bounds() == pytest.approx((0, 0, 25.4, 12.7), abs=0.01)
    f.rect(f.mm(40), 0, f.mm(10), f.mm(10))
    assert solid.sketch_shape(unit="pt").bounds()[2] == pytest.approx(50, abs=0.01)
    with pytest.raises(ValueError, match='unit is "mm"'):
        solid.sketch_shape(unit="px")


def test_a_picture_gives_only_its_own_drawing():
    f.size(400, 300)
    f.fill("black")
    f.circle(200, 150, 100)                                  # on the canvas, not in the picture
    picture = f.create_graphics(200, 200)
    picture.background("white")
    picture.fill("red")
    picture.rect(5, 0, 20, 10)
    assert solid.sketch_shape(picture).bounds() == pytest.approx((5, 0, 20, 10), abs=0.01)


def test_a_layer_counts_on_the_canvas_unless_it_is_hidden():
    f.size(400, 300)
    f.fill("black")
    f.rect(0, 0, 10, 10)
    with f.layer("tab") as tab:
        f.fill("green")
        f.rect(30, 0, 10, 10)
    assert solid.sketch_shape().bounds() == pytest.approx((0, 0, 40, 10), abs=0.01)
    assert solid.sketch_shape(tab).bounds() == pytest.approx((30, 0, 10, 10), abs=0.01)
    f.hide_layer("tab")
    assert solid.sketch_shape().bounds() == pytest.approx((0, 0, 10, 10), abs=0.01)


def test_letters_count_by_their_shapes():
    f.size(400, 300)
    f.fill("black")
    f.text_size(20)
    f.text("Hi", 10, 30)
    x, y, w, h = solid.sketch_shape().bounds()
    assert 10 <= x < 13 and 5 < h < 20 and w > 5


def test_inside_draw_it_takes_what_this_frame_has_drawn():
    got = []

    def setup():
        f.size(300, 200)

    def draw():
        f.background("white")
        f.fill("black")
        f.rect(5, 5, 10 + f.frame_count, 10)
        got.append(solid.sketch_shape().bounds()[2])

    api.active_sketch().run_namespace({"setup": setup, "draw": draw}, max_frames=3)
    assert got == pytest.approx([10, 11, 12], abs=0.01)     # frame_count counts from 0


def test_nothing_to_print_says_so():
    f.size(400, 300)
    f.background("black")                                    # only paper
    f.fill("white")
    f.circle(100, 100, 50)                                   # white cuts: nothing is left
    with pytest.raises(ValueError, match="has drawn no filled shape"):
        solid.sketch_shape()


def test_a_picture_must_be_a_picture():
    with pytest.raises(TypeError, match="f.create_graphics"):
        solid.sketch_shape("logo.svg")


def test_svg_shape_reads_funground_s_own_open_circles_as_filled(tmp_path):
    """cairo writes a circle with no close; a fill closes it, so the disc and its hole both count (found here)."""
    f.size(400, 300)
    f.background("white")                                    # in a file, a white background is paper
    f.fill("black")
    f.circle(30, 30, 50)
    f.fill("white")
    f.circle(30, 30, 10)
    file = tmp_path / "ring.svg"
    f.save(str(file))
    shape = solid.svg_shape(str(file), width=50)
    ring = solid.extrude(shape, 4)
    assert ring.volume == pytest.approx(4 * math.pi * (25 ** 2 - 5 ** 2), rel=0.002)
