"""The solid library's picture renderer: a depth-buffered rasteriser in numpy (S-455 spike, ADR-009).

``solid.draw()`` paints triangles onto the canvas far-to-near, which is fast enough to turn with the mouse but cannot
cast shadows and sorts some shapes wrongly. This module makes a finished picture instead: every pixel keeps the
nearest surface (a *depth buffer*), each surface is lit by a sun that casts shadows (a *shadow map*: the same
rasterising, seen from the sun), corners are smoothed unless they are sharp (a *crease angle*), and outlines are
found where depth or direction jumps between neighbouring pixels. Each pixel is worked out ``ss`` x ``ss`` times
and averaged, so edges are smooth (*supersampling*).

numpy is the only thing it needs, and numpy comes with manifold3d. Nothing here imports the core; ``__init__``
turns the bytes this returns into a Picture.
"""
from __future__ import annotations

import math

import numpy as np

_CHUNK = 6_000_000                 # pixel tests in one numpy step: bounds memory to a few hundred MB at worst


# -- geometry helpers ---------------------------------------------------------------------------------------------

def face_normals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    area2 = np.linalg.norm(n, axis=1)
    return n / np.maximum(area2, 1e-30)[:, None], area2


def corner_normals(V, F, crease_degrees=35.0):
    """A normal for each corner of each triangle: the area-weighted mean of the triangles that share the corner's
    point and turn less than *crease_degrees* from this one. Round things look round; a box keeps its edges."""
    fn, area2 = face_normals(V, F)
    weighted = fn * area2[:, None]
    corners_vertex = F.reshape(-1)                         # corner c = 3*f + k
    corners_face = np.repeat(np.arange(len(F)), 3)
    order = np.argsort(corners_vertex, kind="stable")
    sorted_vertex = corners_vertex[order]
    starts = np.flatnonzero(np.r_[True, sorted_vertex[1:] != sorted_vertex[:-1]])
    sizes = np.diff(np.r_[starts, len(order)])
    group_start = np.repeat(starts, sizes)                 # for each sorted corner, where its point's group starts
    group_size = np.repeat(sizes, sizes)
    # every pair (corner, other corner at the same point): sum of size**2 pairs, about 36 per point on a mesh
    me = np.repeat(np.arange(len(order)), group_size)
    offsets = np.arange(len(me)) - np.repeat(np.cumsum(group_size) - group_size, group_size)
    other = np.repeat(group_start, group_size) + offsets
    f_me, f_other = corners_face[order[me]], corners_face[order[other]]
    keep = np.einsum("ij,ij->i", fn[f_me], fn[f_other]) >= math.cos(math.radians(crease_degrees))
    out = np.zeros((len(order), 3))
    np.add.at(out, me[keep], weighted[f_other[keep]])
    normals = np.empty_like(out)
    normals[order] = out
    length = np.linalg.norm(normals, axis=1)
    bad = length < 1e-12
    normals[bad] = fn[corners_face[bad]]
    length[bad] = 1.0
    return (normals / length[:, None]).reshape(-1, 3, 3), fn


def _basis(turn, tilt):
    """Rows: right, up and the viewing direction (into the scene), in world coordinates (z up)."""
    a, t = math.radians(turn), math.radians(tilt)
    ca, sa, ct, st = math.cos(a), math.sin(a), math.cos(t), math.sin(t)
    rz = np.array([[ca, -sa, 0.0], [sa, ca, 0.0], [0.0, 0.0, 1.0]])
    look = np.array([[1.0, 0.0, 0.0], [0.0, st, ct], [0.0, ct, -st]])
    return look @ rz


def _light_basis(towards_sun):
    d = -np.asarray(towards_sun, float)
    d /= np.linalg.norm(d)
    helper = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(helper, d)
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    return np.stack([u, v, d])


# -- the rasteriser -----------------------------------------------------------------------------------------------

