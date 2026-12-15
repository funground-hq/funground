"""Saving a solid for a slicer: 3MF and STL, written in plain Python (S-447, ADR-009).

Both formats hold a finished mesh of triangles. 3MF is a zip of XML that says its unit (millimetres), so a slicer
never guesses the size; STL is the oldest format every slicer reads, and has no unit at all (by custom, mm).
No library is needed to write either.
"""
from __future__ import annotations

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


def model_xml(points, triangles) -> str:
    """The 3MF model part: one object, its points and triangles, in millimetres."""
    vertices = "".join(f'<vertex x="{x:.5g}" y="{y:.5g}" z="{z:.5g}"/>' for x, y, z in points)
    tris = "".join(f'<triangle v1="{i}" v2="{j}" v3="{k}"/>' for i, j, k in triangles)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
            '<metadata name="Application">funground</metadata>'
            f'<resources><object id="1" type="model"><mesh><vertices>{vertices}</vertices>'
            f'<triangles>{tris}</triangles></mesh></object></resources>'
            '<build><item objectid="1"/></build></model>')


def save(solid, path: str) -> None:
    if not isinstance(path, (str, Path)):
        raise TypeError(f"the file name must be text, such as \"tag.3mf\", not {type(path).__name__}")
    target = Path(path)
    kind = target.suffix.lower()
    if kind not in (".3mf", ".stl"):
        raise ValueError(f"a solid is saved as .3mf or .stl, not {kind or 'a name with no ending'}: try \"{target.stem}.3mf\"")
    if not _engine.is_printable(solid):
        raise ValueError("this solid is empty, so there is nothing to save. Check that a cut (-) did not remove everything")
    points, triangles = _engine.mesh(solid)
    if kind == ".stl":
        target.write_bytes(stl_bytes(points, triangles))
        return
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", _CONTENT_TYPES)
        z.writestr("_rels/.rels", _RELS)
        z.writestr("3D/3dmodel.model", model_xml(points, triangles))
