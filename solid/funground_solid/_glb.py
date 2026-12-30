"""GLB files with several parts, both ways: out to a 3D program such as Blender, and back in as solids.

Going out, each part is a node with its own name, colour and place. Its place is what the sketch's last translate(),
rotate() and scale() calls said, so the point that was (0, 0, 0) when the part was made is the point the other
program turns it about (Blender calls it the object's *origin*). The mesh is turned to glTF's y-up here, so a program
that turns it back to z-up shows a part with no odd rotation left on it.

Coming back, each named object becomes a Solid again, in millimetres and z-up, with its place on the outside of
its tree as Scale, Turn and Move. Only data crosses: the file format is glTF 2.0, an open standard, and nothing here
knows which program wrote the file.
"""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path

from . import _model as m

MM = 1000.0                          # glTF counts in metres

# -- 3 x 3 matrices, as three rows ---------------------------------------------------------------------------------


def _times(a, b):
    return [[sum(a[r][k] * b[k][c] for k in range(3)) for c in range(3)] for r in range(3)]


def _apply(a, v):
    return [sum(a[r][k] * v[k] for k in range(3)) for r in range(3)]


def _columns(a):
    return [[a[r][c] for r in range(3)] for c in range(3)]


def _turned(x, y, z):
    """The matrix of rotate(x, y, z): about the x, then the y, then the z axis, in degrees."""
    (a, b, c), (d, e, g) = zip(*[(math.cos(math.radians(v)), math.sin(math.radians(v))) for v in (x, y, z)])
    return [[b * c, d * e * c - a * g, a * e * c + d * g],
            [b * g, d * e * g + a * c, a * e * g - d * c],
            [-e, d * b, a * b]]


def _angles(r):
    """The rotate(x, y, z) degrees of a rotation matrix: the undoing of _turned()."""
    y = math.asin(max(-1.0, min(1.0, -r[2][0])))
    if abs(r[2][0]) > 1 - 1e-9:                      # looking straight along: x and z turn the same way, so use z
        x, z = 0.0, math.atan2(-r[0][1], r[1][1])
    else:
        x, z = math.atan2(r[2][1], r[2][2]), math.atan2(r[1][0], r[0][0])
    return tuple(math.degrees(v) for v in (x, y, z))


def _parted(a):
    """A matrix as (rotation, (sx, sy, sz)), or None when it slants or mirrors, which rotate and scale cannot say."""
    cols = _columns(a)
    sizes = [math.sqrt(sum(v * v for v in c)) for c in cols]
    if min(sizes) < 1e-9:
        return None
    unit = [[v / s for v in c] for c, s in zip(cols, sizes)]
    for i, j in ((0, 1), (0, 2), (1, 2)):
        if abs(sum(p * q for p, q in zip(unit[i], unit[j]))) > 1e-5:
            return None
    (a0, a1, a2), (b0, b1, b2), c = unit
    if (a1 * b2 - a2 * b1) * c[0] + (a2 * b0 - a0 * b2) * c[1] + (a0 * b1 - a1 * b0) * c[2] < 0:
        return None
    return _columns(unit), tuple(sizes)


