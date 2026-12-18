"""Stamp a drawing onto a side of a solid: raised, pressed in, or cut through (FS-S-016, card SOL-26).

The drawing (a path from f.path(), f.text_path() or solid.svg_shape(), or (x, y) points, in mm) is held up to one
of the six sides of the solid's box and pushed straight in, as a rubber stamp is. Where it lands, the surface is
lifted by depth (raised), lowered by depth (pressed), or the drawing's shape is cut right through (through).

How, for the top side: the drawing becomes a tall column through the whole solid. A raised stamp is the part of
that column that lies between the surface and the surface moved up by depth; a pressed stamp is the part between
the surface and the surface moved down by depth. So the stamp follows a curved or sloping top, at the same depth
measured straight up. The other sides are the top side with the solid turned first, and turned back after.

The engine does all of this with joins and moves: this module only chooses them, and measures how much of the
drawing found the solid (the rest is past its edge, and a warning says so).
"""
from __future__ import annotations

import warnings

from . import _engine
from . import _model as m
from ._honest import Assumption, Value

HOWS = ("raised", "pressed", "through")

# Each side as a turn that brings it to the top, read as the drawing would be seen standing in front of that side:
# the drawing's right is the viewer's right and its up is the solid's up (for top and bottom: the back, +y).
SIDES = {
    "top": (0, 0, 0),
    "bottom": (180, 0, 0),         # turned over towards you, as you would turn a coin to read its back
    "front": (-90, 0, 0),          # the side facing -y, where a slicer's camera starts
    "back": (90, 0, 180),
    "right": (0, -90, -90),        # +x
    "left": (0, 90, 90),           # -x
}

COVERED = 0.995                    # less of the drawing than this on the solid: say how much is past its edge


def _turned(solid: m.Solid, turn) -> m.Solid:
    x, y, z = turn
    return solid if turn == (0, 0, 0) else solid.rotate(x, y, z)


def _back(solid: m.Solid, turn) -> m.Solid:
    """Undo _turned: the same turns, opposite way, last first."""
    x, y, z = turn
    if turn == (0, 0, 0):
        return solid
    return solid.rotate(z=-z).rotate(y=-y).rotate(x=-x)


def assumptions(depth: float, how: str) -> tuple[Assumption, ...]:
    """What the stamp is not, as honest-model lines (ADR-P3): each sentence's numbers are in its values."""
    lines = [Assumption("model", "simplified",
                        "a stamp is pushed straight in from its side, so it marks every surface under it that faces "
                        "that side, inner floors too, not only the first")]
    if how != "through":
        lines.append(Assumption("model", "simplified",
                                f"a stamp's depth, {depth:.3g} mm, is measured straight in from its side: on a "
                                "sloping surface it is thinner, measured square to the surface",
                                (Value("depth", float(format(depth, ".3g")), "mm",
                                       si=float(format(depth, ".3g")) / 1000),)))
    return tuple(lines)


def stamp(solid: m.Solid, shape, depth: float = 1, how: str = "raised", side: str = "top",
          at=(0, 0)) -> m.Solid:
    from . import extrude                                     # the package's own extrude reads shapes in mm
    if how not in HOWS:
        raise ValueError(f"how must be one of {', '.join(HOWS)} (it is {how!r})")
    if side not in SIDES:
        raise ValueError(f"side must be one of {', '.join(SIDES)} (it is {side!r})")
    if not isinstance(at, (list, tuple)) or len(at) != 2:
        raise TypeError(f"at must be (x, y): how far from the middle of the side the drawing's middle is, in mm")
    ax, ay = m.number(at[0], "at x"), m.number(at[1], "at y")
    d = m.positive(depth, "depth")
    if solid.volume <= 0:
        raise ValueError("there is nothing to stamp on: the solid is empty")

    turn = SIDES[side]
    body = _turned(solid, turn)
    x0, y0, z0, x1, y1, z1 = _engine.bounds(body)
    reach = (z1 - z0) + 2 * d + 2                            # through the whole solid, and past it both ways
    column = extrude(shape, reach)
    cx0, cy0, _, cx1, cy1, _ = _engine.bounds(column)
    column = column.translate((x0 + x1) / 2 + ax - (cx0 + cx1) / 2, (y0 + y1) / 2 + ay - (cy0 + cy1) / 2, z0 - d - 1)

    drawing = _engine.shadow_area(column)
    landed = _engine.shadow_area(column & body)
    if landed < COVERED * drawing:
        share = 100 * landed / drawing if drawing else 0
        from funground.capabilities import FungroundWarning
        warnings.warn(f"only {share:.0f}% of the drawing lands on the {side} of the solid: the rest is past its "
                      "edge, so it is not stamped. Move it with at=(x, y), or make it smaller", FungroundWarning,
                      stacklevel=3)

    if how == "through":
        made = body - column
    elif how == "raised":
        made = body + ((body.translate(z=d) - body) & column)
    else:
        made = body - ((body - body.translate(z=-d)) & column)
    return m.Solid(m.Stamp(_back(made, turn)._node, solid._node, column._node, d, how))
