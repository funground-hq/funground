"""The engine: turns a solid's tree into a closed mesh with manifold3d (S-447, ADR-009).

This is the only file that imports manifold3d (tests/test_boundaries.py). Everything it gives back is plain
Python: numbers, and lists of points and triangles. manifold3d keeps every result a valid closed solid, which is
what a slicer needs; funground never writes mesh booleans of its own (Objects_3D_Note.md, "Rejected for now").
"""
from __future__ import annotations

import math
import sys

from funground.capabilities import FungroundError
from . import _model as m

_ENGINE = None


class EngineFailure(FungroundError):
    """manifold3d gave no answer for a solid (FS-S-006; ADR-P3's "engine failure" kind).

    It names what could not be done and manifold3d's own status, and guesses no cause: the status is the engine's
    word, and a guess would sometimes be wrong. ``status`` is the status's name, as manifold3d's ``Error`` has it
    (for example ``"NonFiniteVertex"``).
    """
    kind = "engine failure"
    engine = "manifold3d"

    def __init__(self, status: str, detail: str) -> None:
        self.status = status
        super().__init__(f"manifold3d could not make this solid: it reported {status} ({detail}). Nothing was "
                         f"made, so there is nothing to draw, measure or save.")


def _failure(code) -> EngineFailure:
    """An EngineFailure from a manifold3d Error value: its name, and its own message (str of the value)."""
    return EngineFailure(code.name, str(code))


def _manifold3d():
    global _ENGINE
    if _ENGINE is None:
        try:
            import manifold3d
        except ImportError:
            if sys.platform == "emscripten":
                raise FungroundError("3D solids need the manifold3d package, and this page has not loaded it. "
                                     "Run the sketch on a computer, or ask the page's owner to add manifold3d.") from None
            raise FungroundError("3D solids need the manifold3d package, which comes with funground-solid. Install it again with:  "
                                 "python -m pip install --force-reinstall funground-solid") from None
        _ENGINE = manifold3d
    return _ENGINE


def _cross_section(polygons):
    # The polygons arrive already wound for manifold's Positive rule: outlines counter-clockwise, holes clockwise
    # (_model.orient). The union it performs then gives one clean cross-section.
    return _manifold3d().CrossSection([list(p) for p in polygons])


def _build(node):
    mf = _manifold3d()
    M = mf.Manifold
    if isinstance(node, m.Box):
        return M.cube((node.width, node.depth, node.height), node.center)
    if isinstance(node, m.Cylinder):
        return M.cylinder(node.height, node.radius, node.top_radius, node.sides, node.center)
    if isinstance(node, m.Sphere):
        return M.sphere(node.radius, node.sides)
    if isinstance(node, m.Extrude):
        steps = math.ceil(abs(node.twist) / 3)        # a twist is made in steps of 3 degrees at most: a true spiral
        return _cross_section(node.polygons).extrude(node.height, steps, node.twist, (node.top_scale, node.top_scale))
    if isinstance(node, m.Revolve):
        return _cross_section(node.polygons).revolve(node.sides, node.degrees)
    if isinstance(node, m.Move):
        return _build(node.child).translate((node.x, node.y, node.z))
    if isinstance(node, m.Turn):
        return _build(node.child).rotate((node.x, node.y, node.z))
    if isinstance(node, m.Scale):
        return _build(node.child).scale((node.x, node.y, node.z))
    if isinstance(node, m.Heights):
        from . import _raster
        points, triangles = _raster.height_map_mesh(node.thickness, node.cell)
        return M(mf.Mesh(vert_properties=points, tri_verts=triangles))
    if isinstance(node, m.Stamp):
        return _build(node.child)
    if isinstance(node, m.Blend):
        return _blended(node)
    if isinstance(node, m.Sweep):
        return _swept(node)
    if isinstance(node, m.Hollow):
        return _hollow(_build(node.child), node)
    if isinstance(node, m.Mesh):
        return _loaded(node)
    if isinstance(node, m.Join):
        parts = [_build(c) for c in node.children]
        op = {"union": mf.OpType.Add, "difference": mf.OpType.Subtract, "intersection": mf.OpType.Intersect}[node.kind]
        return M.batch_boolean(parts, op)
    raise TypeError(f"not a solid: {node!r}")


