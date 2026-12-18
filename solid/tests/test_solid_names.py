"""The solid library's names, as the maintainer decided them (D-222, confirmed 17 Dec 2026).

Q1 round solids take a diameter; Q2 cylinder(height, diameter); Q3 translate and rotate (scale stays); Q4 the
operators and join, cut, common; Q5 centered() and on_bed(); and is_printable() raises when the engine fails.
"""
from __future__ import annotations

import pytest

from funground import solid
from funground.capabilities import FungroundError


def test_a_cylinder_is_height_then_diameter():
    rod = solid.cylinder(30, 10, sides=256)
    assert rod.size == pytest.approx((10, 10, 30), abs=0.01)


def test_a_cone_takes_a_top_diameter():
    cone = solid.cylinder(30, 20, top_diameter=0, sides=256)
    assert cone.size == pytest.approx((20, 20, 30), abs=0.01)
    assert cone.volume == pytest.approx(3.14159 * 10 ** 2 * 30 / 3, rel=0.01)
    with pytest.raises(TypeError):
        solid.cylinder(30, 20, top_radius=0)            # the old keyword is gone


def test_a_sphere_takes_a_diameter():
    assert solid.sphere(20, sides=256).size == pytest.approx((20, 20, 20), abs=0.01)


def test_a_diameter_must_be_more_than_zero():
    with pytest.raises(ValueError, match="diameter"):
        solid.cylinder(10, 0)
    with pytest.raises(ValueError, match="top_diameter"):
        solid.cylinder(10, 5, top_diameter=-1)


def test_translate_and_rotate_replace_move_and_turn():
    block = solid.box(10, 20, 30)
    moved = block.translate(5, 0, 0).rotate(z=90)
    assert moved.size == pytest.approx((20, 10, 30))
    for old in ("move", "turn"):
        assert not hasattr(block, old), old
    assert block.scale(2).size == pytest.approx((20, 40, 60))      # scale stays


def test_join_cut_and_common_mean_the_operators():
    a, b = solid.box(10, 10, 10), solid.box(10, 10, 10).translate(5, 0, 0)
    assert a.join(b).volume == pytest.approx((a + b).volume) == pytest.approx(1500)
    assert a.cut(b).volume == pytest.approx((a - b).volume) == pytest.approx(500)
    assert a.common(b).volume == pytest.approx((a & b).volume) == pytest.approx(500)
    with pytest.raises(TypeError, match="join"):
        a.join(3)


def test_centered_puts_the_box_middle_at_zero_and_keeps_the_bottom():
    part = solid.box(10, 20, 5).translate(7, 9, 3).centered()
    lowest = solid.mesh_resource(part).vertices.min(axis=0) * 1000
    highest = solid.mesh_resource(part).vertices.max(axis=0) * 1000
    assert (lowest + highest)[:2] / 2 == pytest.approx((0, 0), abs=1e-4)
    assert lowest[2] == pytest.approx(3, abs=1e-4)


def test_on_bed_puts_the_lowest_point_at_zero():
    ball = solid.sphere(20).translate(4, 5, 30).on_bed()
    assert solid.mesh_resource(ball).vertices.min(axis=0)[2] * 1000 == pytest.approx(0, abs=1e-4)
    assert solid.cylinder(10, 6, center=True).on_bed().size == pytest.approx((6, 6, 10), abs=0.01)


def test_is_printable_says_false_for_empty_and_raises_when_the_engine_fails(monkeypatch):
    empty = solid.box(5, 5, 5) - solid.box(5, 5, 5)
    assert empty.is_printable() is False
    from funground_solid import _engine

    class Broken:                                       # what manifold3d gives back when it could not make a solid
        def status(self):
            return _engine._manifold3d().Error.NotManifold

    monkeypatch.setattr(_engine, "_build", lambda node: Broken())
    with pytest.raises(FungroundError, match="NotManifold"):
        solid.box(5, 5, 5).is_printable()
