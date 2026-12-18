"""The solid library (S-447 spike, ADR-009): solids made in code, a preview on the canvas, 3MF and STL for a slicer.

Sizes and volumes are checked within a tolerance, never by pixels: two correct engines may differ in their
triangles but not in the object (Objects_3D_Note.md, "A contract for each writer").
"""
from __future__ import annotations

import math
import struct
import xml.etree.ElementTree as ET
import zipfile

import pytest

pytest.importorskip("manifold3d")

import funground as f
from funground import api, ir, solid
from funground.capabilities import FungroundError
import funground_solid
from funground_solid import _engine, _files
from funground_solid._model import orient


def close(a, b, rel=1e-6):
    return all(math.isclose(x, y, rel_tol=rel, abs_tol=1e-6) for x, y in zip(a, b))


def mesh_volume(points, triangles) -> float:
    """The volume a closed mesh holds (the divergence theorem), worked out from the file's own numbers."""
    return sum(
        (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
        for a, b, c in ((points[i], points[j], points[k]) for i, j, k in triangles))


def read_stl(data: bytes):
    count = struct.unpack_from("<I", data, 80)[0]
    assert len(data) == 84 + 50 * count
    points, triangles = [], []
    for n in range(count):
        v = struct.unpack_from("<12f", data, 84 + 50 * n)
        points += [v[3:6], v[6:9], v[9:12]]
        triangles.append((3 * n, 3 * n + 1, 3 * n + 2))
    return points, triangles


def test_box_size_and_volume():
    b = solid.box(20, 10, 5)
    assert close(b.size, (20, 10, 5)) and math.isclose(b.volume, 1000)
    assert b.is_printable()


def test_a_hole_cuts_material_away():
    plate = solid.box(40, 40, 4, center=True)
    hole = solid.cylinder(10, 10, sides=256, center=True)
    cut = plate - hole
    assert math.isclose(cut.volume, 40 * 40 * 4 - math.pi * 25 * 4, rel_tol=0.002)
    assert close(cut.size, (40, 40, 4)) and cut.is_printable()
    assert _engine.manifold(cut).genus() == 1           # one hole through it


def test_union_and_intersection():
    a, b = solid.box(10, 10, 10), solid.box(10, 10, 10).translate(5, 0, 0)
    assert math.isclose((a + b).volume, 1500) and math.isclose((a & b).volume, 500)


def test_moves_leave_the_original_alone():
    b = solid.box(10, 20, 30)
    turned = b.rotate(z=90)
    assert close(turned.size, (20, 10, 30)) and close(b.size, (10, 20, 30))
    assert close(b.scale(2).size, (20, 40, 60)) and close(b.scale(1, 2, 3).size, (10, 40, 90))


def test_extrude_points_and_a_path_with_a_hole():
    square = [(0, 0), (10, 0), (10, 10), (0, 10)]
    assert math.isclose(solid.extrude(square, 2).volume, 200)
    ring = f.path().rect(0, 0, 20, 20).rect(5, 5, 10, 10)           # the inner square is a hole, either way round
    assert math.isclose(solid.extrude(ring, 1).volume, 400 - 100)
    assert math.isclose(solid.extrude(list(reversed(square)), 2).volume, 200)


def test_orient_makes_outlines_and_holes_alternate():
    outer = [(0, 0), (0, 10), (10, 10), (10, 0)]                   # clockwise
    hole = [(2, 2), (8, 2), (8, 8), (2, 8)]                        # counter-clockwise
    o, h = orient([outer, hole])
    area = lambda p: 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]))
    assert area(o) > 0 > area(h)


def test_extruded_text_is_printable_and_reads_from_above():
    f.text_size(10)
    word = solid.extrude(f.text_path("Ob", 0, 0), 2)
    assert word.is_printable() and word.volume > 0
    x0, y0, _, x1, y1, _ = _engine.bounds(word)
    assert x1 > x0 and y1 <= 0                                      # the canvas's y goes down; up is +y in 3D
    assert _engine.manifold(word).genus() >= 1                      # the counters of O and b are holes


def test_revolve_makes_a_round_solid():
    cup = solid.revolve([(0, 0), (10, 0), (10, 20), (0, 20)], sides=256)
    assert math.isclose(cup.volume, math.pi * 100 * 20, rel_tol=0.002)
    assert close(cup.size, (20, 20, 20), rel=0.01)


def test_typed_points_count_y_up_and_a_drawn_path_reads_as_on_the_canvas():
    cone = solid.revolve([(0, 0), (10, 0), (0, 20)])              # wide at the bottom, as typed
    low, high = _engine.bounds(cone)[2], _engine.bounds(cone)[5]
    assert (low, high) == (0.0, 20.0)
    wedge = solid.extrude([(0, 0), (10, 0), (0, 5)], 1)            # the point at y=5 is toward +y
    assert _engine.bounds(wedge)[4] == 5.0
    f.size(100, 100)
    p = f.path()
    p.move_to(0, 0)
    p.line_to(10, 0)
    p.line_to(0, 5)                                                # down the canvas ...
    p.close()
    assert _engine.bounds(solid.extrude(p, 1))[1] == -5.0          # ... is toward -y seen from above