def _blended(node):
    """A blend as a manifold: _blend's sides, with the bottom and top triangulated here, turned the right way out."""
    from . import _blend, _raster
    mf = _manifold3d()
    points, triangles, laid = _blend.sides(node)
    k, last = len(laid[0]), (len(laid) - 1) * len(laid[0])
    bottom = mf.triangulate([laid[0]]).tolist()
    top = mf.triangulate([laid[-1]]).tolist()
    triangles = triangles + [(c, b, a) for a, b, c in bottom] + [(a + last, b + last, c + last) for a, b, c in top]

    def made(tris):
        verts, faces = _raster.mesh_arrays(points, tris)
        return mf.Manifold(mf.Mesh(vert_properties=verts, tri_verts=faces))

    man = made(triangles)
    if man.status() == mf.Error.NoError and man.volume() < 0:
        man = made([(c, b, a) for a, b, c in triangles])
    if man.status() != mf.Error.NoError or man.is_empty() or man.volume() <= 0:
        raise ValueError(f"blend(): the 3D engine could not make one solid of these outlines (it reports "
                         f"{_status(man)}, with {k} points round each). Try outlines more alike, or one in between")
    return man


def _swept(node):
    """A sweep as a manifold: _sweep's sides, the two caps for an open path (triangulated here), turned the right
    way out; a plain error if the engine cannot make one closed solid of it."""
    from . import _raster, _sweep
    mf = _manifold3d()
    points, triangles, k = _sweep.sides(node)
    if not node.closed:
        cap = mf.triangulate([[(u, v) for u, v in poly] for poly in node.polygons]).tolist()
        last = (len(node.path) - 1) * k
        triangles = triangles + [(c, b, a) for a, b, c in cap] + [(a + last, b + last, c + last) for a, b, c in cap]

    def made(tris):
        verts, faces = _raster.mesh_arrays(points, tris)
        return mf.Manifold(mf.Mesh(vert_properties=verts, tri_verts=faces))

    man = made(triangles)
    if man.status() == mf.Error.NoError and man.volume() < 0:
        man = made([(c, b, a) for a, b, c in triangles])
    if man.status() != mf.Error.NoError or man.is_empty() or man.volume() <= 0:
        bend = _sweep.sharpest_bend(node.path, node.closed)
        raise ValueError(f"sweep(): the shape carried along this path crosses itself, so it is not one solid (the "
                         f"3D engine reports {_status(man)}). Its sharpest bend turns {bend:.0f} degrees: a bend "
                         "tighter than the shape is wide folds the tube into itself. Add points to round the bend, "
                         "or make the shape smaller")
    return man


def _loaded(node):
    """A mesh from a file as a manifold, turned the right way out; a plain error if its surface is not closed."""
    from . import _raster
    mf = _manifold3d()

    def made(points, triangles):
        """The manifold, or None with manifold3d's reason: it raises for some bad meshes and marks others."""
        nonlocal reason
        verts, faces = _raster.mesh_arrays(points, triangles)
        try:
            man = mf.Manifold(mf.Mesh(vert_properties=verts, tri_verts=faces))
            reason = _status(man)
            return None if man.status() != mf.Error.NoError or man.is_empty() else man
        except mf.ManifoldError as error:
            reason = error.code.name
            return None

    reason = ""
    man = made(node.points, node.triangles)
    if man is None:                                           # hairline gaps, under 1/1000 mm: close them and try again
        man = made(*_raster.rounded(node.points, node.triangles, 0.001))
    if man is not None and man.volume() < 0:
        man = made(node.points, node.triangles[:, ::-1])
    if man is None:
        edges = _raster.open_edges(node.triangles)
        why = (f"{edges} of its edges do not join exactly two faces, so it has a hole, a loose face or a wall with no "
               "thickness" if edges else f"the 3D engine reports {reason}")
        raise ValueError(f"{node.source}: \"{node.name}\" is not a closed solid: {why}. A printer needs a closed "
                         "surface. In Blender, in Edit Mode, try Mesh > Clean Up > Fill Holes, then Mesh > Normals > "
                         "Recalculate Outside, and export it again")
    return man


def _status(man) -> str:
    return str(man.status()).rsplit(".", 1)[-1]


