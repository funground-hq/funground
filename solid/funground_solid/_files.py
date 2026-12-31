"""Saving a solid: 3MF and STL for a slicer, GLB for a 3D viewer, written in plain Python (S-447, ADR-009, FS-S-004).

3MF and STL hold a finished mesh of triangles. 3MF is a zip of XML that says its unit (millimetres), so a slicer
never guesses the size; STL is the oldest format every slicer reads, and has no unit at all (by custom, mm). Both
are written from the full float64 mesh.

GLB is binary glTF 2.0, the format web pages, game engines and 3D viewers read (Runtime_Architecture.md §5.1). It
is for looking at, not printing: it holds the solid's mesh resource exactly (metres, float32, _resource.py), so its
bytes are the ones a scene and physics get, and it says in ``extras`` what the mesh approximates. glTF counts y as
up; the one node turns the scene's z-up into y-up, so the mesh bytes stay unchanged.
No library is needed to write any of them.
"""
from __future__ import annotations

import json
import math
import struct
import zipfile
from pathlib import Path

from . import _engine

_CONTENT_TYPES = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                  '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                  '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                  '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                  '</Types>')
_RELS = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
         '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
         'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')


def _normal(a, b, c) -> tuple[float, float, float]:
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
    length = math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]) or 1.0
    return (n[0] / length, n[1] / length, n[2] / length)


def stl_bytes(points, triangles) -> bytes:
    """A binary STL: an 80-byte header, the count, then each triangle's normal and three corners."""
    parts = [b"funground solid (mm)".ljust(80, b" "), struct.pack("<I", len(triangles))]
    pack = struct.Struct("<12fH").pack
    for i, j, k in triangles:
        a, b, c = points[i], points[j], points[k]
        parts.append(pack(*_normal(a, b, c), *a, *b, *c, 0))
    return b"".join(parts)


def _escaped(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def objects_xml(objects, title: str | None = None) -> str:
    """The 3MF model part (FS-S-018): each object's name, colour, points and triangles, in millimetres.

    *objects* is a list of (name or None, points, triangles, (r, g, b) or None). Colours are a ``basematerials``
    group of the 3MF core spec, one ``base`` per object that has one, each with its ``displaycolor``; an object
    points at its own with ``pid`` and ``pindex``. Every object is its own build item, where it was built, so a
    slicer can give each its own filament, and nothing is moved."""
    coloured = [obj for obj in objects if obj[3] is not None]
    parts, items, index = [], [], 0
    if coloured:
        bases = "".join(f'<base name="{_escaped(name or f"part {k + 1}")}" displaycolor="#{r:02X}{g:02X}{b:02X}FF"/>'
                        for k, (name, _p, _t, (r, g, b)) in enumerate(coloured))
        parts.append(f'<basematerials id="1">{bases}</basematerials>')
    for k, (name, points, triangles, color) in enumerate(objects):
        oid = k + 2
        vertices = "".join(f'<vertex x="{x:.5g}" y="{y:.5g}" z="{z:.5g}"/>' for x, y, z in points)
        tris = "".join(f'<triangle v1="{i}" v2="{j}" v3="{c}"/>' for i, j, c in triangles)
        attributes = f' name="{_escaped(name)}"' if name else ""
        if color is not None:
            attributes += f' pid="1" pindex="{index}"'
            index += 1
        parts.append(f'<object id="{oid}" type="model"{attributes}><mesh><vertices>{vertices}</vertices>'
                     f'<triangles>{tris}</triangles></mesh></object>')
        items.append(f'<item objectid="{oid}"/>')
    meta = '<metadata name="Application">funground</metadata>'
    if title:
        meta += f'<metadata name="Title">{_escaped(title)}</metadata>'
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
            f'{meta}<resources>{"".join(parts)}</resources><build>{"".join(items)}</build></model>')


_Z_UP_TO_Y_UP = [-math.sqrt(0.5), 0.0, 0.0, math.sqrt(0.5)]     # a quarter turn about x: (x, y, z) -> (x, z, -y)


def _padded(data: bytes, filler: bytes) -> bytes:
    return data + filler * (-len(data) % 4)


