"""A solid's mesh as a resource for others: the scene, a renderer, a physics world, a file (FS-S-001).

The solid library measures in millimetres, because slicers and 3MF do (ADR-009). The shared 3D scene measures in
metres, z up (physics FP-ADR-0002 and FP-ADR-0022; core's scene model, Runtime_Architecture.md §5). This is the one
seam between them: ``mesh_resource(solid)`` gives the solid's triangles in metres, as float32 and int32 arrays,
under a key made from their content, with a plain account of where the mesh is not the shape that was asked for.

The key is the one physics uses for its meshes (``funground_physics/three/_mesh.py``): the first 16 hex digits of
sha1 over the float32 vertices then the int32 triangles. The same solid gives the same key in both libraries, so a
renderer receives the mesh once.

Exact and approximate (the "honest model", Coordination_Review_16Dec.md §2): every number in ``approximations`` is
worked out from the solid's own tree, not estimated. Round sides are flat faces; a twist is made in steps; the
float32 copy rounds positions. ``is_printable`` and the saved 3MF and STL files are not touched by any of this: they
come from the full float64 mesh.

No numpy import here (tests/test_solid_boundaries.py): the arrays come from the engine and have their own methods.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass

from . import _engine
from . import _model as m
from ._honest import Assumption, Value

METRES_PER_MM = 0.001


@dataclass(frozen=True, eq=False)
class MeshResource:
    """A solid's triangles for a renderer, a physics world or a file, in metres with z up.

    key: 16 hex digits naming the content: equal meshes have equal keys.
    vertices: an n x 3 float32 array of points, in metres.
    triangles: an m x 3 int32 array of point numbers, counter-clockwise seen from outside.
    exact: True when the mesh is the asked-for shape, apart from rounding to float32.
    approximations: one line for each way it is not (ADR-P3's Assumption): str(line) is its sentence, with sizes
        in millimetres; line.values holds those numbers as shown; line.about is "model", or "view" for the
        preview's simplification; line.label is "simplified".
    rounding: the most any point moved when rounded to float32, in millimetres.
    """
    key: str
    vertices: object
    triangles: object
    exact: bool
    approximations: tuple[Assumption, ...]
    rounding: float

    units = "m"
    up = "z"

    def __iter__(self):
        """``vertices, triangles = resource``: the pair a physics world's mesh() takes."""
        return iter((self.vertices, self.triangles))

    def __repr__(self) -> str:
        label = "exact" if self.exact else f"{len(self.approximations)} approximation(s)"
        return f"<MeshResource {self.key}: {len(self.vertices)} points, {len(self.triangles)} triangles, {label}>"


def content_key(vertices, triangles) -> str:
    """The key physics gives the same mesh: sha1 of float32 vertices, then int32 triangles, first 16 hex digits."""
    data = vertices.astype("float32").tobytes() + triangles.astype("int32").tobytes()
    return hashlib.sha1(data).hexdigest()[:16]


def _gap(radius: float, sides: int) -> float:
    """How far a circle of *radius* drawn with *sides* flat sides falls inside the true circle, at most."""
    return radius * (1 - math.cos(math.pi / sides))


def _shown(x: float, spec: str) -> tuple[str, float]:
    """A number formatted as the sentence shows it, and that same number back as a float, for its Value."""
    text = format(x, spec)
    return text, float(text)


def _mm(name: str, shown: float) -> Value:
    return Value(name, shown, "mm", si=shown / 1000)


def _line(text: str, *values: Value, about: str = "model") -> Assumption:
    return Assumption(about, "simplified", text, values)


def _round_side(kind: str, radius: float, sides: int, how: str, where: str) -> Assumption:
    """The line for a round thing made of flat faces or steps: its radius, its sides, and the gap they leave."""
    r_text, r = _shown(radius, "g")
    gap_text, gap = _shown(_gap(radius, sides), ".3g")
    return _line(f"{kind} of radius up to {r_text} mm {how.format(sides=sides)}: at most {gap_text} mm {where}",
                 _mm("radius", r), Value("sides", sides), _mm("gap", gap))


def _flat_segments(node, scale: float) -> list[Assumption]:
    """The line for an outline drawn as a path: its curves became flat segments (0 for typed points: none)."""
    if not node.flattened:
        return []
    gap_text, gap = _shown(node.flattened * scale, ".3g")
    return [_line(f"the drawn shape's curves are flat segments: at most {gap_text} mm off the curve", _mm("gap", gap))]


def _approximations(node, scale: float = 1.0) -> list[Assumption]:
    """Each place in the tree where the mesh is not the asked-for shape, with its size in mm after scaling.

    *scale* is the largest scale factor above the node, so under a scale that differs by axis, a size here is the
    most it can be ("up to", "at most"), never less than the real one."""
    if isinstance(node, m.Cylinder):
        r = max(node.radius, node.top_radius) * scale
        return [_round_side("a round side", r, node.sides, "is {sides} flat faces", "inside the circle")]
    if isinstance(node, m.Sphere):
        r = node.radius * scale
        return [_round_side("a sphere", r, node.sides, "is flat faces in {sides} steps round", "inside")]
    if isinstance(node, m.Revolve):
        r = max((abs(x) for poly in node.polygons for x, _ in poly), default=0.0) * scale
        return [_round_side("a revolved shape", r, node.sides, "turns in {sides} steps a full turn",
                            "inside the true curve")] + _flat_segments(node, scale)
    if isinstance(node, m.Extrude):
        lines = _flat_segments(node, scale)
        if node.twist:
            steps = math.ceil(abs(node.twist) / 3)          # as _engine._build makes it
            r = max((math.hypot(x, y) for poly in node.polygons for x, y in poly), default=0.0) * scale
            twist_text, twist = _shown(node.twist, "g")
            step_text, step = _shown(abs(node.twist) / steps, ".3g")
            gap_text, gap = _shown(r * (1 - math.cos(math.radians(abs(node.twist) / steps) / 2)), ".3g")
            lines.append(_line(f"a {twist_text} degree twist is {steps} straight steps of {step_text} degrees: "
                               f"at most {gap_text} mm off the true spiral",
                               Value("twist", twist, "°"), Value("steps", steps), Value("step", step, "°"),
                               _mm("gap", gap)))
        return lines
    if isinstance(node, m.Blend):
        return _flat_segments(node, scale)
    if isinstance(node, m.Sweep):
        from . import _sweep
        lines = _flat_segments(node, scale)
        bend = _sweep.sharpest_bend(node.path, node.closed)
        if bend > 0:
            r = max((math.hypot(x, y) for poly in node.polygons for x, y in poly), default=0.0) * scale
            bend_text, angle = _shown(bend, ".3g")
            gap_text, gap = _shown(r * (1 - math.cos(math.radians(angle) / 2)), ".3g")
            lines.append(_line(f"the swept path is straight between its points; at its sharpest bend, {bend_text} "
                               "degrees, the shape is set square to neither straight: the solid there is at most "
                               f"{gap_text} mm thinner than the shape", Value("bend", angle, "°"), _mm("gap", gap)))
        return lines
    if isinstance(node, (m.Move, m.Turn)):
        return _approximations(node.child, scale)
    if isinstance(node, m.Scale):
        return _approximations(node.child, scale * max(abs(node.x), abs(node.y), abs(node.z)))   # a mirror is -1
    if isinstance(node, m.Mesh):
        return [_line(f"\"{node.name}\" is a mesh loaded from {node.source}: its flat faces are the file's own, and "
                      "nothing here knows what curves they stand for")]
    if isinstance(node, m.Heights):
        return list(node.lines)
    if isinstance(node, m.Stamp):
        from . import _stamp
        return (list(_stamp.assumptions(node.depth * scale, node.how)) + _approximations(node.solid, scale)
                + _approximations(node.drawing, scale))
    if isinstance(node, m.Hollow):
        wall_text, wall = _shown(node.wall * scale, "g")
        most_text, most = _shown(node.wall * scale / math.cos(math.pi / node.sides), ".3g")
        return _approximations(node.child, scale) + [_line(
            f"hollow: the inside is the solid shrunk by a ball of {node.sides} sides, so each wall is {wall_text} to "
            f"{most_text} mm thick", Value("sides", node.sides), _mm("wall", wall), _mm("thickest", most))]
    if isinstance(node, m.Join):
        return [line for child in node.children for line in _approximations(child, scale)]
    return []                                               # a box: flat, exact


def mesh_resource(solid: m.Solid, tolerance: float = 0.0, refine: float = 0.0) -> MeshResource:
    """The solid's mesh in metres, keyed by its content and labelled with what it approximates.

    *tolerance* and *refine* (both mm) are for the quick preview: details smaller than *tolerance* are merged away,
    which changes the shape and is said in ``approximations``; edges longer than *refine* are split, which adds
    points on the same surface and changes no shape, so it is not. With neither, the mesh is the engine's full
    one. Kept on the solid, so asking again costs nothing.
    """
    if not isinstance(solid, m.Solid):
        raise TypeError(f"mesh_resource() needs a solid, not {type(solid).__name__}")
    cache = solid._resources
    if cache is None:
        cache = solid._resources = {}
    wanted = (float(tolerance), float(refine))
    if wanted in cache:
        return cache[wanted]
    if tolerance > 0 or refine > 0:
        points, triangles = _engine.preview_arrays(solid, tolerance, refine)
    else:
        points, triangles = _engine.arrays(solid)
    vertices = (points * METRES_PER_MM).astype("float32")
    triangles = triangles.astype("int32")
    notes = list(dict.fromkeys(_approximations(solid._node)))     # copies in a row or ring: each line once
    if tolerance > 0:
        tol_text, tol = _shown(tolerance, ".3g")
        notes.append(_line(f"simplified for the preview: details under {tol_text} mm merged away",
                           _mm("tolerance", tol), about="view"))
    # float32 keeps 24 bits, so a point moves at most half a step at the largest number in the mesh
    rounding = float(abs(points).max()) * 2.0 ** -24 if len(points) else 0.0
    resource = MeshResource(content_key(vertices, triangles), vertices, triangles, not notes, tuple(notes), rounding)
    cache[wanted] = resource
    return resource
