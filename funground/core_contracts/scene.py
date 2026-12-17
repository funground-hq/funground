"""The scene (ADR-012, scene model v2): what solids, physics and circuits show, kept once, in core.

::

    producers (one owner per node)          Scene                                  receivers
    physics, circuits, solids, sketch  ──►  ids: uint32, 0 = the root, never reused ──►  Play's 3D view, a recording
                                            nodes: one parent, a local transform

A node is one thing shown: a mesh, a camera, a light or a group. A mesh is held once under its key (``define``) and
released when no node names it any more. Each has exactly one parent, named when it is added
(the root, id 0, or a node already in the scene), and a transform local to that parent. Removing a node removes
everything under it. Design note: docs/developer/scene_v2_design.md.

**Units and axes (ADR-012 § 5).** Metres; x right, y away, z up; quaternions xyzw. Each producer converts at its own
edge (solids from millimetres, physics from MuJoCo's wxyz quaternions); the scene never converts. The page turns z up
into three.js's y up once.

Internal (C1): not on ``f``; it imports nothing outside Python's standard library.
"""
from __future__ import annotations

import hashlib
import math
import struct
import sys

ROOT = 0                                                       # the root's id: every chain of parents ends here
OWNERS = ("physics", "circuits", "solids", "sketch")           # ADR-012 § 2: who may move a node, a closed list
NODE_KINDS = ("mesh", "camera", "light", "group")
STATIC_FIELDS = ("mesh", "color", "visible", "pickable", "layer", "outline", "scale", "name", "ext")
IDENTITY = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0)                 # position xyz, then quaternion xyzw
MAX_ID = 2 ** 32 - 1                                           # ids are uint32 on the wire


class Mesh:
    """A mesh the scene holds: its key, its float32 vertex bytes and int32 triangle bytes (little-endian), and how
    many nodes name it."""

    __slots__ = ("key", "vertices", "triangles", "users")

    def __init__(self, key: str, vertices: bytes, triangles: bytes):
        self.key, self.vertices, self.triangles = key, vertices, triangles
        self.users = 0

    @property
    def vertex_count(self) -> int:
        return len(self.vertices) // 12

    @property
    def triangle_count(self) -> int:
        return len(self.triangles) // 12

    def __repr__(self) -> str:
        return f"Mesh({self.key}, {self.vertex_count} points, {self.triangle_count} triangles, {self.users} users)"


class Node:
    """One node: its id, parent, kind, owner, static fields and local transform (7 floats)."""

    __slots__ = ("id", "parent", "kind", "owner", "fields", "transform", "children")

    def __init__(self, id: int, parent: int, kind: str, owner: str, fields: dict, transform: tuple):
        self.id, self.parent, self.kind, self.owner = id, parent, kind, owner
        self.fields = fields
        self.transform = transform
        self.children: list[int] = []

    def __repr__(self) -> str:
        return f"Node({self.id}, parent={self.parent}, kind={self.kind!r}, owner={self.owner!r})"