def _hollow(outside, node):
    """The shell of *outside*: it, less itself shrunk by a ball of the wall's radius (a Minkowski difference).

    The ball is a polygon with ``node.sides`` sides round, made a little larger than the wall so it holds a true
    ball of that radius: so no wall is thinner than asked, and none more than 1 / cos(180° / sides) of it thicker.
    To leave a face open, the solid's outline at that face is first carried on past it, so the inside breaks out
    through the face and the walls keep their thickness up to the rim."""
    mf = _manifold3d()
    M = mf.Manifold
    if outside.is_empty():
        return outside
    ball = M.sphere(node.wall / math.cos(math.pi / node.sides), node.sides)
    shape = outside.mirror((0, 0, 1)) if node.open == "bottom" else outside
    grown = shape
    if node.open is not None:
        x0, y0, z0, x1, y1, z1 = shape.bounding_box()
        rim = shape.slice(z1 - min(node.wall, (z1 - z0)) * 1e-3)
        if not rim.is_empty():
            grown = shape + rim.extrude(3 * node.wall).translate((0, 0, z1 - node.wall * 1e-3))
    inside = grown.minkowski_difference(ball)
    if inside.is_empty():
        raise ValueError(f"hollow(): this solid is nowhere more than twice {node.wall:g} mm thick, so walls "
                         f"{node.wall:g} mm thick leave nothing inside. Give a thinner wall")
    shell = shape - inside
    return shell.mirror((0, 0, 1)) if node.open == "bottom" else shell


def manifold(solid: m.Solid):
    """The manifold3d object for *solid*, built once and kept on the solid.

    If manifold3d cannot make it, this raises EngineFailure with manifold3d's status, whether manifold3d raised
    while building (an infinite size) or built a result that carries an error status (a point moved to infinity).
    Every other function here goes through this one, so none of them meets a bad result.
    """
    if solid._mesh is None:
        mf = _manifold3d()
        try:
            man = _build(solid._node)
        except mf.ManifoldError as error:
            raise _failure(error.code) from None
        code = man.status()
        if code != mf.Error.NoError:
            raise _failure(code)
        solid._mesh = man
    return solid._mesh


def mesh(solid: m.Solid, refine: float | None = None) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int]]]:
    """The solid's points (in mm) and triangles (three point indices each, counter-clockwise seen from outside).
    With *refine*, long edges are split until none is longer than that many millimetres (for the preview)."""
    man = manifold(solid)
    try:
        if refine:
            man = man.refine_to_length(refine)
        out = man.to_mesh()
    except _manifold3d().ManifoldError as error:
        raise _failure(error.code) from None
    points = [tuple(float(v) for v in row[:3]) for row in out.vert_properties.tolist()]
    triangles = [tuple(int(i) for i in tri) for tri in out.tri_verts.tolist()]
    return points, triangles


def arrays(solid: m.Solid):
    """The solid's points (an n x 3 array of mm) and triangles (an m x 3 array of point indices), as numpy arrays,
    for the renderer. numpy comes with manifold3d; this module does not import it."""
    out = manifold(solid).to_mesh()
    return out.vert_properties[:, :3].astype("float64"), out.tri_verts.astype("int64")


def preview_arrays(solid: m.Solid, tolerance: float, refine: float):
    """Points and triangles for the quick preview, as numpy arrays: details smaller than *tolerance* mm are merged
    away (``simplify``: the drawing cannot show them), then long edges are split to at most *refine* mm, so that
    the far-to-near sort works on small triangles."""
    man = manifold(solid)
    try:
        if tolerance > 0:
            man = man.simplify(tolerance)
        if refine > 0:
            man = man.refine_to_length(refine)
        out = man.to_mesh()
    except _manifold3d().ManifoldError as error:
        raise _failure(error.code) from None
    return out.vert_properties[:, :3].astype("float64"), out.tri_verts.astype("int64")


def bounds(solid: m.Solid) -> tuple[float, float, float, float, float, float]:
    man = manifold(solid)
    if man.is_empty():
        return (0.0,) * 6
    return tuple(float(v) for v in man.bounding_box())


def volume(solid: m.Solid) -> float:
    return float(manifold(solid).volume())


