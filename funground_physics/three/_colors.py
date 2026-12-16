"""Colours without FunGround (ADR-0024): the same names and forms f.color() takes, for a world running where FunGround is
not installed (a browser worker, a training server). When FunGround is installed, its own parser is used."""
from __future__ import annotations

from ._colornames import NAMED_COLORS


def parse(color) -> tuple[float, float, float, float]:
    """A colour as four numbers 0..1, by FunGround's rules: a name ("tomato", X11 names), "#rrggbb", "#rrggbbaa"
    (or 0x...), a tuple of 1-4 numbers 0..255 (grey; grey and alpha; r g b; r g b a), or an object with r, g, b
    (and a) from 0 to 255."""
    if hasattr(color, "r") and hasattr(color, "g") and hasattr(color, "b"):
        return color.r / 255, color.g / 255, color.b / 255, getattr(color, "a", 255) / 255
    if isinstance(color, str):
        key = color.strip().lower().replace(" ", "")
        if key in NAMED_COLORS:
            return tuple(v / 255 for v in NAMED_COLORS[key])
        digits = key[1:] if key.startswith("#") else key[2:] if key.startswith("0x") else None
        if digits is None or len(digits) not in (6, 8) or any(c not in "0123456789abcdef" for c in digits):
            raise ValueError(f"unknown colour {color!r}: use a name like 'tomato', a tuple like (255, 99, 71) "
                             "or a hex string like '#FF6347'")
        parts = [int(digits[i:i + 2], 16) for i in range(0, len(digits), 2)] + [255]
        return tuple(v / 255 for v in parts[:4])
    values = [float(v) for v in (color if isinstance(color, (tuple, list)) else (color,))]
    if len(values) == 1:
        values = values * 3
    elif len(values) == 2:
        values = [values[0]] * 3 + [values[1]]
    if len(values) == 3:
        values.append(255.0)
    if len(values) != 4:
        raise ValueError(f"a colour tuple has 1 to 4 numbers: {color!r}")
    return tuple(max(0.0, min(255.0, v)) / 255 for v in values)
