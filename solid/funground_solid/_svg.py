"""A drawing from another program becomes a shape at its true size in millimetres (FS-S-014, card SOL-25 split 1).

funground's own SVG reader (``funground/svg.py``, core's, unchanged) fits a file's viewBox into its width and
height and gives CSS pixels, 96 to the inch, with every transform applied. A file whose width is in mm, cm, in,
pt or pc therefore comes out at its true size once pixels become millimetres (x 25.4 / 96).

A file that gives its width in pixels, or no width at all, does not say how big it is. Two habits exist:

    CSS, browsers, Figma, Sketch, Inkscape, funground   96 pixels to the inch
    Adobe Illustrator                                   72 to the inch: its "pixels" are points

Such a file is read by its program's habit, and ``svg_shape`` warns, saying the size it read, unless a width in
mm is given. The shape is what would print: the shapes are painted in the file's order, a coloured or black shape
adds to it, and a white one takes away, as paper would show through. So a white background, as funground and
matplotlib write, is not part of the shape. Closed outlines with no fill, as laser-cutting files draw, count by
what they enclose, and an outline inside another is a hole.
"""
from __future__ import annotations

import re
import warnings
import xml.etree.ElementTree as ET

from funground import api, svg
from funground.capabilities import FungroundWarning
from funground.paths import PathBuilder
from funground.typography import _resolve_path

MM_PER_CSS_PIXEL = 25.4 / 96
_PHYSICAL = re.compile(r"^\s*[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?\s*(mm|cm|in|pt|pc|q)\s*$", re.IGNORECASE)
_ILLUSTRATOR = re.compile(rb"Generator:\s*Adobe Illustrator")
WHITE = 242               # a fill this light in red, green and blue (of 255) counts as paper


def _pixels_per_inch(data: bytes) -> tuple[float | None, str]:
    """How many of the file's pixels make an inch, and whose habit that is; (None, ...) when the file says its unit."""
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return 96.0, "CSS"                       # svg.read says what is wrong with it
    width, height = root.get("width"), root.get("height")
    if (width and _PHYSICAL.match(width)) or (height and _PHYSICAL.match(height)):
        return None, ""
    if _ILLUSTRATOR.search(data[:2048]):
        return 72.0, "as Adobe Illustrator writes them"
    return 96.0, "as CSS and most programs count them"


def _paper(fill) -> bool:
    r, g, b, a = fill
    return a > 0 and min(r, g, b) >= WHITE


def sketch_folder() -> str | None:
    """The folder of the sketch that called into the solid library: the first caller outside funground's own code.

    api._sketch_folder() looks a fixed two frames up, which from here is funground_solid's own folder, so a sketch
    run from another folder did not find a file kept beside it."""
    import inspect
    import os
    own = (os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(api.__file__)))
    frame = inspect.currentframe()
    while frame is not None:
        name = frame.f_globals.get("__file__")
        folder = os.path.dirname(os.path.abspath(name)) if name else None
        if folder and not any(folder == o or folder.startswith(o + os.sep) for o in own):
            return folder
        frame = frame.f_back
    return None


def svg_shape(file: str, width: float | None = None) -> PathBuilder:
    who = "solid.svg_shape()"
    resolved = _resolve_path(file, sketch_folder(), who, "SVG")
    with open(resolved, "rb") as handle:
        data = handle.read()
    document = svg.read(resolved, who)
    per_inch, habit = _pixels_per_inch(data)
    shape = _printed(document)
    if shape is None:
        raise ValueError(f"{who}: {file!r} has no filled shape and no closed outline to make a solid from")
    shape = shape.scale(_scale(per_inch))
    x, y, w, h = shape.bounds()
    if width is not None:
        shape = _sized(shape, width, who)
    elif per_inch is not None:
        warnings.warn(f"{file} gives its size in pixels, so it is read at {per_inch:g} pixels to the inch, {habit}: "
                      f"the shape is {w:.3g} x {h:.3g} mm. If it should be another size, give its width in mm: "
                      f"solid.svg_shape({file!r}, width=...)", FungroundWarning, stacklevel=3)
    return shape


def _printed(document) -> PathBuilder | None:
    """What would print, in the reader's CSS pixels: the shapes painted in order, dark adds and white cuts."""
    shape = PathBuilder()
    outlines = PathBuilder()
    for drawn in document.shapes:
        outline = drawn.fill_geometry if drawn.even_odd else drawn.geometry
        if outline.is_empty:
            continue
        if drawn.fill is not None and drawn.fill[3] > 0:
            part = PathBuilder(_closed(outline))     # a fill closes every outline, as SVG does
            shape = shape.difference(part) if _paper(drawn.fill) else shape.union(part)
        elif drawn.stroke is not None and drawn.geometry.is_closed:
            outlines = outlines.xor(PathBuilder(drawn.geometry))    # a cutting outline: one inside another is a hole
    if not outlines.is_empty:
        shape = shape.union(outlines)
    if shape.is_empty or shape.bounds() is None:
        return None
    return shape


def _closed(outline):
    """*outline* with every part closed. A fill closes an open part with a straight line back to its start, as SVG
    says and every program draws it; cairo, which writes funground's SVG files, leaves circles open."""
    segments, open_part = [], False
    for segment in outline.segments:
        if segment[0] == "move":
            if open_part:
                segments.append(("close",))
            open_part = True
        elif segment[0] == "close":
            open_part = False
        segments.append(segment)
    if open_part:
        segments.append(("close",))
    return type(outline)(tuple(segments))


def _sized(shape: PathBuilder, width, who: str) -> PathBuilder:
    """*shape* scaled to *width* mm across, keeping its proportions; unchanged when width is None."""
    if width is None:
        return shape
    if not (isinstance(width, (int, float)) and not isinstance(width, bool) and width > 0):
        raise ValueError(f"{who}: width is the shape's width in mm, a number above 0 (it is {width!r})")
    return shape.scale(width / shape.bounds()[2])


def _scale(per_inch: float | None) -> float:
    """mm for one of the reader's CSS pixels: 25.4 / 96, or for a 72-to-the-inch file, 25.4 / 72."""
    return MM_PER_CSS_PIXEL if per_inch in (None, 96.0) else 25.4 / per_inch
