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


# -- the contract: draw() and render() read the same resource a 3D scene gets (FS-S-002) ---------------------------

def _wire_mesh(resource) -> dict:
    """A mesh message as physics' wire format v1 writes it (FP-ADR-0022): base64 little-endian float32 and uint32."""
    import base64
    return {"v": 1, "type": "mesh", "key": resource.key,
            "vertices": base64.b64encode(resource.vertices.astype("<f4").tobytes()).decode("ascii"),
            "triangles": base64.b64encode(resource.triangles.astype("<u4").tobytes()).decode("ascii")}


def test_the_resource_crosses_the_wire_unchanged():
    import base64
    r = solid.mesh_resource(_cup())
    message = _wire_mesh(r)
    v = np.frombuffer(base64.b64decode(message["vertices"]), dtype="<f4").reshape(-1, 3)
    t = np.frombuffer(base64.b64decode(message["triangles"]), dtype="<u4").reshape(-1, 3)
    assert np.array_equal(v, r.vertices) and np.array_equal(t, r.triangles)
    assert _resource.content_key(v, t) == message["key"] == r.key


def _spy(monkeypatch):
    seen = []
    real = _resource.mesh_resource

    def spy(s, tolerance=0.0, refine=0.0):
        out = real(s, tolerance, refine)
        seen.append((tolerance, out))
        return out
    monkeypatch.setattr(_resource, "mesh_resource", spy)
    return seen


def test_render_draws_exactly_the_resource_a_scene_would_get(monkeypatch):
    seen = _spy(monkeypatch)
    cup = _cup()
    solid.render(cup, 64)
    assert [(tol, r.key) for tol, r in seen] == [(0.0, solid.mesh_resource(cup).key)]


def test_draw_draws_a_simplified_resource_of_the_same_solid_and_says_so(monkeypatch):
    seen = _spy(monkeypatch)
    import funground as f
    f.size(200, 200)
    solid.draw(_cup(), 100, 100, 150)
    ((tolerance, r),) = seen
    assert tolerance > 0 and any("simplified for the preview" in line for line in r.approximations)


# -- draw() with several solids ------------------------------------------------------------------------------------

def _fills():
    from funground import api, ir
    return [op for op in api.active_sketch().frame.ops if isinstance(op, ir.FillPath)]


def test_draw_takes_a_list_of_solids_each_in_its_own_colour():
    import funground as f
    f.size(200, 200)
    left, right = solid.box(20, 20, 20).move(-30, 0, 0), solid.sphere(10).move(30, 0, 10)
    solid.draw([left, right], 100, 100, 180, color=["red", "blue"])
    reds = [op for op in _fills() if op.color.red > op.color.blue]
    blues = [op for op in _fills() if op.color.blue > op.color.red]
    assert reds and blues
    assert max(x for op in reds for x in _xs(op)) < 100 < min(x for op in blues for x in _xs(op))


def _xs(op):
    return [p[0] for p in op.path.points()]


def test_draw_wants_one_colour_for_each_solid():
    import funground as f
    f.size(100, 100)
    with pytest.raises(ValueError, match="one colour for each solid: 2 solids, 3 colours"):
        solid.draw([_cup(), _cup()], 50, 50, color=["red", "green", "blue"])


def test_draw_says_what_it_needs():
    with pytest.raises(TypeError, match="draw\\(\\) needs a solid, not str"):
        solid.draw(["cup"], 0, 0)
    with pytest.raises(ValueError, match="needs at least one solid"):
        solid.draw([], 0, 0)


# -- honest labels (FS-S-003) ----------------------------------------------------------------------------------------

def test_the_render_docstring_says_the_smoothing_is_display_only():
    assert "35 degrees" in solid.render.__doc__ and "the print has the flat faces" in solid.render.__doc__


def test_drawing_never_changes_what_is_saved_or_checked(tmp_path):
    import funground as f
    cup = _cup()
    before = (solid.mesh_resource(cup).key, cup.is_printable(), cup.volume)
    f.size(100, 100)
    solid.draw(cup, 50, 50, 20)                      # a tiny drawing: a coarse simplification
    assert (solid.mesh_resource(cup).key, cup.is_printable(), cup.volume) == before


def test_each_kind_of_approximation_has_its_size_in_mm():
    square = [(-10, -10), (10, -10), (10, 10), (-10, 10)]
    model = (solid.cylinder(5, 10) + solid.sphere(4).move(0, 0, 8)
             + solid.extrude(square, 20, twist=45).move(30, 0, 0)
             + solid.revolve([(5, 0), (8, 0), (8, 5), (5, 5)]).move(-30, 0, 0))
    lines = solid.mesh_resource(model).approximations
    assert len(lines) == 4 and all(" mm" in line and "at most" in line for line in lines)