def is_printable(solid: m.Solid) -> bool:
    """True for one closed, valid, non-empty mesh. A solid the engine could not make raises EngineFailure instead
    of answering False: "not printable" would be a guess, and the engine gave no answer."""
    return not manifold(solid).is_empty()


# -- thin walls (FS-S-012) ---------------------------------------------------------------------------------------
# A slicer prints a solid one layer at a time, and a nozzle cannot lay a line narrower than itself. So the check
# slices the solid as a slicer does, and asks of each slice: what is lost if it shrinks by half the limit and grows
# back? A wall thinner than the limit vanishes when it shrinks, so it does not come back; a thick one does. (This
# is a morphological "opening"; the corners come back exactly with mitred joins.) A sphere's top layers or a
# cone's tip are thin in one direction only, and print fine, so a spot counts only where slices in two of the
# three directions (up, across, along) find it.

_TURN_UP = {"z": (0, 0, 0), "x": (0, -90, 0), "y": (90, 0, 0)}     # turns that bring each axis up to z


def _lost(section, width: float):
    E = _manifold3d()
    if section.is_empty():
        return []
    opened = section.offset(-width / 2, E.JoinType.Miter, 1000).offset(width / 2, E.JoinType.Miter, 1000)
    return [piece for piece in (section - opened).decompose() if piece.area() > 0.05 * width * width]


def _box(axis: str, h: float, step: float, piece) -> tuple[float, ...]:
    """A lost piece's box in the solid's own (x, y, z), from its slice across *axis* at height *h*."""
    a0, b0, a1, b1 = piece.bounds()
    lo, hi = h - step / 2, h + step / 2
    if axis == "z":
        return (a0, a1, b0, b1, lo, hi)
    if axis == "x":                         # turned (0, -90, 0): x' = -z, y' = y
        return (lo, hi, b0, b1, -a1, -a0)
    return (a0, a1, lo, hi, -b1, -b0)       # turned (90, 0, 0): x' = x, y' = -z


def _overlap(a, b) -> bool:
    return all(a[2 * i] <= b[2 * i + 1] and b[2 * i] <= a[2 * i + 1] for i in range(3))


def thin_spots(solid: m.Solid, width: float, slices: int = 150, least: float = 0.2):
    """Where *solid* is thinner than *width*: (box, axis, height) for each slice's lost piece that slices in
    another direction also find. Each direction is sliced *slices* times across the part, but never closer than
    *least* mm. Returns the spots and the widest spacing used, in mm."""
    man = manifold(solid)
    found = {}
    widest = least
    for axis, turn in _TURN_UP.items():
        turned = man.rotate(turn) if axis != "z" else man
        box = turned.bounding_box()
        step = max(least, (box[5] - box[2]) / slices)
        widest = max(widest, step)
        boxes = []
        h = box[2] + step / 2
        while h < box[5]:
            boxes += [(_box(axis, h, step, piece), axis, h) for piece in _lost(turned.slice(h), width)]
            h += step
        found[axis] = boxes
    spots = [(box, axis, h) for axis, boxes in found.items() for box, _, h in boxes
             if any(_overlap(box, other) for a2, others in found.items() if a2 != axis for other, _, _ in others)]
    return spots, widest


def narrowest(solid: m.Solid, axis: str, h: float, width: float) -> float:
    """The narrowest wall in one slice: the smallest opening width that loses something, to width / 4096."""
    man = manifold(solid)
    section = (man.rotate(_TURN_UP[axis]) if axis != "z" else man).slice(h)
    lo, hi = 0.0, width
    for _ in range(12):
        mid = (lo + hi) / 2
        if _lost(section, mid):
            hi = mid
        else:
            lo = mid
    return hi


def hull_arrays(solid: m.Solid):
    """The convex hull's mesh, as arrays: its biggest flat faces are the sides a part can lie on (FS-S-015)."""
    out = manifold(solid).hull().to_mesh()
    return out.vert_properties[:, :3].astype("float64"), out.tri_verts.astype("int64")


def shadow_area(solid: m.Solid) -> float:
    """The area of the solid's shadow on the xy-plane, looking straight down, in mm² (FS-S-016)."""
    man = manifold(solid)
    return 0.0 if man.is_empty() else float(man.project().area())
