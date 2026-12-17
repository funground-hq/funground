"""A solid says where it is, not only how big (FS-S-031, card SOL-29)."""
from __future__ import annotations

import pytest

import funground as f
import funground_solid as solid


def test_bounds_gives_the_lowest_corner_and_the_size_as_a_paths_bounds_does():
    part = solid.box(60, 40, 5).translate(10, -20, 3)
    assert part.bounds() == pytest.approx((10, -20, 3, 60, 40, 5))
    assert part.bounds()[3:] == pytest.approx(part.size)
    x, y, w, h = f.path().rect(10, -20, 60, 40).bounds()                    # the 2D one: (x, y, w, h)
    assert part.bounds()[:2] + part.bounds()[3:5] == pytest.approx((x, y, w, h))


def test_center_is_the_middle_of_the_box():
    cup = solid.cylinder(40, 30).translate(10, 20, 0)
    assert cup.center == pytest.approx((10, 20, 20), abs=1e-6)
    assert solid.sphere(10).translate(5, 5, 5).center == pytest.approx((5, 5, 5), abs=1e-6)


def test_center_is_the_boxs_middle_not_where_it_balances():
    ell = solid.box(40, 10, 10) + solid.box(10, 10, 40)                      # an L: most of it is low and left
    assert ell.center == pytest.approx((20, 5, 20))
    assert (ell & solid.box(2, 2, 2).translate(19, 4, 19)).volume == 0       # its center is outside it


def test_it_places_one_part_against_another():
    base = solid.box(60, 40, 5).translate(7, 3, 0)
    x, y, z, width, depth, height = base.bounds()
    post = solid.cylinder(20, 8).translate(x + width - 6, y + depth / 2, z + height)
    assert post.bounds()[2] == pytest.approx(z + height)                       # standing on the base's top
    assert (base & post).volume == pytest.approx(0, abs=1e-6)
    assert (base + post).is_printable()


def test_it_follows_translate_rotate_and_on_bed():
    part = solid.box(10, 20, 30).rotate(z=90).translate(0, 0, -15)
    x, y, z, width, depth, height = part.bounds()
    assert (width, depth, height) == pytest.approx((20, 10, 30))
    assert part.on_bed().bounds()[2] == pytest.approx(0)
    assert part.centered().center[:2] == pytest.approx((0, 0), abs=1e-9)


def test_an_empty_solid_is_nowhere():
    empty = solid.box(10, 10, 10) - solid.box(20, 20, 20).translate(-5, -5, -5)
    assert empty.bounds() is None and empty.center is None