class Scene:
    """One scene: ids, nodes with one parent each, and their local transforms."""

    def __init__(self):
        self._next = 1                                  # 0 is the root, so the first id handed out is 1
        self._issued: set[int] = set()                  # handed out by new_id() and not yet added
        self._nodes: dict[int, Node] = {}
        self._children_of_root: list[int] = []
        self._meshes: dict[str, Mesh] = {}
        self.released: list[str] = []                   # keys released since the frame last took them (story 3)

    # --- ids ----------------------------------------------------------------------------------------------------
    def new_id(self) -> int:
        """The next id: a uint32, unique in this scene, never handed out twice. A producer keeps its own map to it."""
        if self._next > MAX_ID:
            raise OverflowError("the scene has handed out every uint32 id")
        id = self._next
        self._next += 1
        self._issued.add(id)
        return id

    # --- meshes (ADR-012 § 1: the key, release by node count) -----------------------------------------------------
    def define(self, vertices, triangles) -> str:
        """Hold a mesh under its key and return the key. Defining a mesh the scene holds already costs nothing.

        ``vertices`` are points in metres (x, y, z each), ``triangles`` three point numbers each, counter-clockwise seen
        from outside; either may be flat or in rows, as a list, an ``array.array`` or any buffer (a numpy array)."""
        points = _flat(vertices, "vertices")
        corners = _flat(triangles, "triangles")
        if len(points) % 3 or not points:
            raise ValueError(f"vertices are x, y, z for each point (there are {len(points)} numbers)")
        if len(corners) % 3 or not corners:
            raise ValueError(f"triangles are three point numbers each (there are {len(corners)} numbers)")
        if not all(math.isfinite(v) for v in points):
            raise ValueError("a mesh's vertices must be finite numbers")
        count = len(points) // 3
        for corner in corners:
            if corner != int(corner) or not 0 <= corner < count:
                raise ValueError(f"a triangle names point {corner}, but the mesh has points 0 to {count - 1}")
        vertex_bytes = _little(struct.pack(f"={len(points)}f", *points), 4)
        triangle_bytes = _little(struct.pack(f"={len(corners)}i", *(int(c) for c in corners)), 4)
        key = mesh_key(vertex_bytes, triangle_bytes)
        if key not in self._meshes:
            self._meshes[key] = Mesh(key, vertex_bytes, triangle_bytes)
            if key in self.released:                     # defined again before the frame told anyone it went
                self.released.remove(key)
        return key

    def mesh(self, key: str) -> Mesh:
        try:
            return self._meshes[key]
        except KeyError:
            raise KeyError(f"no mesh {key} in the scene; define() it first") from None

    @property
    def meshes(self) -> tuple[str, ...]:
        return tuple(self._meshes)

    def _use(self, key) -> None:
        if key is not None:
            self.mesh(key).users += 1

    def _unuse(self, key) -> None:
        if key is None:
            return
        mesh = self._meshes[key]
        mesh.users -= 1
        if mesh.users == 0:                             # no node names it: released (ADR-012 § 1)
            del self._meshes[key]
            self.released.append(key)

    # --- nodes --------------------------------------------------------------------------------------------------
    def add(self, id: int, parent: int, kind: str, owner: str, *, transform=IDENTITY, **fields) -> Node:
        """Add a node under ``parent`` (ROOT or a node in the scene), owned by one of OWNERS."""
        if id not in self._issued:
            if id in self._nodes or (0 < id < self._next):
                raise ValueError(f"id {id} is already used in this scene; ask new_id() for another")
            raise ValueError(f"id {id} was not handed out by this scene's new_id()")
        if parent != ROOT and parent not in self._nodes:
            raise ValueError(f"node {id}'s parent {parent} is not in the scene; add the parent first")
        if kind not in NODE_KINDS:
            raise ValueError(f"a node's kind is one of {NODE_KINDS} (it is {kind!r})")
        if owner not in OWNERS:
            raise ValueError(f"a node's owner is one of {OWNERS} (it is {owner!r})")
        _check_fields(fields)
        _check_mesh_field(kind, fields)
        transform = _transform(transform)
        if fields.get("mesh") is not None:
            self.mesh(fields["mesh"])                   # refuse an unknown key before anything changes
        node = Node(id, parent, kind, owner, dict(fields), transform)
        self._use(fields.get("mesh"))
        self._issued.discard(id)
        self._nodes[id] = node
        self._children(parent).append(id)
        return node

    def set(self, id: int, **fields) -> None:
        """Change a node's static fields (colour, visible, name ...). Its parent never changes in v1 (ADR-012 § 6)."""
        if "parent" in fields:
            raise ValueError("a node's parent is fixed when it is added (no reparenting in scene v2)")
        _check_fields(fields)
        node = self.node(id)
        _check_mesh_field(node.kind, fields)
        if "mesh" in fields and fields["mesh"] != node.fields.get("mesh"):
            if fields["mesh"] is not None:
                self.mesh(fields["mesh"])
            self._use(fields["mesh"])
            self._unuse(node.fields.get("mesh"))
        node.fields.update(fields)

    def remove(self, id: int) -> list[int]:
        """Remove a node and everything under it. Returns the removed ids, children before their parents."""
        node = self.node(id)
        removed: list[int] = []
        self._collect(node, removed)
        for gone in removed:
            self._unuse(self._nodes.pop(gone).fields.get("mesh"))
        self._children(node.parent).remove(id)
        return removed

    def node(self, id: int) -> Node:
        try:
            return self._nodes[id]
        except KeyError:
            raise KeyError(f"no node {id} in the scene") from None

    def __contains__(self, id: int) -> bool:
        return id in self._nodes

    def __len__(self) -> int:
        return len(self._nodes)

    @property
    def ids(self) -> tuple[int, ...]:
        """Every node's id, parents before their children."""
        out: list[int] = []
        stack = list(reversed(self._children_of_root))
        while stack:
            id = stack.pop()
            out.append(id)
            stack.extend(reversed(self._nodes[id].children))
        return tuple(out)

    # --- poses --------------------------------------------------------------------------------------------------
    def world_pose(self, id: int) -> tuple[float, ...]:
        """The node's pose in the world: its parent's world pose times its own local transform.

        ``scale`` is the node's own mesh scale and does not pass to its children (scene v2's minimal parent)."""
        chain: list[Node] = []
        node = self.node(id)
        while True:
            chain.append(node)
            if node.parent == ROOT:
                break
            node = self._nodes[node.parent]
        pose = IDENTITY
        for node in reversed(chain):
            pose = compose(pose, node.transform)
        return pose

    # --- inside -------------------------------------------------------------------------------------------------
    def _children(self, id: int) -> list[int]:
        return self._children_of_root if id == ROOT else self._nodes[id].children

    def _collect(self, node: Node, out: list[int]) -> None:
        for child in node.children:
            self._collect(self._nodes[child], out)
        out.append(node.id)