def rasterise(X, Y, Z, W, F, width, height, cull=True):
    """Fill triangles into a width x height grid of pixel centres.

    X, Y: each point's position in pixels (y down). Z: its depth (bigger is farther). W: 1 / its perspective
    divisor (all ones for no perspective), so that depth and corners interpolate correctly. With *cull*, triangles
    whose corners run clockwise on screen (seen from behind) are skipped.

    Returns per pixel: the triangle drawn there (-1 for none), its depth, and the weights of its second and third
    corners (the first's is 1 minus both).
    """
    face = np.full(width * height, -1, np.int64)
    depth = np.full(width * height, np.inf)
    wb = np.zeros(width * height)
    wc = np.zeros(width * height)
    x0, y0 = X[F[:, 0]], Y[F[:, 0]]
    ex1, ey1 = X[F[:, 1]] - x0, Y[F[:, 1]] - y0
    ex2, ey2 = X[F[:, 2]] - x0, Y[F[:, 2]] - y0
    area = ex1 * ey2 - ey1 * ex2
    use = np.abs(area) > 1e-12
    if cull:
        use &= area < 0                                      # counter-clockwise from outside, with y down
    ys = Y[F]
    lo_y = np.clip(np.ceil(ys.min(1) - 0.5), 0, height).astype(np.int64)
    hi_y = np.clip(np.floor(ys.max(1) - 0.5), -1, height - 1).astype(np.int64)
    bh = hi_y - lo_y + 1
    use &= bh > 0
    faces = np.flatnonzero(use)
    # one row of pixels at a time (a *scanline*): only the pixels between the triangle's edges are tested, so long
    # thin triangles cost what they cover, not their whole bounding box
    row_face = np.repeat(faces, bh[faces])
    row_y = lo_y[row_face] + (np.arange(len(row_face)) - np.repeat(np.cumsum(bh[faces]) - bh[faces], bh[faces]))
    yc = row_y + 0.5
    left = np.full(len(row_face), np.inf)
    right = np.full(len(row_face), -np.inf)
    for i, j in ((0, 1), (1, 2), (2, 0)):
        xa, ya = X[F[row_face, i]], Y[F[row_face, i]]
        xb, yb = X[F[row_face, j]], Y[F[row_face, j]]
        crosses = ((ya <= yc) & (yc <= yb)) | ((yb <= yc) & (yc <= ya))
        flat = ya == yb
        x = xa + (yc - ya) * (xb - xa) / np.where(flat, 1.0, yb - ya)
        x_lo = np.where(flat, np.minimum(xa, xb), x)
        x_hi = np.where(flat, np.maximum(xa, xb), x)
        left = np.where(crosses, np.minimum(left, x_lo), left)
        right = np.where(crosses, np.maximum(right, x_hi), right)
    lo_x = np.clip(np.ceil(left - 0.5), 0, width).astype(np.int64)
    hi_x = np.clip(np.floor(right - 0.5), -1, width - 1).astype(np.int64)
    counts = np.where(np.isfinite(left), np.maximum(hi_x - lo_x + 1, 0), 0)
    keep = counts > 0
    row_face, row_y, lo_x, counts = row_face[keep], row_y[keep], lo_x[keep], counts[keep]
    ends = np.cumsum(counts)
    start = 0
    while start < len(row_face):
        stop = int(np.searchsorted(ends, (ends[start - 1] if start else 0) + _CHUNK, side="right"))
        stop = max(stop, start + 1)
        cs = counts[start:stop]
        rf = np.repeat(np.arange(start, stop), cs)
        f = row_face[rf]
        px = lo_x[rf] + (np.arange(cs.sum()) - np.repeat(np.cumsum(cs) - cs, cs))
        py = row_y[rf]
        dx, dy = px + 0.5 - x0[f], py + 0.5 - y0[f]
        inv = 1.0 / area[f]
        b = np.clip((dx * ey2[f] - dy * ex2[f]) * inv, 0, 1)   # screen-space weights of corners 1 and 2
        c = np.clip((ex1[f] * dy - ey1[f] * dx) * inv, 0, 1)
        a = np.clip(1.0 - b - c, 0, 1)
        wa, wbv, wcv = a * W[F[f, 0]], b * W[F[f, 1]], c * W[F[f, 2]]   # perspective-correct weights
        total = wa + wbv + wcv
        wbv, wcv = wbv / total, wcv / total
        d = Z[F[f, 0]] * (1 - wbv - wcv) + Z[F[f, 1]] * wbv + Z[F[f, 2]] * wcv
        idx = py * width + px
        np.minimum.at(depth, idx, d)                         # the nearest depth at each pixel ...
        win = d == depth[idx]                                # ... and the samples that made it
        idx = idx[win]
        face[idx], wb[idx], wc[idx] = f[win], wbv[win], wcv[win]
        start = stop
    shape = (height, width)
    return face.reshape(shape), depth.reshape(shape), wb.reshape(shape), wc.reshape(shape)


