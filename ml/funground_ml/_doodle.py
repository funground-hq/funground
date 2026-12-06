"""The doodle model's part that is the same on a computer and in a page: the things it knows, how a picture becomes the
28 x 28 drawing it reads, and how its scores become an answer (S-414, D-207).

The model is a small network trained by funground on drawings from Google's Quick, Draw! (CC BY 4.0). Each drawing it
learnt from was 28 x 28 pixels: white ink on black, the drawing's longer side ``FIT`` pixels long and in the middle. So a
picture is made to look like that first:

1. **Ink.** Each pixel's ink is how dark it is: 1 - (0.299 red + 0.587 green + 0.114 blue) / 255. If more than half the
   picture is ink (the mean is over 0.5), the drawing is light on dark (or on a see-through picture, which reads as black),
   and the ink is turned round: 1 - ink.
2. **The drawing's box.** The smallest box holding every pixel whose ink is over ``INK``. No such pixel: nothing is drawn,
   and there is no answer.
3. **Fitting.** The box's longer side becomes ``FIT`` model pixels, and the box's middle the middle of the 28 x 28. One model
   pixel is ``cell`` picture pixels. It is read at ``step`` x ``step`` points (``step`` is ``cell`` rounded up, at least 1):
   point (i, s) of row or column i is at ``(i * step + s + 0.5) / step - 14`` model pixels from the middle, which is picture
   pixel ``floor(middle + that * cell)``; a point outside the picture has no ink. The model pixel is the most ink of its
   points, so a line thinner than a model pixel is kept whole.
4. **Softening.** Each model pixel becomes the larger of itself and half the mean of its four neighbours (up, down, left,
   right; none outside), which gives a line the soft edge the drawings it learnt from have.

Measured on 1,500 real Quick, Draw! drawings drawn as a learner draws them (a 560-pixel pad, pen 6), the model's first guess
is right 86 % of the time this way, the same as when the drawing's strokes are drawn again at 28 x 28 (spike 38).

Steps 1 to 4 run in numpy on a computer (``ink_picture``) and in JavaScript in a page (``doodleTensor`` in
funground-web's ``models-glue.js``): they must give the same numbers. Choosing the answer (``choose``) is here, for both.
"""
from __future__ import annotations

import math

# The 15 things, in the order of the model's scores. The model file's own metadata says the same (tests check it).
WORDS = ("apple", "baseball bat", "basketball", "clock", "compass", "cookie", "donut", "ladder", "mountain", "pizza",
         "rabbit", "soccer ball", "spider", "t-shirt", "wheel")
SIZE = 28            # the model reads a drawing 28 x 28 pixels
FIT = 24             # the drawing's longer side takes this many of them
# ml.doodle_shape's model (spike 39): 9 simple shapes, in the order of its scores, read with a longer side of 27 pixels.
SHAPE_WORDS = ("circle", "square", "triangle", "line", "star", "diamond", "zigzag", "squiggle", "rectangle")
SHAPE_FIT = 27
INK = 0.2            # a pixel darker than this belongs to the drawing's box


def ink_picture(rgba: bytes, width: int, height: int, fit: int = FIT):
    """The 28 x 28 drawing the model reads (a float32 numpy array, 0 paper to 1 ink), or None when nothing is drawn.

    *rgba* is opaque RGBA bytes, row by row from the top left (``Frame.rgba()``). Steps 1 to 4 of the module's text; *fit* is
    the model's own ``FIT`` (the doodle's 24, the shapes' 27).
    """
    import numpy as np

    pixels = np.frombuffer(rgba, np.uint8).reshape(height, width, 4).astype(np.float64)
    ink = 1 - (0.299 * pixels[:, :, 0] + 0.587 * pixels[:, :, 1] + 0.114 * pixels[:, :, 2]) / 255
    if ink.mean() > 0.5:
        ink = 1 - ink
    rows, columns = np.nonzero(ink > INK)
    if len(columns) == 0:
        return None
    left, right, top, bottom = columns.min(), columns.max() + 1, rows.min(), rows.max() + 1
    cell = max(right - left, bottom - top) / fit
    step = max(1, math.ceil(cell))
    offsets = (np.arange(SIZE * step) + 0.5) / step - SIZE / 2
    xs = np.floor((left + right) / 2 + offsets * cell).astype(np.int64)
    ys = np.floor((top + bottom) / 2 + offsets * cell).astype(np.int64)
    padded = np.pad(ink, 1)                                       # a point outside the picture reads the border of no ink
    read = padded[np.clip(ys, -1, height)[:, None] + 1, np.clip(xs, -1, width)[None, :] + 1]
    most = read.reshape(SIZE, step, SIZE, step).max(axis=(1, 3))
    around = np.pad(most, 1)
    neighbours = (around[:-2, 1:-1] + around[2:, 1:-1] + around[1:-1, :-2] + around[1:-1, 2:]) / 4
    return np.maximum(most, 0.5 * neighbours).astype(np.float32)


def drawing_pixels(drawing) -> bytes:
    """The 28 x 28 drawing the model read, as a picture's pixels for ``guess.drawing`` (spike 39): BGRA bytes, opaque, dark ink
    on white like the pad, each pixel grey ``round(255 * (1 - ink))``. *drawing* is its 784 numbers row by row (0 paper to 1
    ink), from ``ink_picture`` on a computer or from the page in Play."""
    pixels = bytearray()
    for ink in drawing:
        grey = round(255 * (1 - min(1.0, max(0.0, float(ink)))))
        pixels += bytes((grey, grey, grey, 255))
    return bytes(pixels)


def choose(scores, k: int, words=WORDS) -> list[tuple[str, float]] | None:
    """The *k* likeliest things for the model's *scores* (0 to 1, adding up to 1; 15 for ``WORDS``, or one for each of the
    *words* given), likeliest first (a tie keeps the order of *words*): a list of (thing, score). None when every score is 0, which is how a page says nothing is drawn."""
    if len(scores) != len(words):
        raise ValueError(f"the doodle model gives {len(words)} scores, not {len(scores)}")
    values = [float(v) for v in scores]
    if not any(values):
        return None
    ranked = sorted(range(len(words)), key=lambda i: (-values[i], i))
    return [(words[i], values[i]) for i in ranked[:k]]
