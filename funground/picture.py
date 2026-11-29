"""Picture: off-screen drawing surfaces (story S-052, contract P1-P3).

A Picture owns a private Sketch, drawn through its own CairoRenderer onto a persistent
Cairo surface that starts transparent and is never cleared between frames - unlike the
window, nothing about a Picture resets on its own. Drawing calls accumulate as IR ops in
the inner sketch's frame, exactly as they do for the main sketch; they are rendered onto
the picture's persistent surface only when the picture is *flushed*: drawn with
``f.image()``/``g.image()``, saved, or used as another picture's source. Flushing keeps
the persistent Cairo context's Save depth and base (HiDPI) matrix from one call to the
next (``CairoRenderer.draw_batch``), so a picture's transform, clip and push/pop nesting
carry across flushes the same way its pixels do.
"""
from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Iterable
from typing import Any, Protocol, runtime_checkable

from . import ir
from ._options import SaveText
from .platform.base import InputState
from .renderers.cairo2d import CairoRenderer, mask_pixels
from .sketch import Sketch

# contract P2: the drawing vocabulary exposed as picture methods, forwarded to the inner
# Sketch as-is. Window-only functions (size, run, input, frame_count, cursor, ...) and pure
# helpers (random, noise, lerp, radians, bezier_point, ...) are deliberately left out; g.save
# and g.image are real Picture methods (below), not forwarded, because their behaviour differs
# from the main sketch's (they write/draw immediately rather than queuing).
ALLOWED_METHODS = frozenset({
    # style
    "fill", "no_fill", "stroke", "no_stroke", "stroke_width",
    "stroke_cap", "stroke_join", "miter_limit", "stroke_dash", "no_dash",
    "no_smooth", "smooth",
    "blend_mode", "opacity", "shadow", "no_shadow", "color_mode", "tint", "no_tint", "erase", "no_erase",
    # drawing
    "background", "clear",
    "rect_mode", "ellipse_mode", "image_mode",
    "circle", "ellipse", "rect", "line", "point", "square", "triangle", "quad", "polygon", "arc",
    # text
    "text", "text_align", "text_ascent", "text_descent", "text_leading", "text_box", "text_path", "text_on_path",
    "text_width", "text_size", "load_font", "text_font", "text_style",
    "text_tracking", "text_features", "font_variations", "text_fallback", "system_font",
    # transforms and the state stack
    "translate", "rotate", "scale", "shear_x", "shear_y", "apply_matrix", "reset_matrix",
    "push", "pop", "saved_state",
    # shapes, paths and clipping
    "begin_shape", "vertex", "bezier_vertex", "quadratic_vertex", "curve_vertex",
    "begin_contour", "end_contour", "curve_tightness", "end_shape",
    "bezier", "curve", "curve_point", "curve_tangent",   # curve_* use the picture's curve_tightness
    "path", "draw_path", "clip", "no_clip",
    # S-079 pixels (contract P7, P8); the buffer itself is the ``pixels`` property below
    "get", "set", "load_pixels", "update_pixels",
    # S-080 filters (contract P10); copy, resize and mask are real Picture methods below
    "filter",
})

# contract P3: a Clear op (background() or clear()) that fully replaces every pixel - opaque
# (alpha 255) or fully transparent - makes everything before it irrelevant to how the picture
# looks from here on, so it is safe to drop the history there. A partly transparent background
# is not enough on its own (what showed through underneath still matters) and does not reset it.
_HISTORY_RESET_ALPHAS = (0, 255)
HISTORY_LIMIT = 10_000

# S-258: a layer shown this many times in a row with no change gives up its full surface and keeps only the
# box that holds its pixels (_Resting). Long enough that a layer redrawn every few frames never rests.
LAYER_REST_SHOWS = 10
# S-267: how many layer pixels may rest in one show (one 1080p layer, or 16 at 400 x 300). Layers that fell idle
# together rest over a few frames, so no frame stalls, and a sketch that makes many layers a frame still keeps up.
LAYER_REST_PIXELS = 2_000_000
# What stays in a picture's Cairo context after the op, unless a push() around it ends. A layer that had
# one outside any push() cannot give its context up, so it never rests.
_KEEPS_CONTEXT_STATE = (ir.Concat, ir.ClipPath, ir.SetAntialias)


def _resets_history(op: ir.Op) -> bool:
    return isinstance(op, ir.Clear) and op.color.a in _HISTORY_RESET_ALPHAS


@runtime_checkable
class FrameSource(Protocol):
    """Something that f.image() draws as its latest picture, such as a camera (contract I4; ADR-007, S-247).

    The core defines this and a library satisfies it, so the core never imports the library. ``_current_picture()``
    gives the Picture to draw, or None when there is nothing to draw yet."""

    def _current_picture(self) -> Picture | None: ...


