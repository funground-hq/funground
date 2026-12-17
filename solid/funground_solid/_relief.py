"""A picture becomes a solid: a relief (lighter is higher) or a lithophane (lighter is thinner) (FS-S-017, SOL-27).

The picture is shrunk to a grid of points at most ``FINEST`` mm apart (never more points than it has pixels), each
point's lightness is read (CIE L*, 0 for black and 1 for white here), and the lightness becomes a thickness: a plate
on the bed, its top surface running through the points. ``_raster.height_map_mesh`` builds the mesh and
``_engine`` hands it to manifold3d, so the plate joins, cuts and saves like any other solid.

A relief stands up where the picture is light, so it reads by its shadows. A lithophane is the other way round: it
is thin where the picture is light, so held up to a light the thin parts glow and the picture appears. How much
light a thickness lets through depends on the filament; ``assumptions`` says what is taken, as ADR-P3 lines.
"""
from __future__ import annotations

from . import _model as m
from ._honest import Assumption, Value

FINEST = 0.2            # mm between points, at most: about half a 0.4 mm nozzle's line, finer than it can print
THINNEST, THICKEST = 0.8, 3.0   # mm: a common range for white PLA lithophanes (typical, not checked by a print here)


def _picture(picture):
    """A Picture, or a file name read with f.load_image()."""
    from funground.picture import Picture
    if isinstance(picture, Picture):
        return picture
    if isinstance(picture, str):
        from funground import api
        from funground.typography import _resolve_path
        from ._svg import sketch_folder
        return api.load_image(_resolve_path(picture, sketch_folder(), "f.load_image()", "image"))
    raise TypeError(f"the picture must be a picture (from f.load_image() or f.create_graphics()) or an image file "
                    f"name, not {type(picture).__name__}")


def _linear(channel: float) -> float:
    c = channel / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lightness(r: float, g: float, b: float, a: float = 255) -> float:
    """How light a colour looks, from 0 (black) to 1 (white): CIE L* / 100, from sRGB, laid on white paper."""
    alpha = a / 255
    r, g, b = (c * alpha + 255 * (1 - alpha) for c in (r, g, b))
    y = 0.2126 * _linear(r) + 0.7152 * _linear(g) + 0.0722 * _linear(b)
    f = y ** (1 / 3) if y > (6 / 29) ** 3 else y / (3 * (6 / 29) ** 2) + 4 / 29
    return max(0.0, min(1.0, (116 * f - 16) / 100))


def grid(picture, width: float):
    """The picture's lightness on a grid of points: (rows of values from 0 to 1, top row first; mm between points)."""
    pic = _picture(picture)
    if pic.width < 2 or pic.height < 2:
        raise ValueError("the picture must be at least 2 x 2 pixels")
    cols = max(2, min(pic.width, round(width / FINEST) + 1))
    rows = max(2, round((cols - 1) * pic.height / pic.width) + 1)
    small = pic.copy()
    if (cols, rows) != (pic.width, pic.height):
        small.resize(cols, rows)
    small.load_pixels()
    px = small.pixels
    values = tuple(tuple(lightness(*px[4 * (r * cols + c): 4 * (r * cols + c) + 4]) for c in range(cols))
                   for r in range(rows))
    return values, width / (cols - 1)


def _mm(name: str, x: float) -> Value:
    shown = float(format(x, ".3g"))
    return Value(name, shown, "mm", si=shown / 1000)


def assumptions(rows: int, cols: int, cell: float, kind: str, low: float, high: float) -> tuple[Assumption, ...]:
    """The lines for a relief or a lithophane: every number in a sentence is in its values (ADR-P3 §4)."""
    lines = [
        Assumption("model", "simplified",
                   f"the picture is {cols} x {rows} points {cell:.3g} mm apart: detail finer than that is lost, "
                   "and between points the surface is a straight slope",
                   (Value("columns", cols), Value("rows", rows), _mm("spacing", cell))),
        Assumption("model", "simplified",
                   "a point's lightness is its CIE L* from its sRGB colour, see-through parts counted as white"),
    ]
    if kind == "relief":
        lines.append(Assumption("model", "simplified",
                                f"lighter is higher: black is {low:.3g} mm thick and white {high:.3g} mm, in a "
                                "straight line between", (_mm("black", low), _mm("white", high))))
    else:
        lines.append(Assumption("model", "simplified",
                                f"lighter is thinner: white is {low:.3g} mm thick and black {high:.3g} mm, in a "
                                "straight line between, as if light through plastic faded evenly with thickness; "
                                "it fades faster than that at first, by how much depends on the filament",
                                (_mm("white", low), _mm("black", high))))
        lines.append(Assumption("print", "typical",
                                f"{low:.3g} to {high:.3g} mm is a common range for a white PLA lithophane, not "
                                "checked by a print here: print a small one with your filament and light first",
                                (_mm("thinnest", low), _mm("thickest", high))))
    return tuple(lines)


def relief(picture, width: float, depth: float = 2, base: float = 1) -> m.Solid:
    w = m.positive(width, "width")
    d = m.positive(depth, "depth")
    b = m.positive(base, "base")
    values, cell = grid(picture, w)
    thickness = tuple(tuple(b + d * v for v in row) for row in values)
    lines = assumptions(len(values), len(values[0]), cell, "relief", b, b + d)
    return m.Solid(m.Heights(thickness, cell, lines))


def lithophane(picture, width: float, thinnest: float = THINNEST, thickest: float = THICKEST) -> m.Solid:
    w = m.positive(width, "width")
    low = m.positive(thinnest, "thinnest")
    high = m.positive(thickest, "thickest")
    if high <= low:
        raise ValueError(f"thickest must be more than thinnest ({high:g} is not more than {low:g})")
    values, cell = grid(picture, w)
    thickness = tuple(tuple(high - (high - low) * v for v in row) for row in values)
    lines = assumptions(len(values), len(values[0]), cell, "lithophane", low, high)
    return m.Solid(m.Heights(thickness, cell, lines))