# -- the quick preview --------------------------------------------------------------------------------------------

PREVIEW_LIGHT = np.array([-0.45, 0.6, -0.66])           # toward the light, in (right, up, depth): up, left, in front
PREVIEW_LEVELS = 48                                     # shades a preview can use


def preview(V, F, centre, scale, x, y, turn, tilt, part=None):
    """The quick preview's triangles, ready to paint far to near (the *painter's algorithm*).

    Returns runs of (part, shade, triangles): consecutive triangles in painting order that belong to one part (the
    number in *part*, one per triangle; all 0 if None) and have the same shade, each triangle three (x, y) canvas
    points. A shade is rounded to one of PREVIEW_LEVELS steps, so a run can be painted as one path with one colour:
    the same picture as painting its triangles one by one, with far fewer calls.

    The limit of painting far to near: each triangle is sorted by its middle, so where two triangles overlap in
    depth (parts that pass through each other, or long thin triangles side by side) the nearer may be painted
    first and hidden. render() uses a depth buffer and has no such limit.
    """
    if part is None:
        part = np.zeros(len(F), dtype=np.int64)
    M = _basis(turn, tilt)
    view = (V - centre) @ M.T
    fn, _area = face_normals(V, F)
    nv = fn @ M.T
    front = nv[:, 2] < 0                                  # facing the camera
    F, nv, part = F[front], nv[front], np.asarray(part)[front]
    shade = 0.35 + 0.65 * np.clip(nv @ PREVIEW_LIGHT, 0.0, 1.0)
    level = np.round(shade * PREVIEW_LEVELS).astype(np.int64)
    depth = view[F, 2].sum(1)
    order = np.argsort(-depth, kind="stable")             # far first
    F, level, part = F[order], level[order], part[order]
    pts = np.empty((len(F), 3, 2))
    pts[..., 0] = x + view[F, 0] * scale
    pts[..., 1] = y - view[F, 1] * scale
    if not len(F):
        return []
    cuts = np.flatnonzero((np.diff(level) != 0) | (np.diff(part) != 0)) + 1
    starts = np.r_[0, cuts]
    ends = np.r_[cuts, len(F)]
    return [(int(part[a]), level[a] / PREVIEW_LEVELS, pts[a:b].tolist()) for a, b in zip(starts, ends)]


def preview_parts(meshes, centre, scale, x, y, turn, tilt):
    """preview() for several meshes, (points, triangles) each, painted together far to near: part i is meshes[i]."""
    V = np.concatenate([v for v, _ in meshes])
    offsets = np.cumsum([0] + [len(v) for v, _ in meshes])
    F = np.concatenate([np.asarray(f, dtype=np.int64) + o for (_, f), o in zip(meshes, offsets[:-1])])
    part = np.concatenate([np.full(len(f), i, dtype=np.int64) for i, (_, f) in enumerate(meshes)])
    return preview(V, F, np.asarray(centre, dtype=float), scale, x, y, turn, tilt, part)


# -- the picture --------------------------------------------------------------------------------------------------

STYLES = ("shaded", "clay", "lines")
_CLAY = (236, 232, 224)