@dataclass(frozen=True, slots=True)
class Snapshot:
    """A frozen copy of a picture at one moment.

    funground makes one for you when you draw a picture with image() or save it, so that drawing on the
    picture later cannot change what was already drawn. You do not make one yourself.

    It holds the picture's name and version, its pixels (as bytes, blue, green, red and alpha for each
    pixel, in the layout that Cairo uses), its size in pixels and in logical units, its scale, and its
    drawing history (the drawing steps since the last opaque background() or clear, or None when only the
    pixels are known).

    See also: Picture
    """

    name: str
    version: int
    pixels: bytes                  # physical BGRA premultiplied bytes (Cairo's ARGB32 layout), or a writable buffer for the screen (S-258)
    phys_width: int
    phys_height: int
    scale: float
    logical_width: int
    logical_height: int
    history: tuple | None          # ops since the last opaque background/clear, or None ("pixels only")


@dataclass(frozen=True, slots=True)
class _Resting:
    """A resting layer (S-258): the box of its surface that holds pixels, and all it takes to rebuild the surface."""

    snapshot: Snapshot             # the box alone, for painting; empty (0 x 0) when the layer has no pixels
    left: int                      # where the box sits, in physical pixels
    top: int
    phys_width: int                # the full surface
    phys_height: int


def _visible_box(bgra: Any, width: int, height: int) -> tuple[int, int, int, int]:
    """(left, top, right, bottom) of the pixels that are not fully see-through, or all 0 when there are none.

    A see-through pixel is four zero bytes, as colours are stored multiplied by their alpha. A blank row is found by
    comparing it whole, and in the other rows only what lies outside the box so far is looked at (S-267: a rest
    happens during a frame, and stripping 8 MB of zero bytes took 26 ms)."""
    stride = width * 4
    data = bytes(bgra)
    blank = bytes(stride)
    rows = [y for y in range(height) if not data.startswith(blank, y * stride)]
    if not rows:
        return 0, 0, 0, 0
    left, right = width, 0
    for y in rows:
        start = y * stride
        before = data[start:start + left * 4]
        left = (len(before) - len(before.lstrip(b"\0"))) // 4
        after = data[start + right * 4:start + stride]
        right += (len(after.rstrip(b"\0")) + 3) // 4
    return left, rows[0], right, rows[-1] + 1


def rest_idle_layers(layers: Iterable["Picture"]) -> None:
    """Let layers that have been idle long enough rest, at most LAYER_REST_PIXELS of them in one show.

    This comes before a show, not during it: a show's ops hold the live surfaces that a rest gives up."""
    room = LAYER_REST_PIXELS
    for layer in layers:
        if room <= 0:
            return
        if layer._ready_to_rest():
            room -= layer._rest()


class _PictureBacking:
    """A minimal Platform for a Picture's inner Sketch (contract P1): reports the owning

    window's backing scale and never opens a real window; every other Platform method is
    either unused (window-only Sketch methods are not exposed on a Picture) or a no-op."""

    def __init__(self, backing_scale: float) -> None:
        self._scale = backing_scale

    @property
    def backing_scale(self) -> float:
        return self._scale

    def open_window(self, width, height, title):
        raise RuntimeError("a Picture never opens a window")

    def open_full_screen(self, title):
        raise RuntimeError("a Picture never opens a window")

    def set_cursor(self, kind):
        pass

    def start(self):
        pass

    def poll(self):
        return True

    def events(self):
        return []

    def input_state(self):
        return InputState()

    def key_down(self, key):
        return False

    def present(self, pixels):
        pass

    def tick(self, fps):
        return 0.0

    def capture(self):
        raise RuntimeError("a Picture is not captured directly")

    def close(self):
        pass


