"""Blend: one outline turning into another as it rises, a square foot becoming a round rim (FS-S-036, card SOL-7
split 3, "blend between profiles"; a loft, in CAD words).

Each outline is laid flat at its height, and each point of one is joined by a straight line to its partner on the
next. Partners are found by going round each outline the same way (anticlockwise, seen from above), starting where
it crosses the line going right from its middle (+x), and matching points that are the same share of the way
round: the same angle round the middle, when every outline goes round its middle without turning back (a square,
a star, a flower); else the same share of the length round. Every corner of every outline is kept: each outline
gets a point at the share where any outline has a corner. So a square blends into a circle with its corners at 45
degrees, and a flower's petals stay square to a circle's, as the eye expects.

The sides' triangles are made here, in plain Python (D-224: manifold3d only in _engine, numpy only in _raster).
_engine adds the bottom and top, which manifold3d triangulates. Two outlines whose straight joins would cross each
other (a shape and its mirror image, a star turned by half a point) would make a solid that crosses itself, which
manifold3d does not notice; blend() checks slices between each pair of outlines and says so plainly.
"""
from __future__ import annotations

import math

from . import _model as m

SLICES = 8              # slices checked between each pair of outlines


def _area(poly) -> float:
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1])) / 2


def _middle(poly):
    """The outline's centre of area."""
    a = _area(poly)
    cx = sum((x0 + x1) * (x0 * y1 - x1 * y0) for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    cy = sum((y0 + y1) * (x0 * y1 - x1 * y0) for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    return cx / (6 * a), cy / (6 * a)


def _from_right(poly):
    """The outline, anticlockwise, starting where it crosses the line going right (+x) from its middle; the
    furthest crossing if there are several."""
    if _area(poly) < 0:
        poly = poly[::-1]
    cx, cy = _middle(poly)
    best = None
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 - cy) * (y1 - cy) > 0 or y0 == y1:
            continue
        t = (cy - y0) / (y1 - y0)
        if not 0 <= t <= 1:
            continue
        x = x0 + t * (x1 - x0)
        if x >= cx and (best is None or x > best[0]):
            best = (x, i, t)
    if best is None:                                        # cannot happen for an outline round its centre of area
        return list(poly)
    x, i, t = best
    if t > 1 - 1e-9:                                        # a hair from the next corner: that corner
        i, t = (i + 1) % n, 0.0
    if t < 1e-9:                                            # the crossing is a corner: start there
        return list(poly[i:]) + list(poly[:i])
    return [(x, cy)] + list(poly[i + 1:]) + list(poly[:i + 1])


def _round_shares(poly, centre):
    """How far round its middle each point is, as a share of a full turn, if the outline goes round its middle
    without ever turning back (each line out from the middle meets it once); else None."""
    cx, cy = centre
    shares, last, turned = [0.0], math.atan2(poly[0][1] - cy, poly[0][0] - cx), 0.0
    for x, y in poly[1:] + poly[:1]:
        a = math.atan2(y - cy, x - cx)
        step = (a - last + math.pi) % (2 * math.pi) - math.pi
        if step <= 1e-12:
            return None
        turned += step
        last = a
        shares.append(turned / (2 * math.pi))
    if abs(turned - 2 * math.pi) > 1e-6:
        return None
    return shares[:-1]


def _length_shares(poly):
    """How far along the outline each point is, as a share of the whole way round (0 for the first)."""
    lengths = [math.dist(a, b) for a, b in zip(poly, poly[1:] + poly[:1])]
    total = sum(lengths)
    shares, gone = [], 0.0
    for length in lengths:
        shares.append(gone / total)
        gone += length
    return shares


def _at(poly, shares, share, centre=None):
    """The point the given share of the way round the outline: by angle round *centre* if given, else by length."""
    n = len(poly)
    for i in range(n):
        start, end = shares[i], shares[i + 1] if i + 1 < n else 1.0
        if start <= share <= end:
            (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
            if end <= start or share == start:
                return poly[i]
            if centre is None:
                t = (share - start) / (end - start)
            else:                                           # where the line out from the middle at this angle meets
                a = 2 * math.pi * share
                dx, dy = math.cos(a), math.sin(a)
                cx, cy = centre
                t = (dx * (cy - y0) - dy * (cx - x0)) / (dx * (y1 - y0) - dy * (x1 - x0))
            return (x0 + t * (x1 - x0), y0 + t * (y1 - y0))
    return poly[0]


def rings(outlines):
    """Each outline as the same number of points, partners at the same index: matched by angle round each one's
    middle if every outline goes round its middle without turning back, else by length round each outline."""
    started = [_from_right(list(p)) for p in outlines]
    middles = [_middle(p) for p in started]
    by_angle = [_round_shares(p, c) for p, c in zip(started, middles)]
    if all(by_angle):
        shares, centres = by_angle, middles
    else:
        shares, centres = [_length_shares(p) for p in started], [None] * len(started)
    every = sorted({round(s, 9) for each in shares for s in each})
    merged = []
    for s in every:                                         # two shares closer than a hair are one point
        if not merged or s - merged[-1] > 1e-6:
            merged.append(s)
    return [[_at(p, sh, s, c) for s in merged] for p, sh, c in zip(started, shares, centres)]


def _crossing(poly):
    """Two edges of the outline that cross, as their indices, or None. Edges that share a point do not count."""
    n = len(poly)
    edges = [(poly[i], poly[(i + 1) % n]) for i in range(n)]

    def side(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    for i in range(n):
        a, b = edges[i]
        lo_x, hi_x, lo_y, hi_y = min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            c, d = edges[j]
            if max(c[0], d[0]) < lo_x or min(c[0], d[0]) > hi_x or max(c[1], d[1]) < lo_y or min(c[1], d[1]) > hi_y:
                continue
            if side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0:
                return i, j
    return None


def check(outlines, heights) -> None:
    """A plain error if an outline crosses itself, or if the straight joins between two outlines would cross."""
    for k, poly in enumerate(outlines):
        if _crossing(list(poly)):
            raise ValueError(f"blend(): outline {k} crosses itself, so it has no clear inside. Draw it so its edge "
                             "never crosses itself")
    laid = rings(outlines)
    for k in range(len(laid) - 1):
        low, high = laid[k], laid[k + 1]
        for step in range(1, SLICES):
            t = step / SLICES
            between = [(a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])) for a, b in zip(low, high)]
            if _area(between) <= 0 or _crossing(between):
                z = heights[k] + t * (heights[k + 1] - heights[k])
                raise ValueError(f"blend(): going from outline {k} to outline {k + 1}, the sides would cross each "
                                 f"other (at {z:g} mm up), so the solid would cross itself. Outlines that blend "
                                 "well are alike in how they go round: start them both on the right and draw "
                                 "them the same way, or add an outline in between")


def sides(node):
    """The blend's points (mm) and its sides' triangles; the bottom and top are _engine's to add."""
    laid = rings(node.outlines)
    k = len(laid[0])
    points = [(x, y, z) for ring, z in zip(laid, node.heights) for x, y in ring]
    triangles = []
    for i in range(len(laid) - 1):
        a, b = i * k, (i + 1) * k
        for j in range(k):
            j2 = (j + 1) % k
            triangles.append((a + j, a + j2, b + j2))
            triangles.append((a + j, b + j2, b + j))
    return points, triangles, laid
