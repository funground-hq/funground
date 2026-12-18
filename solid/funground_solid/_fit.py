"""Parts that fit together: a standoff to screw a board to, and every pair of parts that overlap (FS-S-037, card
SOL-28). Begun as two helpers in examples/make/solid/board_tray.py (FS-S-025) and in funground-circuits' case.py;
the names are provisional until the maintainer approves them (ADR-007).
"""
from __future__ import annotations

import itertools
from typing import NamedTuple

from . import _engine
from ._model import Solid

TOUCHING = 0.001        # mm³: an overlap smaller than this is parts that only touch, and the engine's rounding


class Clash(NamedTuple):
    """Two parts that overlap, and by how much (mm³). A plain tuple too: ``for a, b, overlap in clashes(parts)``."""
    a: str
    b: str
    overlap: float


def _apart(one, other) -> bool:
    """True if the two boxes round the parts do not overlap, so the parts cannot: no need to ask the engine."""
    x0, y0, z0, x1, y1, z1 = _engine.bounds(one)
    u0, v0, w0, u1, v1, w1 = _engine.bounds(other)
    return x1 <= u0 or u1 <= x0 or y1 <= v0 or v1 <= y0 or z1 <= w0 or w1 <= z0


def clashes(parts) -> list[Clash]:
    if isinstance(parts, (list, tuple)):
        parts = {f"part {n}": p for n, p in enumerate(parts, 1)}
    if not isinstance(parts, dict):
        raise TypeError("clashes() takes the parts as a dict, {name: solid}, or a list of solids")
    for name, part in parts.items():
        if not isinstance(part, Solid):
            raise TypeError(f"clashes(): part {name!r} is a {type(part).__name__}, not a solid")
    found = []
    for (a, one), (b, other) in itertools.combinations(parts.items(), 2):
        if _apart(one, other):
            continue
        overlap = (one & other).volume
        if overlap > TOUCHING:
            found.append(Clash(str(a), str(b), overlap))
    return sorted(found, key=lambda c: (-round(c.overlap, 1), c.a, c.b))
