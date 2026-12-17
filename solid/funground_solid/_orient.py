"""Lay it flat: turn a solid onto the side that prints best (FS-S-015, card FAB-18).

The sides tried are the six faces of its box and the biggest flat faces of its convex hull (what it would rest on
if dropped on a table). For each, the solid is turned so that side faces down, and measured as the overhang check
measures it (FS-S-013): the area of faces leaning out more than 45 degrees past upright, off the bed. The best side
needs the least support; then has the most area on the bed, which helps it stick; then is the lowest.

Arrays are used through their own methods: numpy is imported only in _raster.py (the boundary test).
"""
from __future__ import annotations

import math

from . import _engine
from . import _model as m

OVERHANG = 45               # degrees past upright: the usual rule for FDM printers
HULL_SIDES = 20             # how many of the hull's biggest flat faces are tried, besides the box's six


def _normals(points, triangles):
    a, b, c = points[triangles[:, 0]], points[triangles[:, 1]], points[triangles[:, 2]]
    u, v = b - a, c - a
    nx = u[:, 1] * v[:, 2] - u[:, 2] * v[:, 1]
    ny = u[:, 2] * v[:, 0] - u[:, 0] * v[:, 2]
    nz = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    return a, b, c, nx, ny, nz, (nx * nx + ny * ny + nz * nz) ** 0.5


def measure(points, triangles) -> dict:
    """How a mesh, as it stands, prints: overhang area (mm²), steepest lean (degrees), their lowest and highest
    points above the bed (mm), area on the bed (mm²) and height (mm)."""
    a, b, c, nx, ny, nz, double = _normals(points, triangles)
    bottom = float(points[:, 2].min())
    near = bottom + 0.01
    on_bed = (a[:, 2] < near) & (b[:, 2] < near) & (c[:, 2] < near)
    leans = nz < -math.sin(math.radians(OVERHANG)) * double - 1e-9 * double
    bad = leans & ~on_bed & (double > 0)
    found = {"overhang": float(double[bad].sum()) / 2, "contact": float(double[on_bed].sum()) / 2,
             "height": float(points[:, 2].max()) - bottom, "worst": 0.0, "low": 0.0, "high": 0.0}
    if bad.any():
        found["worst"] = math.degrees(math.asin(min(1.0, float((-nz[bad] / double[bad]).max()))))
        found["low"] = float(min(a[bad][:, 2].min(), b[bad][:, 2].min(), c[bad][:, 2].min())) - bottom
        found["high"] = float(max(a[bad][:, 2].max(), b[bad][:, 2].max(), c[bad][:, 2].max())) - bottom
    return found


def _rotation(x: float, y: float, z: float):
    """The matrix of turn(x, y, z): about x, then y, then z, in degrees (as manifold3d's rotate)."""
    cx, sx = math.cos(math.radians(x)), math.sin(math.radians(x))
    cy, sy = math.cos(math.radians(y)), math.sin(math.radians(y))
    cz, sz = math.cos(math.radians(z)), math.sin(math.radians(z))
    rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    mul = lambda p, q: [[sum(p[i][k] * q[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mul(rz, mul(ry, rx))


def down(n) -> tuple[float, float, float]:
    """The turn(x, y, 0) that brings the direction *n* to point straight down."""
    nx, ny, nz = n
    length = math.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / length, ny / length, nz / length
    if nz < -0.9999999:
        return (0.0, 0.0, 0.0)                           # already down: no turn
    x = math.degrees(math.atan2(ny, nz))                 # about x: n into the xz-plane
    r = math.sqrt(ny * ny + nz * nz)
    y = math.degrees(math.atan2(nx, -r))                 # about y: then onto -z
    return (round(x, 9) % 360, round(y, 9) % 360, 0.0)


def sides(solid: m.Solid) -> list[tuple[float, float, float]]:
    """Directions to try as "down": the box's six, then the hull's biggest flat faces, without repeats."""
    tried = [(0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)]
    points, triangles = _engine.hull_arrays(solid)
    _, _, _, nx, ny, nz, double = _normals(points, triangles)
    faces = {}
    for i in range(len(double)):
        d = float(double[i])
        if d <= 0:
            continue
        key = (round(float(nx[i]) / d, 3), round(float(ny[i]) / d, 3), round(float(nz[i]) / d, 3))
        faces[key] = faces.get(key, 0.0) + d / 2
    for key, _ in sorted(faces.items(), key=lambda kv: -kv[1])[:HULL_SIDES]:
        if all(sum(p * q for p, q in zip(key, t)) < 0.9999 for t in tried):
            tried.append(key)
    return tried


def best(solid: m.Solid):
    """(turn, measured, as_is): the turn(x, y, 0) of the side that prints best, its measure, and the measure as it
    stands. Least overhang wins (within 1 mm² or 1%), then most area on the bed, then the lowest."""
    points, triangles = _engine.arrays(solid)
    as_is = measure(points, triangles)
    choices = []
    for n in sides(solid):
        turn = down(n)
        r = _rotation(*turn)
        turned = points.dot([[r[0][0], r[1][0], r[2][0]], [r[0][1], r[1][1], r[2][1]], [r[0][2], r[1][2], r[2][2]]])
        choices.append((turn, measure(turned, triangles)))
    least = min(found["overhang"] for _, found in choices)
    close = [(t, f) for t, f in choices if f["overhang"] <= least + max(1.0, 0.01 * least)]
    turn, found = max(close, key=lambda tf: (round(tf[1]["contact"], 1), -round(tf[1]["height"], 3), not any(tf[0])))
    return turn, found, as_is


def lay_flat(solid: m.Solid) -> m.Solid:
    """A copy turned onto its best side, its lowest point on the bed (z = 0), where it was across."""
    turn, _, _ = best(solid)
    turned = solid.rotate(*turn) if any(turn) else solid
    x0, y0, z0, x1, y1, z1 = _engine.bounds(turned)
    return turned.translate(0, 0, -z0) if abs(z0) > 1e-9 else turned