class Picture:
    """A surface that you can draw on and then draw onto the canvas, save, copy or use as a mask.

    You get one from f.create_graphics(width, height) (an empty, see-through canvas), f.layer(name) (a
    layer that sits over the canvas), f.load_image(path) (a picture file), f.load_svg(path) (a vector
    file), f.get(x, y, w, h) (a copy of part of the canvas) and sound.spectrogram() (a picture of a sound).

    A picture has its own state and its own transform, and nothing about it is cleared between frames. It
    starts see-through. Draw on it with the same commands as f.: fill, stroke, circle, rect, line, text,
    push, pop, translate, rotate, scale, begin_shape, path, clip, background, clear, get, set, filter and
    so on. For example, g.circle(50, 50, 20) draws on the picture g. Window-only commands such as size(),
    run() and cursor(), and plain helpers such as random() and noise(), are not on a picture.

    The picture's width and height, in pixels, are g.width and g.height. Its name is g.name.

    A layer made by f.layer() is a picture too. Use it with with: everything drawn inside the block goes to
    the layer.

    Example:
        import funground as f

        f.size(400, 300)
        f.background("white")
        g = f.create_graphics(100, 100)
        g.fill("tomato")
        g.circle(50, 50, 80)
        f.image(g, 10, 10)
        f.image(g, 140, 10, 50, 50)    # the same picture, smaller

    See also: create_graphics, layer, load_image, image, copy, save
    """

    def __init__(self, width: int, height: int, backing_scale: float, name: str) -> None:
        self.width = width
        self.height = height
        self.name = name
        self._scale = backing_scale
        self._sketch = Sketch(platform=_PictureBacking(backing_scale), renderer=CairoRenderer())
        self._sketch.width = width
        self._sketch.height = height
        self._sketch._has_window = True
        pw, ph = round(width * backing_scale), round(height * backing_scale)
        self._sketch._renderer.attach(pw, ph, backing_scale)
        # Fixed once, forever: g.reset_matrix() returns to this (contract P2), not to whatever
        # the transform happens to be at the start of a later flush.
        self._sketch._renderer._base_matrix = self._sketch._renderer._ctx.get_matrix()
        self._sketch._render_hook = self._flush_ops    # reading pixels draws what is recorded first (S-079)
        self._persistent_depth = 0
        self._version = 0
        self._history: list[ir.Op] | None = []     # [] to start: a fresh, transparent picture
        self._save_stack: list[bool] = []             # push()es not yet popped, over the picture's whole life (True = a layer block's own)
        self._snapshot_cache: dict[int, Snapshot] = {}
        self._resting: _Resting | None = None      # S-258: set while a layer has given up its surface
        self._quiet_shows = 0                      # S-258: shows in a row with no change
        self._last_shown = -1                      # S-258: the version the last show had
        self._context_state_kept = False           # S-258: see _KEEPS_CONTEXT_STATE
        self._layer_owner: Sketch | None = None    # S-095 (F16): the canvas sketch that made this layer
        self._layer_name: str | None = None

    @classmethod
    def from_pixels(cls, width: int, height: int, bgra: bytes, name: str) -> "Picture":
        """Make a picture from decoded image pixels.

        f.load_image() uses it. You do not need to call it.

        Arguments:
            width, height: the size of the image in pixels.
            bgra: the pixels as bytes: blue, green, red and alpha for each pixel, with the colour already multiplied by the alpha.
            name: the name for the picture.

        Returns:
            a new Picture whose scale is 1.

        Raises:
            RuntimeError: if bgra is not the right length for the size.

        See also: copy
        """
        pic = cls(width, height, 1.0, name)
        surface = pic._sketch._renderer.surface
        if surface.get_stride() != width * 4 or len(bgra) != width * height * 4:
            raise RuntimeError("image pixels do not fit the picture's surface")
        surface.flush()
        surface.get_data()[:] = bgra
        surface.mark_dirty()
        pic._history = None
        return pic

    def __repr__(self) -> str:
        return f"<Picture {self.width} x {self.height}>"

    # ------------------------------------------------------------ layers (S-095, contract F16)
    def __enter__(self) -> "Picture":
        """``with f.layer("sky") as sky:`` - drawing in the block goes to this picture (a layer only)."""
        owner = self._layer_owner
        if owner is None:
            raise TypeError("only a layer can be used with 'with'. Make one with f.layer(\"name\"); "
                            "to draw on a picture from f.create_graphics(), call its methods, e.g. g.circle(...)")
        owner._enter_layer(self)
        self._sketch._push_layer_block()     # each block starts from a fresh transform and leaves no state behind
        self._sketch.reset_matrix()
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        owner = self._layer_owner
        if owner is not None and owner._layer_open is self:
            self._sketch.pop()
            owner._layer_open = None
        return False

    def __getattr__(self, name: str):
        if name in ALLOWED_METHODS:
            return getattr(self._sketch, name)
        raise AttributeError(
            f"a Picture has no {name!r}. It draws with the same commands as f. - fill, circle, "
            "text, push/pop, transforms, paths, clip, image, save and so on - but not "
            "window-only functions like size()/run()/cursor() or pure helpers like random()/noise()."
        )

    @property
    def pixels(self) -> bytearray | None:
        """The colour of every pixel, after load_pixels().

        It is a list of numbers, four for each pixel (red, green, blue, alpha, each from 0 to 255), row by row
        from the top left. Change the numbers, then call update_pixels() to put them back on the picture.

        Returns:
            the numbers, or None before g.load_pixels() has been called.

        Example:
            import funground as f

            f.size(400, 300)
            f.background("white")
            g = f.create_graphics(10, 10)
            g.background("white")
            g.load_pixels()
            g.pixels[0] = 0    # no red in the first pixel
            g.update_pixels()
            f.image(g, 100, 100, 100, 100)    # drawn bigger

        See also: copy, mask
        """
        return self._sketch.pixels

    @pixels.setter
    def pixels(self, value) -> None:
        self._sketch.pixels = value

    # ------------------------------------------------------------ flushing (contract P2)
    def _flush(self) -> None:
        """Render whatever has been drawn since the last flush onto the persistent surface."""
        self._sketch._flush_pixel_patch()          # waiting g.set() calls become their one Pixels op
        self._flush_ops()

    def _flush_ops(self) -> None:
        self._wake()
        frame = self._sketch.frame
        if not frame:
            return
        ops = frame.ops
        self._update_history(ops)
        renderer = self._sketch._renderer
        self._persistent_depth = renderer.draw_batch(renderer._ctx, frame, self._persistent_depth)
        frame.clear()
        self._version += 1
        self._snapshot_cache.clear()

    def _update_history(self, ops: tuple) -> None:
        for op in ops:
            if isinstance(op, _KEEPS_CONTEXT_STATE) and not self._save_stack:
                self._context_state_kept = True
            if isinstance(op, ir.Pixels):
                self._history = None               # raster writes cannot be replayed as vectors (P7)
            elif _resets_history(op):
                # A reset inside a learner's open push() would leave its pop() unmatched (and lose the transform
                # the push() was guarding), so history stops until a reset with no push() open; files use pixels.
                # A reset inside only a layer block's own implicit push is safe: the block reset the matrix and
                # nothing else is open, so history restarts with that Save, so the block's Restore is matched.
                if not self._save_stack:
                    self._history = [op]
                elif self._save_stack == [True]:
                    self._history = [ir.Save(layer_block=True), ir.ResetMatrix(), op]
                else:
                    self._history = None
            elif self._history is not None:
                self._history.append(op)
            if isinstance(op, ir.Save):
                self._save_stack.append(op.layer_block)
            elif isinstance(op, ir.Restore) and self._save_stack:
                self._save_stack.pop()
        # else: still unavailable, and nothing in this batch resumed collecting.
        if self._history is not None and len(self._history) > HISTORY_LIMIT:
            self._history = None

    def _snapshot(self) -> Snapshot:
        self._flush()
        cached = self._snapshot_cache.get(self._version)
        if cached is not None:
            return cached
        renderer = self._sketch._renderer
        pixels = renderer.pixels()
        snap = Snapshot(
            name=self.name, version=self._version,
            pixels=bytes(pixels.data), phys_width=pixels.width, phys_height=pixels.height,
            scale=self._scale, logical_width=self.width, logical_height=self.height,
            history=None if self._history is None else tuple(self._history),
        )
        self._snapshot_cache[self._version] = snap
        return snap

    # ------------------------------------------------------------ resting layers (S-258)
    def _for_showing(self) -> tuple[Snapshot, float, float]:
        """What to paint for this layer on the way to the screen, and where (logical).

        The result is used at once and never kept, so it can be the live surface and needs no copy. It has no
        history: only files replay a layer, and they use _snapshot(). A resting layer paints only its box."""
        self._sketch._flush_pixel_patch()
        if self._resting is None or self._sketch.frame:
            self._flush_ops()
            self._quiet_shows = self._quiet_shows + 1 if self._version == self._last_shown else 0
            self._last_shown = self._version
            pixels = self._sketch._renderer.pixels()
            return (Snapshot(self.name, self._version, pixels.data, pixels.width, pixels.height, self._scale,
                             self.width, self.height, None), 0.0, 0.0)
        resting = self._resting
        return resting.snapshot, resting.left / self._scale, resting.top / self._scale

    def _ready_to_rest(self) -> bool:
        """Whether this layer is idle and can give up its surface: awake, unchanged, and holding no context state."""
        self._sketch._flush_pixel_patch()
        return (self._resting is None and self._quiet_shows >= LAYER_REST_SHOWS and not self._sketch.frame
                and not self._save_stack and not self._context_state_kept)

    def _rest(self) -> int:
        """Keep only the box that holds pixels, and give up the surface and its context. Returns the pixels looked at."""
        renderer = self._sketch._renderer
        pixels = renderer.pixels()
        left, top, right, bottom = _visible_box(pixels.data, pixels.width, pixels.height)
        stride = pixels.width * 4
        box = bytearray().join(pixels.data[y * stride + left * 4:y * stride + right * 4] for y in range(top, bottom))
        wide, high = right - left, bottom - top
        self._resting = _Resting(
            Snapshot(self.name, self._version, box, wide, high, self._scale, wide / self._scale, high / self._scale,
                     None),
            left, top, pixels.width, pixels.height)
        self._snapshot_cache.clear()
        renderer.attach(0, 0)
        return pixels.width * pixels.height

    def _wake(self) -> None:
        """Rebuild the full surface of a resting layer: anything but showing it needs the whole picture."""
        resting = self._resting
        if resting is None:
            return
        self._resting = None
        self._quiet_shows = 0
        renderer = self._sketch._renderer
        renderer.attach(resting.phys_width, resting.phys_height, self._scale)
        surface = renderer.surface
        surface.flush()
        data = surface.get_data()
        box = resting.snapshot
        row = box.phys_width * 4
        for y in range(box.phys_height):
            at = (resting.top + y) * surface.get_stride() + resting.left * 4
            data[at:at + row] = box.pixels[y * row:(y + 1) * row]
        surface.mark_dirty()

    # ------------------------------------------------------------ copy, resize, mask (contract P9)
    def copy(self) -> "Picture":
        """Make a new picture with the same pixels and drawing history.

        Changing one picture never changes the other. The copy starts with the default drawing state and
        transform, like any new picture.

        Returns:
            a new Picture.

        Example:
            import funground as f

            f.size(400, 300)
            f.background("white")
            g = f.create_graphics(100, 100)
            g.fill("tomato")
            g.circle(50, 50, 80)
            h = g.copy()
            h.background("black")    # g is not changed
            f.image(g, 20, 20)
            f.image(h, 140, 20)

        See also: resize, mask
        """
        snap = self._snapshot()
        other = Picture(self.width, self.height, self._scale, self._sketch._next_graphics_name())
        other._sketch._name_root = self._sketch._name_root
        other._write_pixels(snap.pixels)
        other._history = None if self._history is None else list(self._history)
        return other

    def _masked_copy(self, mask: bytes, mask_width: int, mask_height: int) -> "Picture":
        """A new picture with this one's size and scale, each pixel multiplied by a mask (private; funground-ml's ``ml.person``).

        *mask* is ``mask_width * mask_height`` bytes, one per pixel, stretched smoothly over the whole picture: 0 makes a
        pixel see-through, 255 leaves it as it is, and the numbers between give soft edges. The colours are multiplied
        with the alpha, as the picture's pixels are stored (premultiplied), so a half-see-through pixel has half the
        colour and half the alpha. This picture is not changed. Unlike ``mask()`` it needs no other picture, uses
        no pygame, and does its work in Cairo, so it is quick in a web page too.
        """
        snap = self._snapshot()
        other = Picture(self.width, self.height, self._scale, self._sketch._next_graphics_name())
        other._sketch._name_root = self._sketch._name_root
        other._write_pixels(mask_pixels(snap.pixels, snap.phys_width, snap.phys_height, mask, mask_width, mask_height))
        other._history = None
        return other

    def resize(self, width: int, height: int) -> None:
        """Change the size of the picture, in place, scaling its pixels smoothly.

        Put a 0 for one side to keep the shape of the picture. The drawing history is dropped. The transform,
        the clip and any open push() start again.

        Arguments:
            width, height: the new size in pixels, whole numbers. One of them may be 0 to keep the shape. Both may not be 0.

        Raises:
            ValueError: if a side is not a whole number, is negative, or both are 0.

        Example:
            import funground as f

            f.size(400, 300)
            photo = f.load_image("photo.jpg")    # a file next to your sketch
            photo.resize(200, 0)    # 200 wide, with the height to match
            f.image(photo, 0, 0)

        See also: copy, mask
        """
        from . import imaging

        w, h = _size(width, "width"), _size(height, "height")
        if w < 0 or h < 0:
            raise ValueError("g.resize(): width and height cannot be negative")
        if w == 0 and h == 0:
            raise ValueError("g.resize(): give a width, a height, or both (a 0 keeps the shape)")
        if w == 0:
            w = max(1, round(self.width * h / self.height))
        elif h == 0:
            h = max(1, round(self.height * w / self.width))
        snap = self._snapshot()
        pw, ph = max(1, round(w * self._scale)), max(1, round(h * self._scale))
        out = imaging.resize_bgra(snap.pixels, snap.phys_width, snap.phys_height, pw, ph)
        sketch = self._sketch
        sketch._states.unwind()
        self.width = sketch.width = w
        self.height = sketch.height = h
        renderer = sketch._renderer
        renderer.attach(pw, ph, self._scale)
        renderer._base_matrix = renderer._ctx.get_matrix()
        self._persistent_depth = 0
        if not sketch._smooth:
            sketch._append(ir.SetAntialias(False))
        self._write_pixels(out)
        self._history = None

    def mask(self, other: "Picture") -> None:
        """Make this picture see-through where another picture is see-through, in place.

        Each pixel's alpha is multiplied by the alpha of the other picture, which is scaled to this picture's
        size first. Only how see-through the mask is matters, not its colours. Draw a shape on a see-through picture to use it as a stencil.

        Arguments:
            other: the Picture to use as the mask.

        Raises:
            TypeError: if other is not a Picture.

        Example:
            import funground as f

            f.size(400, 300)
            f.background("white")
            photo = f.load_image("photo.jpg")    # a file next to your sketch
            stencil = f.create_graphics(photo.width, photo.height)
            stencil.circle(photo.width / 2, photo.height / 2, photo.height)
            photo.mask(stencil)    # now it is a circle
            f.image(photo, 100, 50)

        See also: copy, image
        """
        from . import imaging

        if not isinstance(other, Picture):
            raise TypeError(f"g.mask() needs a picture, not {type(other).__name__}")
        snap = self._snapshot()
        osnap = other._snapshot()
        scaled = imaging.resize_bgra(osnap.pixels, osnap.phys_width, osnap.phys_height,
                                     snap.phys_width, snap.phys_height)
        self._write_pixels(imaging.mask_bgra(snap.pixels, scaled[3::4]))
        self._history = None

    def remove_color(self, color: Any, tolerance: int = 40, tidy: bool = False,
                     at: tuple[float, float] | None = None) -> None:
        """Make every pixel that is close to a colour see-through, in place.

        A pixel is close when its red, green and blue each differ from the colour by at most the tolerance.
        Draw something behind the picture and it shows through. Use it with a green cloth, a blue wall or a
        flat background. Pixels that are kept are not changed, and pixels that are already see-through stay
        see-through. The drawing history is dropped.

        The cut-out can leave specks (bits of the background that look like you) and holes (bits of you that look
        like the background). With tidy=True only one connected part is kept, the largest, and its holes are filled
        with the picture's own colours. With at=(x, y) the part that contains that point is kept instead.

        Arguments:
            color: the colour to remove, in one argument: a name, a hex string, a grey number or (red, green, blue), read as fill() reads it.
            tolerance: how different a colour may be and still go, from 0 (exactly this colour) to 255 (every colour). It is 40 at first.
            tidy: True to keep one connected part and fill its holes. It is False at first.
            at: a point (x, y) on the part to keep, in pixels of this picture. It implies tidy=True. It is None at first.

        Returns:
            None. The picture itself is changed.

        Raises:
            TypeError: if tidy is not True or False.
            ValueError: if the tolerance is not a whole number from 0 to 255, or if at is not a point, is outside the picture, or is on a pixel that is see-through after the removal.

        Example:
            import funground as f

            f.size(400, 300)
            f.background("white")
            g = f.create_graphics(100, 100)
            g.background("lime")
            g.fill("tomato")
            g.circle(50, 50, 60)
            g.remove_color("lime", tolerance=60)    # only the red circle is left
            f.image(g, 150, 100)

        See also: remove_background, mask, filter
        """
        from . import imaging

        tolerance = imaging.check_tolerance(tolerance, "g.remove_color()")
        point = imaging.check_at(at, self.width, self.height, "g.remove_color()")
        tidy = self._check_tidy(tidy, "g.remove_color()")
        c = self._sketch.read_color(color)              # as fill() reads it, under the colour mode
        snap = self._snapshot()
        out = imaging.remove_matching_bgra(snap.pixels, snap.phys_width, snap.phys_height, tolerance,
                                           color=(c.red, c.green, c.blue))
        if tidy or point is not None:
            out = self._tidied(snap, out, point, "g.remove_color()")
        self._write_pixels(out)
        self._history = None

    def remove_background(self, empty: "Picture", tolerance: int = 30, tidy: bool = False,
                          at: tuple[float, float] | None = None) -> None:
        """Make every pixel that looks the same as an empty picture see-through, in place.

        Take a picture of the room with nobody in it, then compare each new picture with it. A pixel is the
        same when its red, green and blue each differ from the same pixel of the empty picture by at most the
        tolerance. What is left is whatever changed, such as you. Pixels that are kept are not changed. The
        drawing history is dropped.

        A camera leaves specks (bits of the room that changed) and holes (bits of you that look like the room).
        With tidy=True only one connected part is kept, the largest, and its holes are filled with the picture's
        own colours. With at=(x, y), a point on you, the part that contains that point is kept instead.

        Arguments:
            empty: a Picture of the same size, showing only the background.
            tolerance: how different a pixel may be and still count as the same, from 0 to 255. It is 30 at first. A camera flickers a little, so 0 rarely works.
            tidy: True to keep one connected part and fill its holes. It is False at first.
            at: a point (x, y) on the part to keep, in pixels of this picture. It implies tidy=True. It is None at first.

        Returns:
            None. The picture itself is changed.

        Raises:
            TypeError: if empty is not a Picture, or if tidy is not True or False.
            ValueError: if the tolerance is not a whole number from 0 to 255, if empty has a different size, or if at is not a point, is outside the picture, or is on a pixel that is see-through after the removal.

        Example:
            import funground as f

            f.size(400, 300)
            f.background("white")
            empty = f.create_graphics(100, 100)
            empty.background("navy")
            now = empty.copy()
            now.fill("gold")
            now.circle(50, 50, 40)
            now.remove_background(empty)    # only the gold circle is left
            f.image(now, 150, 100)

        See also: remove_color, mask, filter
        """
        from . import imaging

        if not isinstance(empty, Picture):
            raise TypeError(f"g.remove_background() needs a picture of the empty background, not {type(empty).__name__}")
        tolerance = imaging.check_tolerance(tolerance, "g.remove_background()")
        if (self.width, self.height) != (empty.width, empty.height):
            raise ValueError(f"g.remove_background(): the empty picture is {empty.width} x {empty.height} but this "
                             f"picture is {self.width} x {self.height}. They must be the same size")
        snap = self._snapshot()
        esnap = empty._snapshot()
        empty_pixels = esnap.pixels
        if (esnap.phys_width, esnap.phys_height) != (snap.phys_width, snap.phys_height):     # the same size, another scale
            empty_pixels = imaging.resize_bgra(esnap.pixels, esnap.phys_width, esnap.phys_height,
                                               snap.phys_width, snap.phys_height)
        point = imaging.check_at(at, self.width, self.height, "g.remove_background()")
        tidy = self._check_tidy(tidy, "g.remove_background()")
        out = imaging.remove_matching_bgra(snap.pixels, snap.phys_width, snap.phys_height, tolerance,
                                           empty_bgra=empty_pixels)
        if tidy or point is not None:
            out = self._tidied(snap, out, point, "g.remove_background()")
        self._write_pixels(out)
        self._history = None

    @staticmethod
    def _check_tidy(tidy: Any, name: str) -> bool:
        if not isinstance(tidy, bool):
            raise TypeError(f"{name}: tidy must be True or False, not {type(tidy).__name__}")
        return tidy

    def _tidied(self, snap: Snapshot, removed: bytes, point: tuple[float, float] | None, name: str) -> bytes:
        """The cut-out with one part kept and its holes filled (the logical point becomes a physical pixel)."""
        from . import imaging

        at = None
        if point is not None:
            at = (min(snap.phys_width - 1, int(point[0] * snap.scale)),
                  min(snap.phys_height - 1, int(point[1] * snap.scale)))
        return imaging.tidy_bgra(snap.pixels, removed, snap.phys_width, snap.phys_height, at, name)

    def outline(self, points: int = 80) -> list[tuple[float, float]]:
        """Give the border of the part you can see as a list of points, to draw, drag and clip with.

        The part is the largest connected group of pixels that are more than half opaque, so use it after
        remove_background or remove_color, best with tidy=True. The points are spread evenly along the border,
        in order round the part, in pixels of this picture. Pass the list to f.path().polygon() to draw it, or
        make a path of it for f.clip(). Move a point and the shape changes. A picture with nothing to see gives
        an empty list. The picture is not changed.

        Arguments:
            points: the most points to give, a whole number of 3 or more. It is 80 at first. A small shape may give fewer.

        Returns:
            A list of (x, y) tuples.

        Raises:
            ValueError: if points is not a whole number of 3 or more.

        Example:
            import funground as f

            f.size(400, 300)
            f.background("white")
            g = f.create_graphics(100, 100)
            g.fill("tomato")
            g.circle(50, 50, 60)
            shape = g.outline(points=12)    # 12 points round the circle
            f.translate(150, 100)
            f.draw_path(f.path().polygon(shape))

        See also: remove_background, remove_color, mask
        """
        from . import imaging

        points = imaging.check_outline_points(points, "g.outline()")
        snap = self._snapshot()
        border = imaging.outline_bgra(snap.pixels, snap.phys_width, snap.phys_height, points)
        return [(x / snap.scale, y / snap.scale) for x, y in border]

    def _write_pixels(self, bgra: bytes) -> None:
        """Put premultiplied BGRA (this picture's physical size) on the surface; a new version."""
        self._wake()
        surface = self._sketch._renderer.surface
        surface.flush()
        surface.get_data()[:] = bgra
        surface.mark_dirty()
        self._version += 1
        self._snapshot_cache.clear()

    # ------------------------------------------------------------ image() (contract P3)
    def image(self, picture: "Picture", x: float, y: float,
              width: float | None = None, height: float | None = None,
              sx: float | None = None, sy: float | None = None,
              sw: float | None = None, sh: float | None = None) -> None:
        """Draw another picture onto this one, the same as f.image() does on the canvas.

        You can give a box to fit it in, and a part of the picture to use. It uses this picture's current
        transform, clip, blend mode and opacity.

        Arguments:
            picture: the Picture to draw. It cannot be this picture.
            x, y: where to put it (the top left corner, unless image_mode() says otherwise).
            width, height: the size to draw it, in pixels. They are the picture's own size if left out.
            sx, sy, sw, sh: the part of the picture to use, as a box in its own pixels. Give all four or none.

        Raises:
            TypeError: if picture is not a Picture.
            ValueError: if picture is this picture, if only some of sx, sy, sw and sh are given, or if sw or sh is 0 or less.

        Example:
            import funground as f

            f.size(400, 300)
            g = f.create_graphics(200, 200)
            g.background("white")
            stamp = f.create_graphics(40, 40)
            stamp.fill("gold")
            stamp.circle(20, 20, 36)
            g.image(stamp, 50, 50)    # a small picture drawn on a bigger one
            f.image(g, 100, 50)

        See also: copy, save
        """
        draw_image(self._sketch, picture, x, y, width, height, sx, sy, sw, sh)

    # ------------------------------------------------------------ save() (contract P2)
    def save(self, path: str, *, text: SaveText = "live") -> None:
        """Write the picture to a file straight away.

        The file type comes from the name. A PNG file gets the picture's pixels. A PDF or SVG file replays the
        drawing as shapes when it can. It cannot when the picture drew more than 10 000 things since its last
        opaque background or clear, or when its pixels were changed directly. Then the pixels are put in the
        file as an image instead, so saving never fails for being too big. A DXF file holds only the lines, in
        millimetres, for a laser cutter (as f.save() says); it has no pixels to fall back on, so then it is an
        error.

        Arguments:
            path: the file name, such as "art.png", "art.pdf", "art.svg" or "box.dxf".
            text: for PDF and SVG files only. "live" keeps text as text. "shapes" draws every letter as a shape. It is "live" at first.

        Example:
            import funground as f

            f.size(400, 300)
            f.background("white")
            g = f.create_graphics(200, 200)
            g.fill("tomato")
            g.circle(100, 100, 150)
            g.save("circle.png")    # writes a new file
            f.image(g, 100, 50)

        See also: copy, image
        """
        from .export import save_picture

        snap = self._snapshot()
        pixels = self._sketch._renderer.pixels()
        save_picture(pixels, snap.history, self.width, self.height, path, text)


