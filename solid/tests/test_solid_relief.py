"""A picture becomes a relief or a lithophane (FS-S-017, card SOL-27): lighter is higher, or lighter is thinner."""
from __future__ import annotations

import pytest

import funground as f
from funground import solid
from funground_solid import _engine, _relief

from test_solid_checks import traceable


def _picture(width, height, paint):
    f.size(100, 100)
    g = f.create_graphics(width, height)
    g.no_stroke()
    paint(g)
    return g


def _plain(colour, width=40, height=20):
    return _picture(width, height, lambda g: g.background(colour))


def _halves(width=40, height=20):
    """White on the left half, black on the right."""
    def paint(g):
        g.background("black")
        g.fill("white")
        g.rect(0, 0, width // 2, height)
    return _picture(width, height, paint)


def _height_at(part, x, y):
    """How tall the part stands at (x, y): the top of a thin column cut out of it there."""
    return _engine.bounds(part & solid.box(0.2, 0.2, 50).translate(x - 0.1, y - 0.1, -1))[5]


def test_lightness_runs_from_black_to_white_as_the_eye_sees_it():
    assert _relief.lightness(0, 0, 0) == 0
    assert _relief.lightness(255, 255, 255) == pytest.approx(1)
    assert _relief.lightness(128, 128, 128) == pytest.approx(0.536, abs=0.002)        # CIE L* 53.6
    assert _relief.lightness(0, 255, 0) > _relief.lightness(255, 0, 0) > _relief.lightness(0, 0, 255)
    assert _relief.lightness(0, 0, 0, 0) == pytest.approx(1)                           # see-through: white paper


@pytest.mark.parametrize("colour, thick", [("white", 3), ("black", 1)])
def test_a_relief_of_one_colour_is_a_plate_of_base_plus_depth_times_lightness(colour, thick):
    plate = solid.relief(_plain(colour), 40, depth=2, base=1)
    w, d, h = plate.size
    assert w == pytest.approx(40) and h == pytest.approx(thick)
    assert plate.volume == pytest.approx(w * d * thick, rel=1e-6)
    assert plate.is_printable()


def test_lighter_is_higher_and_the_picture_reads_from_above():
    plate = solid.relief(_halves(), 40, depth=2, base=1)
    assert _height_at(plate, 5, 5) == pytest.approx(3, abs=1e-6)          # the white left half
    assert _height_at(plate, 35, 5) == pytest.approx(1, abs=1e-6)         # the black right half
    top = _picture(20, 40, lambda g: (g.background("black"), g.fill("white"), g.rect(0, 0, 20, 10)))
    tall = solid.relief(top, 20, depth=2, base=1)
    # (40 pixels become 39 rows of points here, so the shrinking greys the edges a little)
    assert _height_at(tall, 10, 38) == pytest.approx(3, abs=0.05)         # the picture's top is at the back
    assert _height_at(tall, 10, 2) == pytest.approx(1, abs=0.05)


def test_a_lithophane_is_thinner_where_the_picture_is_lighter():
    window = solid.lithophane(_halves(), 40)
    assert _height_at(window, 5, 5) == pytest.approx(0.8, abs=1e-6)
    assert _height_at(window, 35, 5) == pytest.approx(3.0, abs=1e-6)
    custom = solid.lithophane(_halves(), 40, thinnest=0.6, thickest=2.4)
    assert (_height_at(custom, 5, 5), _height_at(custom, 35, 5)) == pytest.approx((0.6, 2.4), abs=1e-6)


def test_size_follows_the_width_and_the_pictures_proportions():
    plate = solid.relief(_plain("white", 300, 100), 90)
    values, cell = _relief.grid(_plain("white", 300, 100), 90)
    assert plate.size[0] == pytest.approx(90)
    assert plate.size[1] == pytest.approx(30, abs=cell / 2)


def test_the_grid_is_no_finer_than_the_pixels_nor_than_a_fifth_of_a_millimetre():
    values, cell = _relief.grid(_plain("grey", 10, 5), 50)                 # a small picture, made big
    assert (len(values[0]), len(values)) == (10, 5)
    values, cell = _relief.grid(_plain("grey", 400, 200), 20)              # a big picture, made small
    assert len(values[0]) == 101 and cell == pytest.approx(0.2)


def test_an_image_file_can_be_given_by_name(tmp_path):
    _halves().save(str(tmp_path / "halves.png"))
    plate = solid.relief(str(tmp_path / "halves.png"), 40)
    assert _height_at(plate, 5, 5) > _height_at(plate, 35, 5)


def test_its_lines_say_what_it_assumes_and_every_number_is_in_their_values():
    relief_lines = solid.mesh_resource(solid.relief(_halves(), 40)).approximations
    litho_lines = solid.mesh_resource(solid.lithophane(_halves(), 40)).approximations
    for line in relief_lines + litho_lines:
        assert traceable(line) == [], line.text
    assert any("lighter is higher" in line.text for line in relief_lines)
    light = [line for line in litho_lines if "lighter is thinner" in line.text]
    assert light and light[0].label == "simplified"                        # the light model
    (printed,) = [line for line in litho_lines if line.about == "print"]
    assert printed.label == "typical" and "not checked by a print" in printed.text
    assert not any(line.about == "print" for line in relief_lines)


def test_it_joins_and_passes_the_print_checks_like_any_solid():
    window = solid.lithophane(_halves(), 40)
    framed = window + (solid.box(44, 24, 4).translate(-2, -2, 0) - solid.box(40, 20, 6).translate(0, 0, -1))
    assert framed.is_printable()
    assert solid.check(window).problems == ()


@pytest.mark.parametrize("call, error", [
    (lambda g: solid.relief(g, 0), ValueError),
    (lambda g: solid.relief(g, 40, depth=-1), ValueError),
    (lambda g: solid.lithophane(g, 40, thinnest=2, thickest=1), ValueError),
    (lambda g: solid.relief(42, 40), TypeError),
])
def test_a_mistake_is_said_plainly(call, error):
    with pytest.raises(error):
        call(_halves())