def compose(parent: tuple, local: tuple) -> tuple[float, ...]:
    """``parent`` then ``local`` (both 7 floats: position xyz, quaternion xyzw): the local pose seen from outside."""
    px, py, pz, qx, qy, qz, qw = parent
    lx, ly, lz, rx, ry, rz, rw = local
    rotated = _rotate((qx, qy, qz, qw), (lx, ly, lz))
    quaternion = (qw * rx + qx * rw + qy * rz - qz * ry,
                  qw * ry - qx * rz + qy * rw + qz * rx,
                  qw * rz + qx * ry - qy * rx + qz * rw,
                  qw * rw - qx * rx - qy * ry - qz * rz)
    return (px + rotated[0], py + rotated[1], pz + rotated[2]) + quaternion


def _rotate(q: tuple, v: tuple) -> tuple[float, float, float]:
    """v turned by the unit quaternion q (xyzw)."""
    x, y, z, w = q
    vx, vy, vz = v
    tx, ty, tz = 2 * (y * vz - z * vy), 2 * (z * vx - x * vz), 2 * (x * vy - y * vx)   # t = 2 q.xyz × v
    return (vx + w * tx + (y * tz - z * ty), vy + w * ty + (z * tx - x * tz), vz + w * tz + (x * ty - y * tx))


def mesh_key(vertex_bytes: bytes, triangle_bytes: bytes) -> str:
    """The key of a mesh (ADR-012 § 1): the first 16 hex digits of the sha1 of its float32 vertex bytes followed by its
    int32 triangle-index bytes, little-endian. Physics (``three/_mesh.py``) and solids (``content_key``) make the
    same key from the same mesh."""
    return hashlib.sha1(bytes(vertex_bytes) + bytes(triangle_bytes)).hexdigest()[:16]


def _flat(values, what: str) -> list:
    """Numbers from a flat or nested sequence, an array.array, or any buffer such as a numpy array."""
    try:
        view = memoryview(values)
    except TypeError:
        view = None
    if view is not None:
        values = view.tolist()
    out: list = []
    stack = [iter(values)]
    while stack:
        for item in stack[-1]:
            if isinstance(item, (list, tuple)) or (hasattr(item, "__iter__") and not isinstance(item, (str, bytes))):
                stack.append(iter(item))
                break
            if isinstance(item, (str, bytes)):
                raise TypeError(f"{what} are numbers, not {type(item).__name__}")
            out.append(float(item) if what == "vertices" else item)
        else:
            stack.pop()
    return out


def _little(data: bytes, size: int) -> bytes:
    """Native bytes as little-endian ones (they already are on every machine funground runs on)."""
    if sys.byteorder == "little":
        return data
    return b"".join(data[i:i + size][::-1] for i in range(0, len(data), size))


def _check_mesh_field(kind: str, fields: dict) -> None:
    if fields.get("mesh") is not None and kind != "mesh":
        raise ValueError(f"only a node of kind 'mesh' names a mesh (this one is a {kind})")


def _transform(transform) -> tuple[float, ...]:
    values = tuple(float(v) for v in transform)
    if len(values) != 7:
        raise ValueError(f"a transform is 7 numbers, position xyz then quaternion xyzw (it has {len(values)})")
    if not all(math.isfinite(v) for v in values):
        raise ValueError(f"a transform's numbers must be finite (it is {values})")
    length = math.sqrt(sum(v * v for v in values[3:]))
    if abs(length - 1) > 1e-6:
        raise ValueError(f"a transform's quaternion must have length 1 (it has {length:.6g}); "
                         "the order is x, y, z, w")
    return values


def _check_fields(fields: dict) -> None:
    unknown = sorted(set(fields) - set(STATIC_FIELDS))
    if unknown:
        raise ValueError(f"a node's static fields are {STATIC_FIELDS}; unknown: {', '.join(unknown)}")