def glb_bytes(resource, name: str = "solid") -> bytes:
    """A binary glTF 2.0 file with one mesh: the resource's float32 points (metres) and uint32 triangles.

    No normals: a viewer then shades each triangle flat (glTF 2.0 §3.7.2.1), which is the shape that would print.
    """
    positions = resource.vertices.astype("<f4").tobytes()
    indices = resource.triangles.astype("<u4").tobytes()
    lo = [float(v) for v in resource.vertices.min(axis=0)]
    hi = [float(v) for v in resource.vertices.max(axis=0)]
    gltf = {
        "asset": {"version": "2.0", "generator": "funground-solid"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": name, "rotation": _Z_UP_TO_Y_UP}],
        "meshes": [{"name": name, "primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}],
                    "extras": {"funground": {"key": resource.key, "units": "m", "up": "z",
                                             "exact": resource.exact,
                                             "approximations": [str(line) for line in resource.approximations],
                                             "rounding_mm": resource.rounding}}}],
        "materials": [{"name": "clay", "pbrMetallicRoughness": {"baseColorFactor": [0.85, 0.83, 0.79, 1.0],
                                                                "metallicFactor": 0.0, "roughnessFactor": 0.8}}],
        "buffers": [{"byteLength": len(positions) + len(indices)}],
        "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(positions), "target": 34962},
                        {"buffer": 0, "byteOffset": len(positions), "byteLength": len(indices), "target": 34963}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": len(resource.vertices), "type": "VEC3",
                       "min": lo, "max": hi},
                      {"bufferView": 1, "componentType": 5125, "count": 3 * len(resource.triangles), "type": "SCALAR"}],
    }
    text = _padded(json.dumps(gltf, separators=(",", ":")).encode("utf-8"), b" ")
    binary = _padded(positions + indices, b"\0")
    total = 12 + 8 + len(text) + 8 + len(binary)
    return b"".join([struct.pack("<4sII", b"glTF", 2, total),
                     struct.pack("<I4s", len(text), b"JSON"), text,
                     struct.pack("<I4s", len(binary), b"BIN\0"), binary])


def save(solid, path: str, name: str | None = None, color=None) -> None:
    save_parts([(solid, name, color)], path)


def save_parts(parts, path: str) -> None:
    """Save (solid, name or None, (r, g, b) or None) parts: several go in a 3MF or a GLB, each its own object."""
    if not isinstance(path, (str, Path)):
        raise TypeError(f"the file name must be text, such as \"tag.3mf\", not {type(path).__name__}")
    target = Path(path)
    kind = target.suffix.lower()
    if kind not in (".3mf", ".stl", ".glb"):
        raise ValueError(f"a solid is saved as .3mf or .stl (to print) or .glb (to look at), "
                         f"not {kind or 'a name with no ending'}: try \"{target.stem}.3mf\"")
    for k, (solid, _name, _color) in enumerate(parts):
        if not _engine.is_printable(solid):    # an engine failure is raised here, with manifold3d's status
            which = "this solid is" if len(parts) == 1 else f"solid {k + 1} of {len(parts)} is"
            raise ValueError(f"{which} empty, so there is nothing to save. Check that a cut (-) did not remove "
                             "everything")
    if len(parts) > 1 and kind == ".stl":
        raise ValueError(f"several solids are saved together only as .3mf or .glb, which keep each one apart with its "
                         f"own name and colour: try \"{target.stem}.3mf\"")
    solid = parts[0][0]
    if kind == ".glb" and (len(parts) > 1 or parts[0][1] or parts[0][2]):
        from . import _glb
        target.write_bytes(_glb.parts_bytes(parts))
        return
    if kind == ".glb":
        from ._resource import mesh_resource
        target.write_bytes(glb_bytes(mesh_resource(solid), target.stem))
        return
    if kind == ".stl":
        points, triangles = _engine.mesh(solid)
        target.write_bytes(stl_bytes(points, triangles))
        return
    objects = [(name, *_engine.mesh(one), color) for one, name, color in parts]
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", _CONTENT_TYPES)
        z.writestr("_rels/.rels", _RELS)
        z.writestr("3D/3dmodel.model", objects_xml(objects, target.stem))