def render(parts, width, height, turn=-30.0, tilt=30.0, style="shaded", sun=None, shadow=True, edges=None,
           perspective=0.0, background=None, ss=2, crease=35.0):
    """Render *parts*, a list of (points, triangles, (r, g, b)) in mm, to premultiplied BGRA bytes.

    *crease* (degrees) is display only: corners where faces meet at less than it are shaded as one smooth curve,
    so a 64-sided cylinder looks round. The mesh is not changed; its flat faces are what prints (FS-S-003).
    *sun* is (azimuth, altitude) in degrees, azimuth clockwise from +y (north); None puts it behind the viewer's
    left shoulder, wherever the camera turns. *background* is (r, g, b) or None for transparent, where the
    shadow is left as see-through grey. *perspective* is the field of view in degrees; 0 draws without it.
    """
    V = np.concatenate([p[0] for p in parts])
    offsets = np.cumsum([0] + [len(p[0]) for p in parts])
    F = np.concatenate([p[1] + o for p, o in zip(parts, offsets[:-1])])
    base = np.concatenate([np.tile(np.asarray(p[2], float) / 255.0, (len(p[1]), 1)) for p in parts])
    part_of = np.concatenate([np.full(len(p[1]), i) for i, p in enumerate(parts)])
    if style == "clay":
        base[:] = np.asarray(_CLAY) / 255.0
    if style == "lines":
        base[:] = 1.0
    if edges is None:
        edges = style in ("clay", "lines")
    if style == "lines":
        shadow = False

    lo, hi = V.min(0), V.max(0)
    centre = (lo + hi) / 2
    radius = max(float(np.linalg.norm(hi - lo)) / 2, 1e-9)
    big_w, big_h = width * ss, height * ss

    # the camera
    M = _basis(turn, tilt)
    view = (V - centre) @ M.T                               # right, up, depth
    fov = float(perspective)
    if fov > 0:
        distance = radius / math.sin(math.radians(min(fov, 120.0)) / 2) * 1.05
        divisor = view[:, 2] + distance
        sx, sy, W = view[:, 0] / divisor, view[:, 1] / divisor, 1.0 / divisor
    else:
        distance = 0.0
        sx, sy, W = view[:, 0], view[:, 1], np.ones(len(V))
    margin = 0.07
    span_x, span_y = max(np.ptp(sx), 1e-9), max(np.ptp(sy), 1e-9)
    scale = min(big_w * (1 - 2 * margin) / span_x, big_h * (1 - 2 * margin) / span_y)
    mid_x, mid_y = (sx.max() + sx.min()) / 2, (sy.max() + sy.min()) / 2
    X = big_w / 2 + (sx - mid_x) * scale
    Y = big_h / 2 - (sy - mid_y) * scale
    face, depth, wb, wc = rasterise(X, Y, view[:, 2], W, F, big_w, big_h, cull=True)

    covered = face >= 0
    f = face[covered]
    b, c = wb[covered][:, None], wc[covered][:, None]
    a = 1.0 - b - c
    cn, fn = corner_normals(V, F, crease)
    n = cn[f, 0] * a + cn[f, 1] * b + cn[f, 2] * c
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    pos = V[F[f, 0]] * a + V[F[f, 1]] * b + V[F[f, 2]] * c

    # the sun: toward it, in world coordinates
    if sun is None:
        back = -M[2].copy()                                 # from the scene toward the viewer
        back[2] = 0.0
        if np.linalg.norm(back) < 1e-9:
            back = -M[1].copy()
            back[2] = 0.0
        back /= np.linalg.norm(back)
        turn_by = math.radians(-40.0)                       # round to the viewer's left
        h = np.array([back[0] * math.cos(turn_by) - back[1] * math.sin(turn_by),
                      back[0] * math.sin(turn_by) + back[1] * math.cos(turn_by), 0.0])
        alt = math.radians(45.0)
        L = h * math.cos(alt) + np.array([0.0, 0.0, math.sin(alt)])
    else:
        az, alt = math.radians(float(sun[0])), math.radians(float(sun[1]))
        L = np.array([math.sin(az) * math.cos(alt), math.cos(az) * math.cos(alt), math.sin(alt)])
    L /= np.linalg.norm(L)

    # the shadow map: the same rasteriser, looking from the sun, keeping only depth
    lit = np.ones(len(f))
    ground_valid = shadow and tilt > 0 and L[2] > 0.02
    if shadow and L[2] > -0.2:
        LB = _light_basis(L)
        lv = (V - centre) @ LB.T
        size = 1024
        # fit the map round the solid and round its shadow on the floor, so no shadow is cut off
        on_floor = V - L[None, :] * ((V[:, 2] - lo[2]) / max(L[2], 0.02))[:, None]
        fit = np.concatenate([lv, (on_floor - centre) @ LB.T]) if ground_valid else lv
        lspan = max(np.ptp(fit[:, 0]), np.ptp(fit[:, 1]), 1e-9)
        lscale = size * 0.98 / lspan
        lmid = (fit[:, :2].max(0) + fit[:, :2].min(0)) / 2
        LX = size / 2 + (lv[:, 0] - lmid[0]) * lscale
        LY = size / 2 - (lv[:, 1] - lmid[1]) * lscale
        _sf, sdepth, _b, _c = rasterise(LX, LY, lv[:, 2], np.ones(len(V)), F, size, size, cull=False)
        bias = radius * 0.004 + 1.5 / lscale

        def shadowed(points, normals=None):
            q = points - centre
            if normals is not None:
                q = q + normals * (2.0 / lscale)              # step off the surface: no speckles ("acne")
            ql = q @ LB.T
            qx = size / 2 + (ql[:, 0] - lmid[0]) * lscale - 0.5
            qy = size / 2 - (ql[:, 1] - lmid[1]) * lscale - 0.5
            total = np.zeros(len(q))
            taps = [(-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
            for ox, oy in taps:                              # nine looks, averaged: a soft edge
                ix = np.round(qx + ox).astype(np.int64)
                iy = np.round(qy + oy).astype(np.int64)
                inside = (ix >= 0) & (ix < size) & (iy >= 0) & (iy < size)
                blocked = np.zeros(len(q), bool)
                blocked[inside] = sdepth[iy[inside], ix[inside]] < ql[inside, 2] - bias
                total += blocked
            return total / len(taps)

        lit = 1.0 - shadowed(pos, n)
    else:
        shadowed = None

    # shading the surface
    toward_eye = -M[2] if fov <= 0 else None
    if toward_eye is None:
        eye = centre + M.T @ np.array([0.0, 0.0, -distance])
        E = eye - pos
        E /= np.linalg.norm(E, axis=1)[:, None]
    else:
        E = np.broadcast_to(toward_eye, n.shape)
    ndl = np.clip(n @ L, 0.0, 1.0)
    if style == "lines":
        light = np.ones(len(f))
        spec = np.zeros(len(f))
    else:
        sky = 0.30 + 0.10 * n[:, 2]                         # more light from above than below
        fill_dir = np.array([-L[0], -L[1], 0.35])          # a weak second light, opposite the sun
        fill_dir /= np.linalg.norm(fill_dir)
        fill = (0.18 if style == "shaded" else 0.28) * np.clip(n @ fill_dir, 0.0, 1.0)
        light = sky + fill + 0.68 * ndl * lit
        H = E + L
        H /= np.maximum(np.linalg.norm(H, axis=1), 1e-12)[:, None]
        shine = 0.22 if style == "shaded" else 0.06
        spec = shine * np.clip(np.einsum("ij,ij->i", n, H), 0, 1) ** 48 * lit * (ndl > 0)
    rgb = np.zeros((big_h, big_w, 3))
    alpha = np.zeros((big_h, big_w))
    rgb[covered] = np.clip(base[f] * light[:, None] + spec[:, None], 0, 1)
    alpha[covered] = 1.0

    # the ground: an endless floor under the lowest point, showing only the shadow
    if ground_valid and shadowed is not None:
        empty = ~covered
        gy, gx = np.nonzero(empty)
        vx = (gx + 0.5 - big_w / 2) / scale + mid_x
        vy = -(gy + 0.5 - big_h / 2) / scale + mid_y
        if fov > 0:
            origin = np.broadcast_to(centre + M.T @ np.array([0.0, 0.0, -distance]), (len(gx), 3))
            direction = np.stack([vx, vy, np.ones_like(vx)], 1) @ M
        else:
            origin = centre + np.stack([vx, vy, np.full_like(vx, -radius * 20)], 1) @ M
            direction = np.broadcast_to(M[2], (len(gx), 3))
        dz = direction[:, 2]
        ok = dz < -1e-9
        t = np.where(ok, (lo[2] - origin[:, 2]) / np.where(ok, dz, -1), -1)
        ok &= t > 0
        hit = origin[ok] + direction[ok] * t[ok][:, None]
        dark = shadowed(hit) * 0.42
        fade = np.clip(1.6 - np.linalg.norm(hit[:, :2] - centre[:2], axis=1) / (radius * 2.2), 0, 1)
        dark *= fade
        alpha[gy[ok], gx[ok]] = dark
        rgb[gy[ok], gx[ok]] = 0.0

    # outlines: where coverage, depth or direction jumps between neighbouring pixels
    if edges:
        line = np.zeros((big_h, big_w), bool)
        fnorm = np.zeros((big_h, big_w, 3))
        fnorm[covered] = fn[f]
        part = np.full((big_h, big_w), -1)
        part[covered] = part_of[f]
        jump = radius * 0.03
        crease_cos = math.cos(math.radians(crease))
        for axis in (0, 1):
            s0 = [slice(None), slice(None)]
            s1 = [slice(None), slice(None)]
            s0[axis], s1[axis] = slice(None, -1), slice(1, None)
            s0, s1 = tuple(s0), tuple(s1)
            c0, c1 = covered[s0], covered[s1]
            both = c0 & c1
            d0, d1 = np.where(covered[s0], depth[s0], 0), np.where(covered[s1], depth[s1], 0)
            k = (c0 != c1)
            k |= both & (np.abs(d0 - d1) > jump)
            k |= both & (np.einsum("ijk,ijk->ij", fnorm[s0], fnorm[s1]) < crease_cos)
            k |= both & (part[s0] != part[s1])
            line[s0] |= k & c0
            line[s1] |= k & c1
        ink = np.array([0.16, 0.16, 0.18]) if style != "shaded" else None
        if ink is None:
            rgb[line] *= 0.35
        else:
            rgb[line] = ink
        alpha[line] = 1.0

    # one picture pixel from each ss x ss block
    rgb = rgb.reshape(height, ss, width, ss, 3).mean((1, 3))     # colour is already multiplied by alpha
    alpha = alpha.reshape(height, ss, width, ss).mean((1, 3))
    if background is not None:
        bg = np.asarray(background[:3], float) / 255.0
        rgb = rgb + bg * (1 - alpha)[..., None]
        alpha = np.ones_like(alpha)
    out = np.empty((height, width, 4), np.uint8)
    out[..., 0] = np.round(rgb[..., 2] * 255)
    out[..., 1] = np.round(rgb[..., 1] * 255)
    out[..., 2] = np.round(rgb[..., 0] * 255)
    out[..., 3] = np.round(alpha * 255)
    return out.tobytes()


# -- a height map's mesh (FS-S-017) -------------------------------------------------------------------------------

def mesh_arrays(points, triangles):
    """Points and triangles made in plain Python (a sweep's) as the float32 and uint32 arrays manifold3d's Mesh
    takes: numpy is used here, not in _engine or _sweep (D-224)."""
    return np.asarray(points, dtype=np.float32), np.asarray(triangles, dtype=np.uint32)


def height_map_mesh(thickness, cell: float):
    """A closed mesh for a plate whose thickness (mm) is given on a grid of points *cell* mm apart: a top surface
    through the points, a flat bottom on the bed and four upright sides. Row 0 is at the back (largest y), so a
    picture's rows, top first, read as the picture does seen from above. Returns float32 points and uint32
    triangles, each facing out, as manifold3d's Mesh takes them; numpy builds them here, not in _engine."""
    T = np.asarray(thickness, dtype=np.float64)
    R, C = T.shape
    ys, xs = np.meshgrid((R - 1 - np.arange(R)) * cell, np.arange(C) * cell, indexing="ij")
    top = np.stack([xs, ys, T], axis=-1).reshape(-1, 3)
    bottom = np.stack([xs, ys, np.zeros_like(T)], axis=-1).reshape(-1, 3)
    points = np.concatenate([top, bottom]).astype(np.float32)
    n = R * C

    idx = np.arange(n).reshape(R, C)
    p00, p01, p10, p11 = idx[:-1, :-1], idx[:-1, 1:], idx[1:, :-1], idx[1:, 1:]   # p10 is in front of p00
    up = np.concatenate([np.stack([p10, p11, p01], -1).reshape(-1, 3),
                         np.stack([p10, p01, p00], -1).reshape(-1, 3)])           # anticlockwise seen from above
    down = up[:, ::-1] + n

    # the edge all the way round, anticlockwise seen from above: front, right side, back, left side
    ring = np.concatenate([idx[R - 1, :], idx[R - 2::-1, C - 1], idx[0, C - 2::-1], idx[1:R - 1, 0]])
    a, b = ring, np.roll(ring, -1)
    sides = np.concatenate([np.stack([a + n, b + n, b], -1), np.stack([a + n, b, a], -1)])
    triangles = np.concatenate([up, down, sides]).astype(np.uint32)
    return points, triangles


# -- a mesh from a .glb file (_glb.py) ----------------------------------------------------------------------------

_GLTF_NUMBERS = {5121: "<u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}


def _gltf_rows(gltf, binary, index: int, wide: int):
    """One glTF accessor (a run of numbers in the file) as an array, *wide* numbers a row."""
    acc = gltf["accessors"][index]
    if "sparse" in acc or "bufferView" not in acc or acc["componentType"] not in _GLTF_NUMBERS:
        raise ValueError("solid.load(): this .glb stores its mesh in a way that cannot be read here. Export it again "
                         "with the exporter's usual settings")
    view = gltf["bufferViews"][acc["bufferView"]]
    kind = np.dtype(_GLTF_NUMBERS[acc["componentType"]])
    at = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    step = view.get("byteStride") or kind.itemsize * wide
    if at + step * (acc["count"] - 1) + kind.itemsize * wide > len(binary):
        raise ValueError("solid.load(): the .glb file ends too early, so part of it is missing")
    return np.ndarray((acc["count"], wide), kind, binary, at, (step, kind.itemsize))


def gltf_mesh(gltf, binary, mesh):
    """A glTF mesh's points (mm, z-up) and triangles. A file repeats a point for every face that shades it its own
    way; here each point is kept once, so that the surface is closed again."""
    points, triangles, count = [np.zeros((0, 3))], [np.zeros((0, 3), dtype=np.int64)], 0
    for part in mesh["primitives"]:
        if part.get("mode", 4) != 4:                          # loose points and lines have no surface
            continue
        p = _gltf_rows(gltf, binary, part["attributes"]["POSITION"], 3)
        if "indices" in part:
            t = _gltf_rows(gltf, binary, part["indices"], 1).reshape(-1, 3).astype(np.int64)
        else:
            t = np.arange(len(p)).reshape(-1, 3)
        points.append(p)
        triangles.append(t + count)
        count += len(p)
    p = np.concatenate(points)[:, [0, 2, 1]].astype(np.float64) * 1000.0
    p[:, 1] *= -1
    return weld(p, np.concatenate(triangles))


def weld(points, triangles):
    """The same mesh with each point once and no triangle that has shrunk to a line."""
    p, back = np.unique(points + 0.0, axis=0, return_inverse=True)
    t = back.reshape(-1)[triangles]
    keep = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])
    return p, t[keep]


def bent(points, triangles, matrix):
    """Points taken through a 3 x 3 matrix; a mirror also turns the triangles, so that they still face out."""
    a = np.asarray(matrix, dtype=np.float64)
    return points @ a.T, (triangles[:, ::-1] if np.linalg.det(a) < 0 else triangles)


def rounded(points, triangles, step: float):
    """The mesh with points nearer than about *step* mm made one: a last try at closing hairline gaps."""
    return weld(np.round(points / step) * step, triangles)


def open_edges(triangles) -> int:
    """How many edges do not have exactly two triangles: 0 for a closed surface."""
    e = np.sort(np.concatenate([triangles[:, [0, 1]], triangles[:, [1, 2]], triangles[:, [2, 0]]]), axis=1)
    return int((np.unique(e, axis=0, return_counts=True)[1] != 2).sum())


def same_points(a, b, within: float) -> bool:
    """True when two meshes have the same points, in any order, to *within* mm."""
    if len(a) != len(b):
        return False
    a, b = (p[np.lexsort(np.round(p / (4 * within)).T)] for p in (np.asarray(a), np.asarray(b)))
    if np.abs(a - b).max(initial=0.0) <= within:
        return True
    # the rounding can put near-equal points in another order: then ask for each point's nearest, in blocks
    for k in range(0, len(a), 256):
        gap = np.abs(a[k:k + 256, None] - b[None]).max(axis=2)
        if gap.min(axis=1).max() > within:
            return False
    return True