def draw_image(target: Sketch, picture: Any, x: float, y: float,
                width: float | None = None, height: float | None = None,
                sx: float | None = None, sy: float | None = None,
                sw: float | None = None, sh: float | None = None) -> None:
    """The shared body of ``f.image()`` and ``Picture.image()`` (contract P3).

    *target* is whichever Sketch is issuing the call - the main sketch for ``f.image()``, or
    a picture's own inner sketch for ``g.image()`` - so the current transform, clip,
    blend_mode and opacity are always the *caller's*, never the source picture's.

    A camera (contract I4) is drawn as its latest frame, which is one picture of its own; before the first frame
    nothing is drawn.
    """
    if isinstance(picture, FrameSource):
        picture = picture._current_picture()
        if picture is None:
            return
    if not isinstance(picture, Picture):
        raise TypeError(
            f"f.image() needs a picture made with f.create_graphics(), not {type(picture).__name__} "
            "(or an image file loaded with f.load_image())"
        )
    if picture._sketch is target:
        raise ValueError("f.image(): a picture cannot be drawn onto itself")
    given = [v is not None for v in (sx, sy, sw, sh)]
    if any(given) and not all(given):
        raise ValueError("f.image(): to draw part of a picture give all four of sx, sy, sw and sh")
    part = all(given)
    if part:
        sx, sy, sw, sh = (_number(v, n) for v, n in zip((sx, sy, sw, sh), ("sx", "sy", "sw", "sh")))
        if sw <= 0 or sh <= 0:
            raise ValueError("f.image(): sw and sh must be above 0")
    snap = picture._snapshot()
    if part:
        w = sw if width is None else float(width)         # contract P6: the box is sw x sh by default
        h = sh if height is None else float(height)
    else:
        w = picture.width if width is None else float(width)
        h = picture.height if height is None else float(height)
    style = target.style
    if style.image_mode == "corners":           # contract F10: (x, y) and the opposite corner
        if width is None or height is None:
            raise ValueError("f.image() in image_mode('corners') needs both width and height: "
                             "the opposite corner, as image(picture, x1, y1, x2, y2)")
        x, y, w, h = target._box_from_corners(x, y, w, h)
    elif style.image_mode == "center":
        x, y = x - w / 2, y - h / 2
    if not part:
        target._emit(ir.Image(picture.name, snap.version, float(x), float(y), w, h,
                               style.blend_mode, style.opacity, style.tint, snapshot=snap,
                               erase=None if style.erasing is None else style.erasing[0]))
        return
    # contract P6: clip the source rectangle to the picture; scale the destination so the visible
    # part keeps its place. A part wholly outside the picture draws nothing.
    x0, y0 = max(sx, 0.0), max(sy, 0.0)
    x1, y1 = min(sx + sw, float(picture.width)), min(sy + sh, float(picture.height))
    if x1 <= x0 or y1 <= y0:
        return
    kx, ky = w / sw, h / sh
    target._emit(ir.Image(picture.name, snap.version, float(x) + (x0 - sx) * kx, float(y) + (y0 - sy) * ky,
                           (x1 - x0) * kx, (y1 - y0) * ky, style.blend_mode, style.opacity, style.tint,
                           x0, y0, x1 - x0, y1 - y0, snap,
                           None if style.erasing is None else style.erasing[0]))


def _number(v: Any, name: str) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise TypeError(f"f.image(): {name} must be a number, not {v!r}")
    return float(v)


def _size(v: Any, name: str) -> int:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != int(v):
        raise ValueError(f"g.resize(): {name} must be a whole number, not {v!r}")
    return int(v)
