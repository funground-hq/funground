"""solid.render(): the depth-buffered picture renderer (S-455 spike, ADR-009)."""
from __future__ import annotations

import numpy as np
import pytest

pytest.importorskip("manifold3d")

import funground as f
from funground import solid
from funground.picture import Picture
from funground_solid import _raster


@pytest.fixture(autouse=True)
def _canvas(monkeypatch):
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")
    f.size(50, 50)


def _rgba(picture):
    picture.load_pixels()
    return np.frombuffer(bytes(picture.pixels), np.uint8).reshape(picture.height, picture.width, 4)


def test_rasterise_fills_a_square_once_and_keeps_the_nearer_triangle():
    # two triangles make a 4 x 4 square at depth 1; a third, nearer, covers its top-left half
    X = np.array([0, 4, 4, 0, 0, 4, 0], float)
    Y = np.array([0, 0, 4, 4, 0, 0, 4], float)
    Z = np.array([1, 1, 1, 1, 0.5, 0.5, 0.5])
    F = np.array([[0, 3, 2], [0, 2, 1], [4, 6, 5]])
    face, depth, _b, _c = _raster.rasterise(X, Y, Z, np.ones(7), F, 4, 4)
    assert (face >= 0).all()                                   # no gaps along the shared diagonal
    assert face[0, 0] == 2 and depth[0, 0] == 0.5              # top left: the near triangle
    assert face[3, 3] in (0, 1) and depth[3, 3] == 1.0         # bottom right: the square


def test_rasterise_skips_triangles_seen_from_behind():
    X, Y, Z = np.array([0, 4, 0], float), np.array([0, 0, 4], float), np.zeros(3)
    front, *_ = _raster.rasterise(X, Y, Z, np.ones(3), np.array([[0, 2, 1]]), 4, 4)
    back, *_ = _raster.rasterise(X, Y, Z, np.ones(3), np.array([[0, 1, 2]]), 4, 4)
    assert (front >= 0).any() and (back < 0).all()


def test_render_gives_a_picture_of_the_size_asked():
    picture = solid.render(solid.box(10, 10, 10), 60, 40)
    assert isinstance(picture, Picture) and (picture.width, picture.height) == (60, 40)
    assert solid.render(solid.sphere(10), 30).height == 30


def test_the_solid_is_opaque_in_its_colour_and_the_corners_see_through():
    rgba = _rgba(solid.render(solid.sphere(20), 80, 80, color="red", shadow=False))
    assert rgba[0, 0, 3] == 0
    r, g, b, a = rgba[40, 40]
    assert a == 255 and r > 3 * g and r > 3 * b


def test_a_background_fills_every_pixel():
    rgba = _rgba(solid.render(solid.box(10, 10, 10), 40, 40, background="white"))
    assert (rgba[..., 3] == 255).all() and tuple(rgba[0, 0, :3]) == (255, 255, 255)


def test_the_nearer_solid_hides_the_farther():
    near = solid.box(10, 4, 10, center=True).translate(0, -20, 0)          # toward the camera, which looks along +y
    far = solid.box(30, 4, 30, center=True).translate(0, 20, 0)
    rgba = _rgba(solid.render([near, far], 80, 80, turn=0, tilt=0, color=["red", "blue"], shadow=False))
    r, g, b, _a = rgba[40, 40].astype(int)
    assert r > b                                               # the middle shows the red box, in front
    r, g, b, _a = rgba[40, 12].astype(int)
    assert b > r                                               # to the side, only the blue one


def test_the_shadow_falls_on_the_floor_and_can_be_turned_off():
    post = solid.box(6, 6, 40)
    with_shadow = _rgba(solid.render(post, 80, 80, sun=(270, 30)))
    without = _rgba(solid.render(post, 80, 80, sun=(270, 30), shadow=False))
    added = with_shadow[..., 3].astype(int) - without[..., 3].astype(int)
    assert (added >= 0).all() and added.sum() > 60 * 255      # the shadow adds see-through grey, worth 60 pixels and more
    assert (with_shadow[..., :3][added > 0].max(1) < 8).mean() > 0.9   # and it is grey: black, partly see-through


def test_lines_are_black_on_white():
    rgba = _rgba(solid.render(solid.box(20, 20, 20), 80, 80, style="lines", background="white"))
    colours = rgba[..., :3].reshape(-1, 3).astype(int)
    grey = colours.max(1) - colours.min(1)
    assert grey.max() < 12                                     # no colour, only white, black and the grey between
    assert colours.min() < 80                                  # and there are dark outlines


def test_render_is_the_same_every_time():
    shape = solid.cylinder(20, 16) - solid.box(4, 30, 30, center=True)
    one = bytes(_rgba(solid.render(shape, 64, 48, perspective=40)))
    two = bytes(_rgba(solid.render(shape, 64, 48, perspective=40)))
    assert one == two


@pytest.mark.parametrize("call, error", [
    (lambda: solid.render("box"), TypeError),
    (lambda: solid.render([]), ValueError),
    (lambda: solid.render(solid.box(1, 1, 1), style="paint"), ValueError),
    (lambda: solid.render([solid.box(1, 1, 1)] * 2, color=["red"]), ValueError),
    (lambda: solid.render(solid.box(1, 1, 1), width=0), ValueError),
    (lambda: solid.render(solid.box(1, 1, 1) - solid.box(2, 2, 2).translate(-0.5, -0.5, -0.5)), ValueError),
])
def test_render_says_what_is_wrong(call, error):
    with pytest.raises(error):
        call()
