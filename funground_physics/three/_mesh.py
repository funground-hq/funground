"""Triangle meshes: the primitives every renderer can draw, and meshes from Manifold or any list of triangles.

A Mesh is vertices (n x 3 floats) and triangles (m x 3 indices, counter-clockwise seen from outside). Its `key`
is a hash of its content, so the scene description sends a mesh to a renderer once and names it after that.
Primitives are made at unit size and scaled per instance: one sphere mesh serves every ball.
"""
from __future__ import annotations

import hashlib
import math
from functools import lru_cache

import numpy as np


class Mesh:
    __slots__ = ("vertices", "triangles", "key")

    def __init__(self, vertices, triangles) -> None:
        v = np.ascontiguousarray(vertices, dtype=np.float64).reshape(-1, 3)
        t = np.ascontiguousarray(triangles, dtype=np.int64).reshape(-1, 3)
        if len(v) == 0 or len(t) == 0:
            raise ValueError("a mesh needs vertices and triangles")
        if t.min() < 0 or t.max() >= len(v):
            raise ValueError("a triangle names a vertex the mesh does not have")
        self.vertices = v
        self.triangles = t
        self.key = hashlib.sha1(v.astype(np.float32).tobytes() + t.astype(np.int32).tobytes()).hexdigest()[:16]

    @classmethod
    def from_manifold(cls, solid) -> "Mesh":
        """A Mesh from a manifold3d Manifold (or anything with to_mesh() giving vert_properties and tri_verts)."""
        mesh = solid.to_mesh() if hasattr(solid, "to_mesh") else solid
        props = np.asarray(mesh.vert_properties, dtype=np.float64)
        return cls(props[:, :3], np.asarray(mesh.tri_verts))

    def bounds(self) -> tuple[np.ndarray, np.ndarray]:
        return self.vertices.min(axis=0), self.vertices.max(axis=0)

    def __len__(self) -> int:
        return len(self.triangles)

    def __repr__(self) -> str:
        return f"<Mesh {len(self.vertices)} vertices, {len(self.triangles)} triangles>"


@lru_cache(maxsize=None)
def unit_box() -> Mesh:
    """A cube from -1 to 1 (so a scale of half-sizes gives the box)."""
    v = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    t = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
         (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return Mesh(v, t)


@lru_cache(maxsize=None)
def unit_sphere(rings: int = 8, segments: int = 14) -> Mesh:
    """A sphere of radius 1, in latitude rings."""
    v = [(0.0, 0.0, 1.0)]
    for i in range(1, rings):
        phi = math.pi * i / rings
        for j in range(segments):
            th = 2 * math.pi * j / segments
            v.append((math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)))
    v.append((0.0, 0.0, -1.0))
    t = []
    for j in range(segments):
        t.append((0, 1 + j, 1 + (j + 1) % segments))
    for i in range(rings - 2):
        a, b = 1 + i * segments, 1 + (i + 1) * segments
        for j in range(segments):
            j2 = (j + 1) % segments
            t.append((a + j, b + j, b + j2))
            t.append((a + j, b + j2, a + j2))
    last = len(v) - 1
    base = 1 + (rings - 2) * segments
    for j in range(segments):
        t.append((base + j, last, base + (j + 1) % segments))
    return Mesh(v, t)


@lru_cache(maxsize=None)
def unit_cylinder(segments: int = 16) -> Mesh:
    """A cylinder of radius 1 from z = -1 to z = 1."""
    v = [(0.0, 0.0, -1.0), (0.0, 0.0, 1.0)]
    for j in range(segments):
        th = 2 * math.pi * j / segments
        v.append((math.cos(th), math.sin(th), -1.0))
        v.append((math.cos(th), math.sin(th), 1.0))
    t = []
    for j in range(segments):
        a, b = 2 + 2 * j, 2 + 2 * ((j + 1) % segments)
        t.append((0, b, a))              # bottom
        t.append((1, a + 1, b + 1))      # top
        t.append((a, b, b + 1))
        t.append((a, b + 1, a + 1))
    return Mesh(v, t)


@lru_cache(maxsize=None)
def capsule(half_length: float, radius: float, rings: int = 8, segments: int = 14) -> Mesh:
    """A capsule along z: a cylinder of `half_length` either side of the middle, with round ends. Not unit
    sized, because its ends must stay round whatever its length."""
    half_rings = rings // 2
    v = [(0.0, 0.0, half_length + radius)]
    for i in range(1, half_rings + 1):
        phi = math.pi / 2 * i / half_rings
        for j in range(segments):
            th = 2 * math.pi * j / segments
            v.append((radius * math.sin(phi) * math.cos(th), radius * math.sin(phi) * math.sin(th),
                      half_length + radius * math.cos(phi)))
    for i in range(0, half_rings):
        phi = math.pi / 2 + math.pi / 2 * i / half_rings
        for j in range(segments):
            th = 2 * math.pi * j / segments
            v.append((radius * math.sin(phi) * math.cos(th), radius * math.sin(phi) * math.sin(th),
                      -half_length + radius * math.cos(phi)))
    v.append((0.0, 0.0, -half_length - radius))
    t = []
    for j in range(segments):
        t.append((0, 1 + j, 1 + (j + 1) % segments))
    bands = 2 * half_rings - 1
    for i in range(bands):
        a, b = 1 + i * segments, 1 + (i + 1) * segments
        for j in range(segments):
            j2 = (j + 1) % segments
            t.append((a + j, b + j, b + j2))
            t.append((a + j, b + j2, a + j2))
    last = len(v) - 1
    base = 1 + bands * segments
    for j in range(segments):
        t.append((base + j, last, base + (j + 1) % segments))
    return Mesh(v, t)


@lru_cache(maxsize=None)
def tiles(size: float, count: int) -> tuple[Mesh, Mesh]:
    """A size x size floor at z = 0 in count x count tiles, as two meshes: the light tiles and the dark ones."""
    light, dark = ([], []), ([], [])
    step = size / count
    for i in range(count):
        for j in range(count):
            x0, y0 = -size / 2 + i * step, -size / 2 + j * step
            verts, tris = light if (i + j) % 2 == 0 else dark
            n = len(verts)
            verts += [(x0, y0, 0), (x0 + step, y0, 0), (x0 + step, y0 + step, 0), (x0, y0 + step, 0)]
            tris += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
    return Mesh(*light), Mesh(*dark)
