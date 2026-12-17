"""What a sketch has drawn becomes a shape at its true size in millimetres (FS-S-028, card SOL-25 split 2).

A sketch draws with funground's own commands, as every gallery example does. funground counts in points, a point
being 1/72 inch, so f.mm(10) is ten millimetres and a sketch drawn with f.mm() is at its true size. One unit is
therefore 25.4 / 72 mm, whatever the window shows.

The drawing is written as an SVG, with every letter as a shape, and read back by the same rule as solid.svg_shape():
what is dark adds, what is white cuts, as paper would show through. background() is the paper, whatever its colour,
so it is never part of the shape.
"""
from __future__ import annotations

import os
import tempfile

from funground import api, ir, svg
from funground.export import save_frame
from funground.paths import PathBuilder
from funground.picture import Picture

from ._svg import _printed, _sized

MM_PER_UNIT = 25.4 / 72          # funground's unit is a point: f.mm(1) is one millimetre


def sketch_shape(picture: Picture | None = None, width: float | None = None) -> PathBuilder:
    who = "solid.sketch_shape()"
    ops, page_width, page_height = _drawing(picture, who)
    ops = [op for op in ops if not isinstance(op, ir.Clear)]    # background() is the paper
    with tempfile.TemporaryDirectory() as folder:
        file = os.path.join(folder, "sketch.svg")
        save_frame(ir.Frame(ops), file, page_width, page_height, 1.0, "shapes")
        document = svg.read(file, who)
    shape = _printed(document)
    if shape is None:
        drawn = "the picture" if picture is not None else "this frame"
        raise ValueError(f"{who}: {drawn} has drawn no filled shape and no closed outline to make a solid from. "
                         "Draw it first, with a fill that is not white, then call solid.sketch_shape()")
    return _sized(shape.scale(MM_PER_UNIT), width, who)


def _drawing(picture, who: str) -> tuple[list, int, int]:
    """The drawing steps of *picture*, or of the canvas this frame, with its page size in funground's units."""
    if picture is None:
        sketch = api.canvas_sketch()
        return list(sketch._with_layers(sketch.frame, files=True).ops), sketch.width, sketch.height
    if not isinstance(picture, Picture):
        raise TypeError(f"{who}: picture is a picture from f.create_graphics() or f.layer(), or nothing for what this "
                        f"frame has drawn (it is {type(picture).__name__})")
    history = picture._snapshot().history
    if history is None:
        raise ValueError(f"{who}: this picture's pixels were changed directly, or it drew more than 10 000 things, so "
                         "its shapes are not kept. Draw it again after background() or clear(), with shapes only")
    return list(history), picture.width, picture.height