@pytest.mark.parametrize("bad", [lambda: solid.box(0, 1, 1), lambda: solid.cylinder(5, -1),
                                 lambda: solid.extrude([(0, 0), (1, 1), (2, 2)], 1), lambda: solid.revolve([(0, 0)], 0),
                                 lambda: solid.box(1, 1, 1).scale(0), lambda: solid.sphere(2, sides=2)])
def test_bad_values_raise_value_error(bad):
    with pytest.raises(ValueError):
        bad()


def test_joining_a_non_solid_says_what_is_wrong():
    with pytest.raises(TypeError, match="another solid"):
        solid.box(1, 1, 1) + 3


def test_stl_holds_the_same_object(tmp_path):
    tag = solid.box(30, 20, 3) - solid.cylinder(5, 6).translate(5, 10, -1)
    tag.save(tmp_path / "tag.stl")
    points, triangles = read_stl((tmp_path / "tag.stl").read_bytes())
    assert math.isclose(mesh_volume(points, triangles), tag.volume, rel_tol=1e-4)


def test_3mf_says_millimetres_and_holds_the_same_object(tmp_path):
    tag = solid.box(30, 20, 3) - solid.cylinder(5, 6).translate(5, 10, -1)
    tag.save(str(tmp_path / "tag.3mf"))
    with zipfile.ZipFile(tmp_path / "tag.3mf") as z:
        assert {"[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model"} <= set(z.namelist())
        root = ET.fromstring(z.read("3D/3dmodel.model"))
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
    assert root.get("unit") == "millimeter"
    points = [(float(v.get("x")), float(v.get("y")), float(v.get("z"))) for v in root.iterfind(".//m:vertex", ns)]
    triangles = [(int(t.get("v1")), int(t.get("v2")), int(t.get("v3"))) for t in root.iterfind(".//m:triangle", ns)]
    assert math.isclose(mesh_volume(points, triangles), tag.volume, rel_tol=1e-3)
    edges = {}
    for i, j, k in triangles:                                       # closed: every edge is shared by two triangles
        for e in ((i, j), (j, k), (k, i)):
            key = tuple(sorted(e))
            edges[key] = edges.get(key, 0) + 1
    assert set(edges.values()) == {2}


def test_saving_needs_a_known_ending_and_something_to_save(tmp_path):
    with pytest.raises(ValueError, match=r"\.3mf"):
        solid.box(1, 1, 1).save(tmp_path / "x.obj")
    with pytest.raises(ValueError, match="empty"):
        (solid.box(1, 1, 1) - solid.box(3, 3, 3).translate(-1, -1, -1)).save(tmp_path / "x.3mf")


def test_draw_puts_shaded_shapes_on_the_canvas(monkeypatch):
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")
    f.size(200, 200)
    sketch = api.canvas_sketch()
    f.fill(200, 100, 50)
    before = len(sketch.frame.ops)
    solid.draw(solid.box(10, 10, 10), 100, 100, 150)
    shapes = [op for op in sketch.frame.ops[before:] if isinstance(op, ir.FillPath)]
    assert len(shapes) >= 3                                         # at least three faces of a box face the camera
    shades = {op.color for op in shapes}
    assert len(shades) >= 2                                         # lit and shadowed faces differ
    assert sketch.style.fill == f.color(200, 100, 50)               # the learner's own fill is left as it was


def test_draw_is_the_same_every_time(monkeypatch):
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")
    f.size(200, 200)
    sketch = api.canvas_sketch()
    tag = solid.box(30, 20, 3) - solid.cylinder(5, 6).translate(5, 10, -1)
    runs = []
    for _ in range(2):
        before = len(sketch.frame.ops)
        solid.draw(tag, 100, 100, 150, turn=20, tilt=40)
        runs.append(sketch.frame.ops[before:])
    assert runs[0] == runs[1]


def test_missing_engine_names_the_install(monkeypatch):
    monkeypatch.setattr(_engine, "_ENGINE", None)
    import builtins
    real_import = builtins.__import__

    def no_manifold(name, *args, **kwargs):
        if name == "manifold3d":
            raise ImportError(name)
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", no_manifold)
    with pytest.raises(FungroundError, match=r"pip install --force-reinstall funground-solid"):
        solid.box(1, 1, 1).volume


def test_draw_joins_neighbouring_triangles_of_one_shade(monkeypatch):
    """Triangles next to each other in painting order with the same shade are painted as one path (S-455): a
    box's preview has three shades and fewer shapes than triangles in view."""
    monkeypatch.setenv("FUNGROUND_HEADLESS", "1")
    f.size(200, 200)
    f.fill("orange")
    box = solid.box(20, 20, 20)
    solid.draw(box, 100, 100, 150)
    fills = [op for op in api.active_sketch().frame.ops if isinstance(op, ir.FillPath)]
    assert len({op.color for op in fills}) == 3
    points, triangles = funground_solid._preview_mesh(box, 150 / (2 * funground_solid._preview_cache(box)["radius"]))
    assert len(fills) < len(triangles) / 2                 # at most half the triangles face the camera
