"""mesh_resource: a solid's mesh in metres for the scene, physics and files (FS-S-001)."""
from __future__ import annotations

import hashlib

import numpy as np
import pytest

from funground import solid
from funground_solid import _engine, _resource


def _cup():
    return solid.cylinder(40, 20) - solid.cylinder(40, 18).move(0, 0, 2)


def test_the_mesh_is_in_metres_as_float32_and_int32():
    r = solid.mesh_resource(solid.box(50, 30, 10))
    assert r.vertices.dtype == np.float32 and r.vertices.shape[1] == 3
    assert r.triangles.dtype == np.int32 and r.triangles.shape[1] == 3
    assert r.units == "m" and r.up == "z"
    assert np.allclose(r.vertices.max(axis=0) - r.vertices.min(axis=0), (0.05, 0.03, 0.01))


def test_the_key_is_physics_key_sha1_of_float32_then_int32():
    r = solid.mesh_resource(_cup())
    # the same sum as funground_physics/three/_mesh.py, which reads vertices as float64 first
    v = np.asarray(r.vertices, dtype=np.float64)
    t = np.asarray(r.triangles, dtype=np.int64)
    expected = hashlib.sha1(v.astype(np.float32).tobytes() + t.astype(np.int32).tobytes()).hexdigest()[:16]
    assert r.key == expected and len(r.key) == 16


def test_equal_solids_have_equal_keys_and_different_ones_do_not():
    assert solid.mesh_resource(_cup()).key == solid.mesh_resource(_cup()).key
    assert solid.mesh_resource(_cup()).key != solid.mesh_resource(_cup().move(1, 0, 0)).key


def test_it_is_made_once_and_kept_on_the_solid():
    cup = _cup()
    assert solid.mesh_resource(cup) is solid.mesh_resource(cup)


def test_it_unpacks_into_the_pair_a_physics_world_takes():
    vertices, triangles = solid.mesh_resource(_cup())
    assert len(vertices) == 256 and len(triangles) == 508


def test_it_is_the_engine_mesh_scaled_with_rounding_no_larger_than_it_says():
    cup = _cup()
    r = solid.mesh_resource(cup)
    points, triangles = _engine.arrays(cup)
    assert np.array_equal(r.triangles, triangles)
    moved = np.abs(r.vertices.astype(np.float64) * 1000 - points).max()
    assert moved <= r.rounding * 1.0001 and r.rounding < 1e-5


def test_a_box_is_exact():
    r = solid.mesh_resource(solid.box(10, 10, 10) - solid.box(5, 5, 20).move(1, 1, -1))
    assert r.exact and r.approximations == ()


def test_round_sides_say_how_far_the_flat_faces_fall_inside():
    r = solid.mesh_resource(solid.cylinder(10, 20))
    assert not r.exact
    (line,) = r.approximations
    assert "64 flat faces" in line and "0.0241 mm" in line          # 20 * (1 - cos(pi / 64))


def test_scale_carries_into_the_size_of_the_gap():
    (line,) = solid.mesh_resource(solid.sphere(10, sides=32).scale(2)).approximations
    assert "radius 20 mm" in line and "0.0963 mm" in line            # 20 * (1 - cos(pi / 32))


def test_a_twist_says_its_steps_and_a_revolve_its_sides():
    square = [(-10, -10), (10, -10), (10, 10), (-10, 10)]
    (twist,) = solid.mesh_resource(solid.extrude(square, 30, twist=90)).approximations
    assert "30 straight steps of 3 degrees" in twist
    (turned,) = solid.mesh_resource(solid.revolve([(5, 0), (15, 0), (15, 20), (5, 20)], sides=24)).approximations
    assert "24 steps" in turned and "radius 15 mm" in turned


def test_the_preview_resource_says_it_was_simplified():
    r = _resource.mesh_resource(_cup(), 0.25, 2.0)
    assert any("simplified for the preview" in line and "0.25 mm" in line for line in r.approximations)
    assert r is not solid.mesh_resource(_cup())


def test_it_needs_a_solid():
    with pytest.raises(TypeError, match="needs a solid"):
        solid.mesh_resource("cup")