def placement(solid, most: int | None = None):
    """A solid as (the solid before it was placed, move, turn, scale): its outermost translate(), rotate() and
    scale() calls, as one of each. *most* stops after that many calls. Calls that together slant the solid stay in
    its mesh."""
    node, a, t = solid._node, [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [0, 0, 0]
    best = (node, t, (a, (1.0, 1.0, 1.0)))
    while isinstance(node, (m.Move, m.Turn, m.Scale)) and most != 0:
        if isinstance(node, m.Move):
            t = [p + q for p, q in zip(t, _apply(a, (node.x, node.y, node.z)))]
        elif isinstance(node, m.Turn):
            a = _times(a, _turned(node.x, node.y, node.z))
        else:
            a = _times(a, [[node.x, 0, 0], [0, node.y, 0], [0, 0, node.z]])
        node = node.child
        most = None if most is None else most - 1
        parts = _parted(a)
        if parts:
            best = (node, t, parts)
    node, t, (r, s) = best
    return (solid if node is solid._node else m.Solid(node)), tuple(t), _angles(r), s


def placed(solid, move, turn, scale):
    """The solid, scaled, then turned, then moved, leaving out what does nothing."""
    node = solid._node
    if any(abs(v - 1) > 1e-7 for v in scale):
        node = m.Scale(node, *map(float, scale))
    if any(abs(v) > 1e-6 for v in turn):
        node = m.Turn(node, *map(float, turn))
    if any(abs(v) > 1e-6 for v in move):
        node = m.Move(node, *map(float, move))
    return m.Solid(node)


# -- out ----------------------------------------------------------------------------------------------------------

def _quaternion(turn):
    """rotate(x, y, z) as a quaternion (x, y, z, w)."""
    (cx, sx), (cy, sy), (cz, sz) = [(math.cos(math.radians(v) / 2), math.sin(math.radians(v) / 2)) for v in turn]
    return (sx * cy * cz - cx * sy * sz, cx * sy * cz + sx * cy * sz, cx * cy * sz - sx * sy * cz,
            cx * cy * cz + sx * sy * sz)


def _linear(channel: int) -> float:
    """An sRGB channel, 0 to 255, as the linear light glTF's colours are in."""
    c = channel / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def parts_bytes(parts) -> bytes:
    """A binary glTF 2.0 file of several parts, (solid, name or None, (r, g, b) or None) each."""
    from ._files import _padded
    from ._resource import mesh_resource
    nodes, meshes, materials, views, accessors, blobs, at = [], [], [], [], [], [], 0

    def add(data, target, **accessor):
        nonlocal at
        views.append({"buffer": 0, "byteOffset": at, "byteLength": len(data), "target": target})
        accessors.append({"bufferView": len(views) - 1, **accessor})
        blobs.append(data)
        at += len(data)
        return len(accessors) - 1

    for k, (solid, name, colour) in enumerate(parts):
        name = name or f"part {k + 1}"
        base, (x, y, z), turn, (sx, sy, sz) = placement(solid)
        resource = mesh_resource(base)
        points = resource.vertices[:, [0, 2, 1]].astype("<f4")          # z-up to y-up: (x, y, z) is (x, z, -y)
        points[:, 2] *= -1
        points += 0.0                                                   # no negative zeros
        node = {"mesh": k, "name": name}
        if any(abs(v) > 1e-6 for v in (x, y, z)):
            node["translation"] = [x / MM, z / MM, -y / MM]
        if any(abs(v) > 1e-6 for v in turn):
            qx, qy, qz, qw = _quaternion(turn)
            node["rotation"] = [qx, qz, -qy, qw]
        if any(abs(v - 1) > 1e-7 for v in (sx, sy, sz)):
            node["scale"] = [sx, sz, sy]
        nodes.append(node)
        materials.append({"name": f"{name} colour", "pbrMetallicRoughness": {
            "baseColorFactor": [*(round(_linear(c), 6) for c in colour), 1.0] if colour else [0.85, 0.83, 0.79, 1.0],
            "metallicFactor": 0.0, "roughnessFactor": 0.8}})
        meshes.append({"name": name, "primitives": [{
            "attributes": {"POSITION": add(points.tobytes(), 34962, componentType=5126, count=len(points), type="VEC3",
                                           min=[float(v) for v in points.min(axis=0)],
                                           max=[float(v) for v in points.max(axis=0)])},
            "indices": add(resource.triangles.astype("<u4").tobytes(), 34963, componentType=5125,
                           count=3 * len(resource.triangles), type="SCALAR"),
            "material": k}],
            "extras": {"funground": {"key": resource.key, "units": "m", "up": "y", "exact": resource.exact,
                                     "approximations": [str(line) for line in resource.approximations],
                                     "rounding_mm": resource.rounding}}})
    gltf = {"asset": {"version": "2.0", "generator": "funground-solid"}, "scene": 0,
            "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes, "materials": materials,
            "buffers": [{"byteLength": at}], "bufferViews": views, "accessors": accessors}
    text = _padded(json.dumps(gltf, separators=(",", ":")).encode("utf-8"), b" ")
    return b"".join([struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(text) + 8 + at),
                     struct.pack("<I4s", len(text), b"JSON"), text, struct.pack("<I4s", at, b"BIN\0"), *blobs])


