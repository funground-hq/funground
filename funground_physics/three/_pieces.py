"""Convex pieces for dented solids (DD-003, ADR-0025).

MuJoCo collides a mesh as its convex hull, so a cup collides as if it were full. `box_pieces` splits a closed mesh
into boxes that fill it: the cells of a voxel grid whose centres are inside the solid, merged greedily into as
few axis-aligned boxes as it can. numpy only, deterministic, milliseconds; the same on the desktop and in Pyodide.

    box_pieces(mesh, detail=24, most=64) -> [(centre, size), ...]     in the mesh's own coordinates
    convex_pieces(mesh, method="voxels" | "coacd") -> [Mesh, ...]     to look at, save, or pass to world.mesh
"""
from __future__ import annotations

import math

import numpy as np

from ._mesh import Mesh, unit_box

_NUDGE = np.array([1.2345e-4, 2.3456e-4])     # in cells: keeps every ray off the mesh's edges and vertices
_cache: dict[tuple, list] = {}


def inside_cells(mesh: Mesh, detail: int) -> tuple[np.ndarray, np.ndarray, float]:
    """Which cells of a grid over the mesh are inside it: (inside[nx, ny, nz], origin, cell size).

    A ray goes up through each column of cells and the heights where it crosses the surface are counted: a cell
    is inside when an odd number of crossings lie below its centre. The mesh must be closed (watertight).
    """
    lo, hi = mesh.bounds()
    cell = float((hi - lo).max()) / detail
    if cell <= 0:
        raise ValueError("the mesh is flat: it has no inside")
    counts = np.maximum(np.ceil((hi - lo) / cell - 1e-9).astype(int), 1)
    origin = lo - (counts * cell - (hi - lo)) / 2            # centre the grid on the mesh
    nx, ny, nz = counts
    xs = origin[0] + (np.arange(nx) + 0.5 + _NUDGE[0]) * cell
    ys = origin[1] + (np.arange(ny) + 0.5 + _NUDGE[1]) * cell
    zs = origin[2] + (np.arange(nz) + 0.5) * cell

    tri = mesh.vertices[mesh.triangles]                      # m x 3 corners x 3
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    parity = np.zeros((nx, ny, nz + 1), dtype=np.int32)
    for t0 in range(0, len(tri), 2048):                      # in chunks, to bound the memory
        A, B, C = a[t0:t0 + 2048], b[t0:t0 + 2048], c[t0:t0 + 2048]
        # only the columns under each triangle's shadow on the floor
        i0 = np.clip(np.floor((np.minimum(np.minimum(A[:, 0], B[:, 0]), C[:, 0]) - xs[0]) / cell), 0, nx - 1).astype(int)
        i1 = np.clip(np.ceil((np.maximum(np.maximum(A[:, 0], B[:, 0]), C[:, 0]) - xs[0]) / cell), 0, nx - 1).astype(int)
        j0 = np.clip(np.floor((np.minimum(np.minimum(A[:, 1], B[:, 1]), C[:, 1]) - ys[0]) / cell), 0, ny - 1).astype(int)
        j1 = np.clip(np.ceil((np.maximum(np.maximum(A[:, 1], B[:, 1]), C[:, 1]) - ys[0]) / cell), 0, ny - 1).astype(int)
        for k in range(len(A)):
            ii, jj = np.meshgrid(np.arange(i0[k], i1[k] + 1), np.arange(j0[k], j1[k] + 1), indexing="ij")
            px, py = xs[ii].ravel(), ys[jj].ravel()
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = A[k], B[k], C[k]
            det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(det) < 1e-18:                             # a wall seen edge-on: the ray cannot cross it
                continue
            u = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
            v = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
            w = 1 - u - v
            hit = (u >= 0) & (v >= 0) & (w >= 0)
            if not hit.any():
                continue
            z = u[hit] * az + v[hit] * bz + w[hit] * cz
            above = np.searchsorted(zs, z)                   # the cells whose centres are above this crossing
            np.add.at(parity, (ii.ravel()[hit], jj.ravel()[hit], above), 1)
    inside = (np.cumsum(parity, axis=2)[:, :, :nz] % 2) == 1
    return inside, origin, cell


def merge_boxes(inside: np.ndarray) -> list[tuple[tuple[int, int, int], tuple[int, int, int]]]:
    """Greedy, in a fixed order: grow each first unused inside cell along x, then y, then z. (start, end) pairs,
    end exclusive."""
    free = inside.copy()
    nx, ny, nz = free.shape
    boxes = []
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                if not free[i, j, k]:
                    continue
                i1 = i + 1
                while i1 < nx and free[i1, j, k]:
                    i1 += 1
                j1 = j + 1
                while j1 < ny and free[i:i1, j1, k].all():
                    j1 += 1
                k1 = k + 1
                while k1 < nz and free[i:i1, j:j1, k1].all():
                    k1 += 1
                free[i:i1, j:j1, k:k1] = False
                boxes.append(((i, j, k), (i1, j1, k1)))
    return boxes


def box_pieces(mesh: Mesh, detail: int = 24, most: int = 64) -> list[tuple[np.ndarray, np.ndarray]]:
    """Boxes that fill a closed mesh: [(centre, size)], at most `most` of them. With more, `detail` is lowered by a
    quarter until they fit. Cached by the mesh's content."""
    key = (mesh.key, detail, most)
    if key in _cache:
        return _cache[key]
    d = max(int(detail), 1)
    while True:
        inside, origin, cell = inside_cells(mesh, d)
        boxes = merge_boxes(inside)
        if len(boxes) <= most or d <= 2:
            break
        d = max(2, math.floor(d * 0.75))
    if not boxes:
        raise ValueError("no cell of the grid is inside this mesh: is it closed? (or raise detail)")
    pieces = [(origin + (np.array(s) + np.array(e)) / 2 * cell, (np.array(e) - np.array(s)) * cell)
              for s, e in boxes[:most]]
    _cache[key] = pieces
    return pieces


def convex_pieces(mesh, method: str = "voxels", *, detail: int = 24, most: int = 64, threshold: float = 0.05,
                  seed: int = 0) -> list[Mesh]:
    """Convex pieces that together make the solid, as Meshes (from a Mesh, a Manifold or (vertices, triangles)).

    method="voxels": the built-in split, boxes (see box_pieces). method="coacd": CoACD, if installed (pip install
    coacd): closer-fitting pieces, but seconds to make and not available in the browser; save them and pass them
    to world.mesh(..., collide=pieces) so every platform uses the same ones.
    """
    if not isinstance(mesh, Mesh):
        mesh = Mesh(*mesh) if isinstance(mesh, tuple) else Mesh.from_manifold(mesh)
    if method == "voxels":
        box = unit_box()
        return [Mesh(box.vertices * (size / 2) + centre, box.triangles) for centre, size in box_pieces(mesh, detail, most)]
    if method == "coacd":
        import coacd
        coacd.set_log_level("error")
        parts = coacd.run_coacd(coacd.Mesh(mesh.vertices, mesh.triangles), threshold=threshold, seed=seed,
                                max_convex_hull=most)
        return [Mesh(v, t) for v, t in parts]
    raise ValueError(f'method is "voxels" or "coacd", not {method!r}')
