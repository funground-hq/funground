"""A word becomes a shape whose capital letters are a true height in millimetres (FS-S-030, card SOL-25 split 3).

f.text_path() sets text by the canvas's current font, size and alignment, and text_size() is the font's em: the
height a font is designed in, from below the descenders to above the accents. A capital letter is about 0.7 of it,
and how much depends on the font, so f.text_size(12) gave capitals about 8.7 mm tall where the pages said 12 mm.

text_shape() measures the font's capital H and scales the word so a capital is the height asked for. It starts at
(0, 0), on its baseline, and leaves the canvas's text settings as they were: the same word gives the same shape
whatever the sketch drew before. The result is a PathBuilder, the same object svg_shape() and sketch_shape() give.
"""
from __future__ import annotations

from funground import api
from funground.paths import PathBuilder

MEASURE = 100.0          # the size the H is measured at: large, so the rounding in its outline is small


def text_shape(message, height, font=None, style: str = "normal", spacing: float = 1.0) -> PathBuilder:
    who = "solid.text_shape()"
    if isinstance(height, bool) or not isinstance(height, (int, float)) or not height > 0:
        raise ValueError(f"{who}: height is the capital letters' height in mm, a number above 0 (it is {height!r})")
    if isinstance(spacing, bool) or not isinstance(spacing, (int, float)) or not spacing > 0:
        raise ValueError(f"{who}: spacing is how far apart the lines are, 1 for usual, a number above 0 "
                         f"(it is {spacing!r})")
    text = str(message)
    if not text.strip():
        raise ValueError(f"{who}: there is no text to make a shape from (it is {message!r})")
    states = api.active_sketch()._states     # the text settings, kept and put back without drawing anything, so
    states.save()                             # it needs no window: f.saved_state() would record a push on the canvas
    try:
        if font is not None:
            api.text_font(font)
        api.text_style(style)
        api.text_size(MEASURE)
        api.text_leading(MEASURE * 1.25 * spacing)
        api.text_align("left", "baseline")
        capital = api.text_path("H", 0, 0).bounds()
        shape = api.text_path(text, 0, 0)
    finally:
        states.restore()
    if capital is None or capital[3] <= 0:
        raise ValueError(f"{who}: this font has no capital H to measure, so its letters' height is not known")
    return shape.scale(height / capital[3])