# -- in -----------------------------------------------------------------------------------------------------------

def _read(path: Path):
    data = path.read_bytes()
    if len(data) < 20 or data[:4] != b"glTF" or struct.unpack_from("<I", data, 4)[0] != 2:
        raise ValueError(f"{path.name} is not a .glb file (binary glTF 2.0). In Blender, export it with "
                         "File > Export > glTF 2.0, format glTF Binary (.glb)")
    at, chunks = 12, {}
    while at + 8 <= len(data):
        length, kind = struct.unpack_from("<I4s", data, at)
        chunks.setdefault(kind, data[at + 8:at + 8 + length])
        at += 8 + length
    gltf = json.loads(chunks.get(b"JSON", b"{}"))
    extra = [name for name in gltf.get("extensionsRequired", ()) if name != "KHR_materials_unlit"]
    if extra:
        raise ValueError(f"{path.name} is packed in a way solid.load() cannot read ({', '.join(extra)}). Export it "
                         "again with compression off")
    return gltf, chunks.get(b"BIN\0", b"")


def _matrix(node):
    """A glTF node's own (3 x 3 matrix, move), still y-up and in metres."""
    if "matrix" in node:
        v = node["matrix"]                                      # column by column
        return [[v[r + 4 * c] for c in range(3)] for r in range(3)], v[12:15]
    x, y, z, w = node.get("rotation", (0, 0, 0, 1))
    s = node.get("scale", (1, 1, 1))
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[r[i][k] * s[k] for k in range(3)] for i in range(3)], node.get("translation", (0, 0, 0))


_Y_TO_Z = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]                    # (x, y, z) in glTF is (x, -z, y) here
_Z_TO_Y = [[1, 0, 0], [0, 0, 1], [0, -1, 0]]


def load(path) -> dict:
    """The named solids in a .glb file, each where the file puts it (solid.load())."""
    from . import _engine, _raster
    if not isinstance(path, (str, Path)):
        raise TypeError(f"the file name must be text, such as \"cup.glb\", not {type(path).__name__}")
    target = Path(path)
    if target.suffix.lower() != ".glb":
        raise ValueError(f"solid.load() reads .glb files, not {target.suffix or 'a name with no ending'}: in Blender, "
                         "export with File > Export > glTF 2.0, format glTF Binary (.glb)")
    gltf, binary = _read(target)
    nodes, found = gltf.get("nodes", []), {}

    def walk(index, a, t):
        node = nodes[index]
        own, move = _matrix(node)
        t = [p + q for p, q in zip(t, _apply(a, move))]
        a = _times(a, own)
        if "mesh" in node:
            name = node.get("name") or f"part {len(found) + 1}"
            points, triangles = _raster.gltf_mesh(gltf, binary, gltf["meshes"][node["mesh"]])
            if len(triangles):
                turned = _times(_times(_Y_TO_Z, a), _Z_TO_Y)
                move = [v * MM for v in _apply(_Y_TO_Z, t)]
                parts = _parted(turned)
                if parts is None:                                 # slanted or mirrored: put it in the points
                    points, triangles = _raster.bent(points, triangles, turned)
                    parts = ([[1, 0, 0], [0, 1, 0], [0, 0, 1]], (1.0, 1.0, 1.0))
                shape = m.Solid(m.Mesh(points, triangles, name, target.name))
                _engine.manifold(shape)                           # say now, by name, if it is not closed
                found[name] = placed(shape, move, _angles(parts[0]), parts[1])
        for child in node.get("children", ()):
            walk(child, a, t)

    scene = gltf.get("scenes", [{}])[gltf.get("scene", 0)]
    for root in scene.get("nodes", ()):
        walk(root, [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [0, 0, 0])
    if not found:
        raise ValueError(f"{target.name} has no objects with a surface in it, so there is nothing to load")
    return found


def same_shape(one, other, within: float = 0.002) -> bool:
    """True when two solids have the same surface before they were placed, to *within* mm: moved, but not reshaped."""
    from . import _engine, _raster
    a, b = (_engine.arrays(placement(s)[0])[0] for s in (one, other))
    return _raster.same_points(a, b, within)
