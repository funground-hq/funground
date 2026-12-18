"""Sweep: a flat shape carried along a path in space, as icing is piped (FS-S-035, card SOL-7 split 2).

At each point of the path the shape is set square to the path's direction there (the average of the two segments
that meet at it), and each copy is joined to the next. The shape does not spin about the path as it goes: each
copy's sideways direction is the last one's, carried round the bend (a parallel-transport frame). Round a closed
path, whatever spin is left when it comes back to its start is shared out evenly along it, so the ends meet.

The engine has no sweep, so the sides' triangles are made here, in plain Python (D-224: manifold3d only in
_engine, numpy only in _raster). _engine adds the two end caps, which manifold3d triangulates, and checks that the
whole is one closed solid. A path that bends tighter than the shape is wide makes the tube cross itself; that is
said plainly, with the sharpest bend.

At a bend of a degrees the copy is square to the average direction, not to either segment, so the tube there is
up to 1 - cos(a / 2) thinner than the shape. mesh_resource says so for the sharpest bend.
"""
from __future__ import annotations

import math

from . import _model as m


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _mul(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    n = math.sqrt(_dot(a, a))
    return _mul(a, 1 / n) if n > 0 else a


def check_path(path, closed: bool) -> tuple[tuple[float, float, float], ...]:
    """The path as (x, y, z) points in mm: two or more (three for a closed path), no two in a row the same."""
    if not isinstance(path, (list, tuple)) or not path:
        raise TypeError("sweep(): the path is a list of points, (x, y, z) or (x, y), in mm")
    points = []
    for p in path:
        if not isinstance(p, (list, tuple)) or len(p) not in (2, 3):
            raise TypeError(f"sweep(): each point of the path is (x, y, z) or (x, y), in mm (one is {p!r})")
        x, y, *z = p
        points.append((m.number(x, "x"), m.number(y, "y"), m.number(z[0], "z") if z else 0.0))
    if closed and len(points) > 2 and math.dist(points[0], points[-1]) < 1e-9:
        points.pop()                                      # a closed path given with its start repeated at its end
    if len(points) < (3 if closed else 2):
        raise ValueError(f"sweep(): a{' closed' if closed else 'n open'} path needs at least "
                         f"{3 if closed else 2} points (it has {len(points)})")
    for a, b in zip(points, points[1:] + (points[:1] if closed else [])):
        if math.dist(a, b) < 1e-9:
            raise ValueError(f"sweep(): two points in a row of the path are the same, {a}: take one out")
    return tuple(points)


def _segments(path, closed: bool):
    n = len(path)
    return [_unit(_sub(path[(i + 1) % n], path[i])) for i in range(n if closed else n - 1)]


def frames(path, closed: bool):
    """Each point's direction along the path, and the two directions square to it the shape is laid along."""
    n = len(path)
    seg = _segments(path, closed)
    tangents = []
    for i in range(n):
        if closed:
            before, after = seg[i - 1], seg[i]
        else:
            before, after = seg[max(i - 1, 0)], seg[min(i, n - 2)]
        t = _unit(_add(before, after))
        tangents.append(t if _dot(t, t) > 0 else after)
    t0 = tangents[0]
    side = _cross((0.0, 0.0, 1.0), t0) if abs(t0[2]) < 0.99 else (1.0, 0.0, 0.0)
    normals = [_unit(_sub(side, _mul(t0, _dot(side, t0))))]
    for t in tangents[1:]:
        last = normals[-1]
        normals.append(_unit(_sub(last, _mul(t, _dot(last, t)))))   # carried round the bend, no spin about the path
    if closed:                                                       # share out the spin left at the loop's end
        back = _unit(_sub(normals[-1], _mul(t0, _dot(normals[-1], t0))))
        left = math.atan2(_dot(back, _cross(t0, normals[0])), _dot(back, normals[0]))
        for i in range(n):
            angle = -left * i / n
            t, nn = tangents[i], normals[i]
            normals[i] = _add(_mul(nn, math.cos(angle)), _mul(_cross(t, nn), math.sin(angle)))
    binormals = [_cross(t, nn) for t, nn in zip(tangents, normals)]
    return tangents, normals, binormals


def sharpest_bend(path, closed: bool) -> float:
    """The largest turn, in degrees, between two segments that meet."""
    seg = _segments(path, closed)
    pairs = zip(seg, seg[1:] + (seg[:1] if closed else []))
    return max((math.degrees(math.acos(max(-1.0, min(1.0, _dot(a, b))))) for a, b in pairs), default=0.0)


def sides(node):
    """The sweep's points (mm) and its sides' triangles; the caps, for an open path, are _engine's to add."""
    _t, normals, binormals = frames(node.path, node.closed)
    flat = [pt for poly in node.polygons for pt in poly]
    k = len(flat)
    points = [_add(_add(p, _mul(nn, u)), _mul(bb, v))
              for p, nn, bb in zip(node.path, normals, binormals) for u, v in flat]
    rings = len(node.path)
    triangles = []
    start = 0
    for poly in node.polygons:
        size = len(poly)
        for i in range(rings if node.closed else rings - 1):
            a, b = i * k + start, ((i + 1) % rings) * k + start
            for j in range(size):
                j2 = (j + 1) % size
                triangles.append((a + j, a + j2, b + j2))
                triangles.append((a + j, b + j2, b + j))
        start += size
    return points, triangles, k


def _segment_gap(p1, q1, p2, q2) -> float:
    """The shortest distance between segment p1-q1 and segment p2-q2."""
    d1, d2, r = _sub(q1, p1), _sub(q2, p2), _sub(p1, p2)
    a, e, f = _dot(d1, d1), _dot(d2, d2), _dot(d2, r)
    c, b = _dot(d1, r), _dot(d1, d2)
    denom = a * e - b * b
    s = min(1.0, max(0.0, (b * f - c * e) / denom)) if denom > 1e-12 else 0.0
    t = (b * s + f) / e
    if t < 0:
        t, s = 0.0, min(1.0, max(0.0, -c / a))
    elif t > 1:
        t, s = 1.0, min(1.0, max(0.0, (b - c) / a))
    return math.dist(_add(p1, _mul(d1, s)), _add(p2, _mul(d2, t)))


def _place(p) -> str:
    return "(" + ", ".join(f"{v:g}" for v in (round(c, 2) for c in p)) + ")"


def check_crossing(polygons, path, closed: bool) -> None:
    """A plain error if the shape carried along the path would cross itself, so the learner hears it at sweep().

    The shape's reach is the furthest any point of it lies from its (0, 0). At a bend of a degrees the copies of
    the shape fan out round the inside of the bend by reach * tan(a / 2) along each segment; two bends' fans must
    fit on the segment between them. Apart from that, two stretches of path further apart along it than half a turn
    of the shape's reach must stay more than twice the reach apart in space. The test is cautious: a shape thinner
    than its reach in one direction can pass closer than it allows.
    """
    reach = max(math.hypot(u, v) for poly in polygons for u, v in poly)
    n = len(path)
    count = n if closed else n - 1
    seg = _segments(path, closed)
    lengths = [math.dist(path[i], path[(i + 1) % n]) for i in range(count)]
    bends = [0.0] * n                                         # the turn at each point, in radians
    for i in range(n):
        if closed or 0 < i < n - 1:
            bends[i] = math.acos(max(-1.0, min(1.0, _dot(seg[i - 1], seg[i % count]))))
    for i, a in enumerate(bends):
        if a > math.radians(179):
            raise ValueError(f"sweep(): the path turns straight back on itself at point {i} {_place(path[i])}, so "
                             "the solid would fold into itself. Go round the turn with a few more points")
    fan = [reach * math.tan(a / 2) for a in bends]
    for i in range(count):
        j = (i + 1) % n
        if fan[i] + fan[j] > lengths[i] + 1e-9:
            worst = i if bends[i] >= bends[j] else j
            raise ValueError(f"sweep(): the bend at point {worst} {_place(path[worst])} turns "
                             f"{math.degrees(bends[worst]):.0f} degrees, too tight for a shape that reaches "
                             f"{reach:g} mm from its middle: the solid would cross itself on the inside of the bend. "
                             "Make the bend wider, go round it with more points spread further apart, or make the "
                             "shape smaller")
    starts = [0.0]
    for length in lengths:
        starts.append(starts[-1] + length)
    total = starts[-1]
    apart = math.pi * reach                                   # half a turn round the tightest circle the shape allows
    for i in range(count):
        for j in range(i + 2, count):
            along = starts[j] - starts[i + 1]
            if closed:
                along = min(along, total - (starts[j + 1] - starts[i]))
            if along < apart:
                continue
            gap = _segment_gap(path[i], path[(i + 1) % n], path[j], path[(j + 1) % n])
            if gap < 2 * reach:
                raise ValueError(f"sweep(): the path comes back within {gap:.1f} mm of itself, between point {i} "
                                 f"{_place(path[i])} and point {j} {_place(path[j])}, and the shape reaches "
                                 f"{reach:g} mm from its middle, so the solid would cross itself there. Move the "
                                 "path's parts further apart, or make the shape smaller")
