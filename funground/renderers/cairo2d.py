"""CairoRenderer: the vector renderer (D-011), consuming the IR.

Implements the v0.6 semantics: alpha honoured (D-003), strokes centred on the
edge with round joins/caps (D-004), fractional coordinates anti-aliased
(D-005). Draws into a Cairo ImageSurface at physical resolution behind a
HiDPI base scale (S-024); the platform presents the pixels (BGRA
premultiplied on little-endian == pygame "BGRA" for opaque frames). Text is
materialised through the outline route (funground.typography).
"""
from __future__ import annotations

import hashlib
import math
import zlib
from array import array
from collections import OrderedDict
from operator import itemgetter
from typing import TYPE_CHECKING

import cairo

from .. import ir
from ..capabilities import Capability
from ..color import Color
from ..geometry import Path
from ..paint import Gradient
from ..platform.base import Pixels
from ..state import GraphicsState

if TYPE_CHECKING:
    from ..typography import ShapedLine, TextRun

# S-037: shaped text runs are cached per (text, size); an LRU cap keeps
# `f.text(f.frame_count, ...)` from growing the cache without bound.
TEXT_RUN_CACHE_SIZE = 256

# S-321, S-339: on a PDF or SVG each distinct picture is painted from one surface, so the file stores it once however
# many times it is drawn. The cache keeps the newest pictures up to this many bytes of pixels; one pushed out is only
# stored again if it is drawn again.
PICTURE_SURFACE_CACHE_BYTES = 64 * 2**20


def _u32(values) -> memoryview:
    """32-bit values as a memoryview (native order, which is what Cairo's surface uses)."""
    return memoryview(array("I", values))


class CairoRenderer:
    name = "cairo"
    capabilities = frozenset({
        Capability.RASTER_2D, Capability.ALPHA, Capability.ANTIALIAS, Capability.TRANSFORMS,
        Capability.VECTOR_PATHS, Capability.CLIP_PATH, Capability.TEXT_OUTLINES,
        Capability.PNG_EXPORT, Capability.PDF_EXPORT, Capability.SVG_EXPORT,
    })

    def __init__(self) -> None:
        self._alpha = 1.0      # S-051 opacity of the op being drawn
        self._erase: tuple | None = None   # S-107: (fill, stroke) strengths of the op being erased, else None
        self._surface: cairo.ImageSurface | None = None
        self._ctx: cairo.Context | None = None
        self._scale = 1.0
        self._text_runs: OrderedDict[tuple, TextRun] = OrderedDict()
        self._picture_surfaces: OrderedDict[bytes, cairo.ImageSurface] = OrderedDict()   # S-339, by pixels_id
        self._picture_bytes = 0
        # S-094 (T15): set only by the PDF exporters (funground.export.pdf_text). When set, text
        # is drawn as marker groups that the exporter swaps for real PDF text after the file is
        # written. Never set for the window, PNG or SVG.
        self.pdf_text = None
        # S-097 (T19): set only by the SVG exporters (funground.export.svg_text). When set, each line of
        # text is drawn as a marker group that the exporter swaps for a live <text> element after the
        # file is written. Never set for the window, PNG or PDF.
        self.svg_text = None
        # S-096 (F16): set only by the PDF and SVG exporters (funground.export.layers). When set, each
        # layer is drawn inside a marker group that the exporter turns into a real file layer, and
        # hidden layers are drawn too (switched off in the file). Never set for the window or PNG.
        self.file_layers = None
        # S-170 (S17, D4): set only by the PDF exporter (funground.export.cmyk). When set, a colour made by
        # f.cmyk() is drawn in a stand-in RGB value that the exporter swaps for exact inks after the file is
        # written. Never set for the window, PNG or SVG: they show the colour's own red, green and blue.
        self.cmyk_standins = None
        # S-164 (D2): set only by the PDF exporter when a page has a bleed: the (x, y, width, height) the
        # drawing may reach, in the page's own units. Clearing the clip goes back to it, not to the whole sheet.
        self.clip_box: tuple[float, float, float, float] | None = None
        # S-132 (K2): the BeginGroup ops whose EndGroup has not come yet (a mark's placement nests them).
        self._groups: list[ir.BeginGroup] = []

    # ---- lifecycle
    def attach(self, width: int, height: int, scale: float = 1.0) -> None:
        self._text_runs.clear()
        if width <= 0 or height <= 0:
            self._surface = self._ctx = None
            return
        self._scale = scale
        self._surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
        self._ctx = self.context_for(self._surface, scale)

    def context_for(self, surface, scale: float = 1.0, context_type: type = cairo.Context) -> cairo.Context:
        """A context with funground's stroke defaults and the HiDPI base transform.

        *context_type* is a `cairo.Context` subclass when an exporter needs to see the drawing (the DXF
        exporter's `LineCollector`)."""
        ctx = context_type(surface)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_antialias(cairo.ANTIALIAS_DEFAULT)
        ctx.set_fill_rule(cairo.FILL_RULE_WINDING)   # contract F3: non-zero (Cairo's default, pinned here)
        if scale != 1.0:
            ctx.scale(scale, scale)
        return ctx

    @property
    def surface(self) -> cairo.ImageSurface | None:
        return self._surface

    def pixels(self) -> Pixels:
        if self._surface is None:
            raise RuntimeError("renderer has no surface")
        self._surface.flush()
        return Pixels(self._surface.get_data(), self._surface.get_width(), self._surface.get_height(), "BGRA")

    # ---- entry point
    def render(self, frame: ir.Frame) -> None:
        if self._ctx is None:
            raise RuntimeError("renderer has no surface")
        self.draw(self._ctx, frame)

    def draw(self, ctx: cairo.Context, frame: ir.Frame) -> None:
        """Replay *frame* onto any Cairo context (window, PNG, PDF or SVG surface)."""
        # Contract F2: the transform stack resets every frame, so a top-level
        # Concat must not carry over to the next frame on the window context.
        ctx.save()
        self._base_matrix = ctx.get_matrix()      # reset_matrix() returns here (keeps the HiDPI scale)
        try:
            depth = self._draw_ops(ctx, frame, 0)
            while depth:                          # an unbalanced frame must not leak state
                ctx.restore(); depth -= 1
        finally:
            ctx.restore()

    # ---- measuring (S-132, contract K1: a mark's bounds)
    # Cairo reports ink extents in whole device units, rounded outward. Measuring at 32 device units per
    # logical unit keeps the bounds within 1/32 of a unit of the ink, and still never smaller than it.
    MEASURE_SCALE = 32.0

    def ink_bounds(self, ops) -> tuple[float, float, float, float] | None:
        """The area that *ops* would paint, as (x, y, w, h) in their own coordinates, or None for none.

        The ops are replayed onto a Cairo recording surface, which measures what each one would cover:
        fills, strokes with their width, caps and joins, text by its glyph outlines, shadows and
        pictures. The result is conservative: never smaller than the ink, at most 1/32 of a unit larger
        on each side. Nothing is drawn anywhere."""
        surface = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
        ctx = self.context_for(surface, self.MEASURE_SCALE)
        try:
            self.draw(ctx, ir.Frame(list(ops)))
            x, y, w, h = surface.ink_extents()
        finally:
            surface.finish()
        if w <= 0 or h <= 0:
            return None
        k = self.MEASURE_SCALE
        return (x / k, y / k, w / k, h / k)

    def draw_batch(self, ctx: cairo.Context, frame: ir.Frame, depth: int = 0) -> int:
        """Draw *frame* onto *ctx* without the per-frame Save/Restore wrapper or unwind that
        ``draw()`` uses (contract P2, pictures): an open Save (from ``g.push()``) and the
        transform/clip it holds carry over to the next batch instead of being reset. *depth*
        is the Save depth carried in from the previous batch on this same *ctx* (0 to start);
        the return value is what the next call should pass back in. ``self._base_matrix``
        (what ``g.reset_matrix()`` returns to) is fixed by the caller once, before the first
        batch on a given *ctx*, and is left untouched here."""
        return self._draw_ops(ctx, frame, depth)

    # ---- a frame drawn in several steps (S-079, contract P7: reading the canvas mid-frame)
    def begin_frame(self, ctx: cairo.Context) -> None:
        """What ``draw()`` does before the first op: open a Save and fix the base matrix. Follow it
        with any number of ``draw_batch()`` calls (carrying the depth along) and one ``end_frame()``;
        together they draw exactly what one ``draw()`` of the same ops draws."""
        ctx.save()
        self._base_matrix = ctx.get_matrix()

    def end_frame(self, ctx: cairo.Context, depth: int) -> None:
        """What ``draw()`` does after the last op: unwind pushes left open, then restore."""
        try:
            while depth:
                ctx.restore(); depth -= 1
        finally:
            ctx.restore()

    def _reset_clip(self, ctx: cairo.Context) -> None:
        """Lift the clip the drawing made. A PDF page with a bleed keeps its clip box (S-164)."""
        ctx.reset_clip()
        if self.clip_box is not None:
            ctx.save()
            ctx.set_matrix(self._base_matrix)
            ctx.new_path()
            ctx.rectangle(*self.clip_box)
            ctx.restore()                         # the path outlives the restore; the clip would not
            ctx.clip()

    def _draw_ops(self, ctx: cairo.Context, frame: ir.Frame, depth: int) -> int:
        for op in frame:
            t = type(op)
            composite = self._composite_of(op) if t in self._DRAWING else None
            if composite is not None:
                self._begin_composite(ctx, op, composite)
            if t is ir.Clear:
                ctx.save(); self._reset_clip(ctx); self._source(ctx, op.color)
                ctx.set_operator(cairo.OPERATOR_OVER if self._covers(op.color) else cairo.OPERATOR_SOURCE)
                ctx.paint(); ctx.restore()
            elif t is ir.Save:
                ctx.save(); depth += 1
            elif t is ir.Restore:
                if depth == 0:
                    raise RuntimeError("Restore without Save in frame")
                ctx.restore(); depth -= 1
            elif t is ir.Concat:
                m = op.transform
                ctx.transform(cairo.Matrix(m.a, m.b, m.c, m.d, m.e, m.f))
            elif t is ir.ClipPath:
                self._path(ctx, op.path); ctx.clip()
            elif t is ir.ResetClip:
                self._reset_clip(ctx)
            elif t is ir.ResetMatrix:
                ctx.set_matrix(self._base_matrix)
            elif t is ir.FillPath:
                self._path(ctx, op.path); self._source(ctx, op.color); ctx.fill()
            elif t is ir.StrokePath:
                self._path(ctx, op.path); self._source(ctx, op.color, True); ctx.set_line_width(op.width)
                self._stroke_style(ctx, op.cap, op.join, op.miter_limit, op.dash, op.dash_offset)
                ctx.stroke()
            elif t is ir.SetAntialias:
                ctx.set_antialias(cairo.ANTIALIAS_DEFAULT if op.on else cairo.ANTIALIAS_NONE)
            elif t is ir.Circle:
                ctx.new_path(); ctx.arc(op.x, op.y, max(0.0, op.diameter / 2), 0, 2 * math.pi)
                self._paint(ctx, op.style)
            elif t is ir.Ellipse:
                self._ellipse(ctx, op.x, op.y, op.width / 2, op.height / 2); self._paint(ctx, op.style)
            elif t is ir.Rect:
                self._rect_path(ctx, op); self._paint(ctx, op.style)
            elif t is ir.Line:
                if op.style.stroke is not None:
                    ctx.new_path(); ctx.move_to(op.x1, op.y1); ctx.line_to(op.x2, op.y2)
                    self._source(ctx, op.style.stroke, True); ctx.set_line_width(op.style.stroke_width)
                    self._state_stroke_style(ctx, op.style); ctx.stroke()
            elif t is ir.Point:
                if op.style.stroke is not None:
                    ctx.new_path(); ctx.arc(op.x, op.y, max(0.5, op.style.stroke_width / 2), 0, 2 * math.pi)
                    self._source(ctx, op.style.stroke, True); ctx.fill()
            elif t is ir.Text:
                if self._erase is not None or not (
                        (self.pdf_text is not None and self._pdf_text_marker(ctx, op))
                        or (self.svg_text is not None and self._svg_text_marker(ctx, op))):
                    for sub in self._text_ops(op):
                        self._path(ctx, sub.path); self._source(ctx, sub.color); ctx.fill()
            elif t is ir.Image:
                if op.layer is not None and (self.file_layers is not None or op.layer_hidden):
                    self._draw_layer(ctx, op)
                else:
                    self._draw_image(ctx, op, self._alpha)
            elif t is ir.Pixels:
                self._draw_pixels(ctx, op)
            elif t is ir.BeginGroup:                  # S-132 (K2): a mark placed as one piece
                self._begin_group(ctx, op)
            elif t is ir.EndGroup:
                group = self._groups.pop()
                ctx.pop_group_to_source()
                ctx.set_operator(self._BLENDS[group.blend_mode])
                ctx.paint_with_alpha(group.opacity)
                ctx.restore()                     # the save in _begin_group: operator, source and size clip
            else:
                raise NotImplementedError(f"{self.name} renderer cannot draw {t.__name__}")
            if composite is not None:
                ctx.restore(); self._alpha = 1.0; self._erase = None
        return depth

    def _begin_group(self, ctx: cairo.Context, op: "ir.BeginGroup") -> None:
        """S-132 (K2): open a group. With *bounds*, the group is first limited to them, rounded out to
        whole device pixels plus one, so a small mark on a large canvas gets a small group (fast), and
        no edge pixel of the ink is cut."""
        self._groups.append(op)
        ctx.save()
        if op.bounds:
            x, y, w, h = op.bounds
            corners = [ctx.user_to_device(px, py) for px, py in ((x, y), (x + w, y), (x, y + h), (x + w, y + h))]
            x0 = math.floor(min(c[0] for c in corners)) - 1
            y0 = math.floor(min(c[1] for c in corners)) - 1
            x1 = math.ceil(max(c[0] for c in corners)) + 1
            y1 = math.ceil(max(c[1] for c in corners)) + 1
            matrix = ctx.get_matrix()
            ctx.identity_matrix()
            ctx.new_path()
            ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
            ctx.clip()
            ctx.set_matrix(matrix)
        ctx.push_group()

    # ---- compositing: blend mode, opacity, shadow (S-051, contract S14)
    _DRAWING = frozenset({ir.Circle, ir.Ellipse, ir.Rect, ir.Line, ir.Point, ir.Text, ir.FillPath, ir.StrokePath,
                          ir.Image})
    _BLENDS = {
        "normal": cairo.OPERATOR_OVER, "multiply": cairo.OPERATOR_MULTIPLY, "screen": cairo.OPERATOR_SCREEN,
        "overlay": cairo.OPERATOR_OVERLAY, "darken": cairo.OPERATOR_DARKEN, "lighten": cairo.OPERATOR_LIGHTEN,
        "add": cairo.OPERATOR_ADD, "difference": cairo.OPERATOR_DIFFERENCE, "exclusion": cairo.OPERATOR_EXCLUSION,
        "dodge": cairo.OPERATOR_COLOR_DODGE, "burn": cairo.OPERATOR_COLOR_BURN,
        "hard_light": cairo.OPERATOR_HARD_LIGHT, "soft_light": cairo.OPERATOR_SOFT_LIGHT,
        "hue": cairo.OPERATOR_HSL_HUE, "saturation": cairo.OPERATOR_HSL_SATURATION,
        "color": cairo.OPERATOR_HSL_COLOR, "luminosity": cairo.OPERATOR_HSL_LUMINOSITY,
    }
    MAX_SHADOW_LAYERS = 12

    @staticmethod
    def _composite_of(op):
        # S-107 (F15): an erasing op is drawn with DEST_OUT; its blend mode, opacity and shadow are ignored.
        erase = op.erase if type(op) in (ir.Image, ir.FillPath, ir.StrokePath) else getattr(
            getattr(op, "style", None), "erasing", None)
        if erase is not None:
            return "erase", erase, None
        if type(op) is ir.Image:                       # no shadow field: shadow never applies (P3)
            blend, opacity = op.blend_mode, op.opacity
            if blend == "normal" and opacity == 255:
                return None
            return blend, opacity, None
        src = getattr(op, "style", op)
        blend, opacity, shadow = src.blend_mode, src.opacity, src.shadow
        if blend == "normal" and opacity == 255 and shadow is None:
            return None
        return blend, opacity, shadow

    def _begin_composite(self, ctx, op, composite) -> None:
        blend, opacity, shadow = composite
        ctx.save()
        if blend == "erase":                           # S-107: opacity here is the op's erase strengths
            ctx.set_operator(cairo.OPERATOR_DEST_OUT)
            self._erase = self._erase_of(op)
            self._alpha = 1.0
            return
        ctx.set_operator(self._BLENDS[blend])
        self._alpha = opacity / 255
        if shadow is not None:
            self._draw_shadow(ctx, op, shadow)

    @staticmethod
    def _erase_of(op) -> tuple:
        """(fill strength, stroke strength) of an erasing op: styled ops carry both, path ops one."""
        t = type(op)
        if t is ir.StrokePath:
            return (0, op.erase)
        if t in (ir.FillPath, ir.Image):
            return (op.erase, 0)
        return op.style.erasing

    def _geometry(self, ctx, op):
        """The op's shape as (make_path, filled, stroke_width) parts, for drawing its shadow."""
        t = type(op)
        st = getattr(op, "style", None)
        if t is ir.FillPath:
            return [(lambda: self._path(ctx, op.path), True, None)]
        if t is ir.StrokePath:
            return [(lambda: self._path(ctx, op.path), False, op.width)]
        if t is ir.Text:
            return [((lambda p=sub.path: self._path(ctx, p)), True, None) for sub in self._text_ops(op)]
        if t is ir.Point:
            if st.stroke is None:
                return []
            r = max(0.5, st.stroke_width / 2)
            return [(lambda: (ctx.new_path(), ctx.arc(op.x, op.y, r, 0, 2 * math.pi)), True, None)]
        if t is ir.Line:
            make = lambda: (ctx.new_path(), ctx.move_to(op.x1, op.y1), ctx.line_to(op.x2, op.y2))
            return [(make, False, st.stroke_width)] if st.stroke is not None else []
        if t is ir.Circle:
            make = lambda: (ctx.new_path(), ctx.arc(op.x, op.y, max(0.0, op.diameter / 2), 0, 2 * math.pi))
        elif t is ir.Ellipse:
            make = lambda: self._ellipse(ctx, op.x, op.y, op.width / 2, op.height / 2)
        else:  # Rect
            make = lambda: self._rect_path(ctx, op)
        return [(make, st.fill is not None, st.stroke_width if st.stroke is not None else None)]

    def _draw_shadow(self, ctx, op, shadow) -> None:
        """A soft shadow as layers of the shape grown outward, so it stays vector in PDF/SVG.

        Offset and blur are in canvas pixels, whatever the transform. N layers grow the shape by
        blur, (N-1)/N x blur, ... blur/N; each is painted as one group, so overlapping parts never
        double up. Painted largest first, with alphas chosen so that a point covered by k layers ends
        at k/N of the shadow's alpha: the shadow fades evenly from the edge to *blur* pixels out."""
        dx, dy, blur, color = shadow
        parts = self._geometry(ctx, op)
        if not parts:
            return
        base = self._base_matrix
        ddx, ddy = base.transform_distance(dx, dy)
        ctx.save()
        ctx.set_matrix(ctx.get_matrix().multiply(cairo.Matrix(x0=ddx, y0=ddy)))
        per_px = math.hypot(*ctx.device_to_user_distance(*base.transform_distance(1, 0)))
        total = (color.a / 255) * self._alpha
        n = 1 if blur <= 0 else max(1, min(self.MAX_SHADOW_LAYERS, math.ceil(blur)))
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(1, n + 1):
            grow = (blur * (n - k + 1) / n) * per_px if blur > 0 else 0.0
            layer_alpha = (total / n) / (1 - total * (k - 1) / n)
            ctx.push_group()
            ctx.set_source_rgb(*self.rgb_of(color))
            for make, filled, width in parts:
                make()
                if filled:
                    ctx.fill_preserve()
                    if grow > 0:
                        ctx.set_line_width(2 * grow); ctx.stroke_preserve()
                    ctx.new_path()
                if width is not None:
                    make()
                    ctx.set_line_width(width + 2 * grow); ctx.stroke()
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(layer_alpha)
        ctx.restore()

    # ---- pixel access (S-079, contract P7/P8)
    # A logical pixel covers the physical pixels from ceil(x * scale) up to (not including)
    # ceil((x + 1) * scale): get reads the first of them, set paints all of them.
    @staticmethod
    def _up(v: float) -> int:
        return math.ceil(v - 1e-9)

    def _draw_pixels(self, ctx: cairo.Context, op: "ir.Pixels") -> None:
        """Replace the region's pixels: no transform, clip, tint, opacity or blend mode applies."""
        block = op.data
        if block is None:
            raise RuntimeError(
                "this Pixels op has no pixels to draw with (an op loaded back from a saved IR "
                "snapshot cannot be rendered - snapshots never carry pixels, S-079)"
            )
        image = cairo.ImageSurface.create_for_data(bytearray(block.bgra), cairo.FORMAT_ARGB32,
                                                   block.width, block.height, block.width * 4)
        s = block.scale
        m = cairo.Matrix(1 / s, 0, 0, 1 / s, block.x / s, block.y / s).multiply(self._base_matrix)
        if abs(m.xx - 1) < 1e-9 and abs(m.yy - 1) < 1e-9 and abs(m.xy) < 1e-9 and abs(m.yx) < 1e-9:
            x0 = round(m.x0) if abs(m.x0 - round(m.x0)) < 1e-6 else m.x0       # no blur from rounding noise
            y0 = round(m.y0) if abs(m.y0 - round(m.y0)) < 1e-6 else m.y0
            m = cairo.Matrix(1, 0, 0, 1, x0, y0)
        ctx.save()
        self._reset_clip(ctx)
        ctx.set_matrix(m)
        ctx.set_source_surface(image, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_NEAREST)
        # PDF and SVG cannot "replace"; they get the pixels laid over the drawing (it is raster anyway)
        ctx.set_operator(cairo.OPERATOR_SOURCE if isinstance(ctx.get_target(), cairo.ImageSurface)
                         else cairo.OPERATOR_OVER)
        ctx.new_path(); ctx.rectangle(0, 0, block.width, block.height); ctx.fill()
        ctx.restore()

    def _surface_view(self) -> memoryview:
        """The surface as one 32-bit value per physical pixel (premultiplied BGRA, little-endian)."""
        surface = self._surface
        surface.flush()
        if surface.get_stride() != surface.get_width() * 4:
            raise RuntimeError("unexpected surface layout")
        return memoryview(surface.get_data()).cast("B").cast("I")

    def _sample(self, view: memoryview, bx: int, by: int, bw: int, bh: int,
                x: int, y: int, w: int, h: int, limit: tuple[int, int]) -> bytearray:
        """Logical pixels x, y, w, h (premultiplied BGRA, w*h*4 bytes) from a physical buffer.

        *view* holds bw x bh physical pixels whose top-left is physical (bx, by). Each logical pixel
        takes its top-left physical pixel. Logical pixels outside 0..limit stay transparent."""
        out = bytearray(w * h * 4)
        xs0, xs1 = max(x, 0), min(x + w, limit[0])
        ys0, ys1 = max(y, 0), min(y + h, limit[1])
        if xs0 >= xs1 or ys0 >= ys1 or bw <= 0 or bh <= 0:
            return out
        ov = memoryview(out).cast("I")
        s, up = self._scale, self._up
        cols = [min(max(up(xx * s) - bx, 0), bw - 1) for xx in range(xs0, xs1)]
        n = len(cols)
        contiguous = cols[-1] - cols[0] == n - 1
        pick = None if contiguous or n == 1 else itemgetter(*cols)
        for yy in range(ys0, ys1):
            r = min(max(up(yy * s) - by, 0), bh - 1)
            o = (yy - y) * w + (xs0 - x)
            if contiguous:
                ov[o:o + n] = view[r * bw + cols[0]:r * bw + cols[0] + n]
            else:
                row = view[r * bw:(r + 1) * bw]
                ov[o:o + n] = _u32(pick(row))
        return out

    def read_logical(self, x: int, y: int, w: int, h: int, width: int, height: int) -> bytes:
        """The canvas's logical pixels x, y, w, h as premultiplied BGRA; outside the canvas
        (logical width x height) is transparent black (contract P7)."""
        if self._surface is None:
            raise RuntimeError("renderer has no surface")
        view = self._surface_view()
        return bytes(self._sample(view, 0, 0, self._surface.get_width(), self._surface.get_height(),
                                  x, y, w, h, (width, height)))

    def block_from_logical(self, bgra: bytes, x: int, y: int, w: int, h: int) -> "ir.PixelBlock":
        """Logical premultiplied BGRA for the region x, y, w, h as a physical block: each logical
        pixel fills all the physical pixels it covers."""
        s, up = self._scale, self._up
        px0, px1 = up(x * s), up((x + w) * s)
        py0, py1 = up(y * s), up((y + h) * s)
        if s == 1.0:
            return ir.PixelBlock(s, px0, py0, px1 - px0, py1 - py0, bytes(bgra))
        src = memoryview(bytes(bgra)).cast("I")
        cols = [min(max(math.floor(pc / s + 1e-9) - x, 0), w - 1) for pc in range(px0, px1)]
        pick = itemgetter(*cols) if len(cols) > 1 else None
        pw = px1 - px0
        out = bytearray(pw * (py1 - py0) * 4)
        ov = memoryview(out).cast("I")
        last_r, last = -1, None
        for i, pr in enumerate(range(py0, py1)):
            r = min(max(math.floor(pr / s + 1e-9) - y, 0), h - 1)
            if r != last_r:
                row = src[r * w:(r + 1) * w]
                last = _u32(pick(row) if pick else (row[cols[0]],))
                last_r = r
            ov[i * pw:(i + 1) * pw] = last
        return ir.PixelBlock(s, px0, py0, pw, py1 - py0, bytes(out))

    def pixels_op(self, bgra: bytes, x: int, y: int, w: int, h: int) -> "ir.Pixels":
        """A ``Pixels`` op for the logical region x, y, w, h whose pixels (premultiplied BGRA at
        logical resolution) are *bgra*."""
        return ir.Pixels(x, y, w, h, zlib.crc32(bgra), self.block_from_logical(bgra, x, y, w, h))

    def patch_op(self, patch: dict) -> "ir.Pixels":
        """One ``Pixels`` op for many single-pixel writes: *patch* maps a logical (x, y) to a Color.

        The op covers the patch's bounding box. Pixels in it that were not written keep what the
        canvas shows now (so the canvas must be up to date); written ones take their colour exactly."""
        if self._surface is None:
            raise RuntimeError("renderer has no surface")
        xs = [k[0] for k in patch]
        ys = [k[1] for k in patch]
        x0, y0 = min(xs), min(ys)
        w, h = max(xs) - x0 + 1, max(ys) - y0 + 1
        s, up = self._scale, self._up
        px0, py0 = up(x0 * s), up(y0 * s)
        bw, bh = up((x0 + w) * s) - px0, up((y0 + h) * s) - py0
        region = bytearray(bw * bh * 4)           # starts as what the canvas shows in that block
        rv = memoryview(region).cast("I")
        view = self._surface_view()
        sw, sh = self._surface.get_width(), self._surface.get_height()
        cx0, cx1 = max(px0, 0), min(px0 + bw, sw)
        if cx0 < cx1:
            for r in range(max(py0, 0), min(py0 + bh, sh)):
                rv[(r - py0) * bw + (cx0 - px0):(r - py0) * bw + (cx1 - px0)] = view[r * sw + cx0:r * sw + cx1]
        for (x, y), c in patch.items():
            a = c.a
            value = (((c.b * a + 127) // 255) | (((c.g * a + 127) // 255) << 8)
                     | (((c.r * a + 127) // 255) << 16) | (a << 24))
            bx0, by0 = up(x * s) - px0, up(y * s) - py0
            bx1, by1 = max(up((x + 1) * s) - px0, bx0 + 1), max(up((y + 1) * s) - py0, by0 + 1)
            if bx1 - bx0 == 1 and by1 - by0 == 1:
                rv[by0 * bw + bx0] = value
            else:
                run = _u32((value,) * (bx1 - bx0))
                for r in range(by0, by1):
                    rv[r * bw + bx0:r * bw + bx1] = run
        logical = self._sample(rv, px0, py0, bw, bh, x0, y0, w, h, (x0 + w, y0 + h))
        return ir.Pixels(x0, y0, w, h, zlib.crc32(logical), ir.PixelBlock(s, px0, py0, bw, bh, bytes(region)))

    # ---- pictures (S-052, contract P3): draw a Picture's snapshot
    def _draw_image(self, ctx: cairo.Context, op: "ir.Image", alpha: float) -> None:
        snap = op.snapshot
        if snap is None:
            raise RuntimeError(
                "this Image op has no snapshot to draw with (an Image op loaded back from a "
                "saved IR snapshot cannot be rendered - snapshots never carry pixels, S-052)"
            )
        pixels = snap.pixels
        if self._erase is not None:             # S-107: the picture's own alpha x the fill strength is removed
            alpha = self._erase[0] / 255
        elif op.tint is not None:                 # S-078 (P5): RGB multiplied, alpha multiplied (below)
            from ..imaging import tint_pixels
            t = op.tint
            pixels = tint_pixels(pixels, snap.phys_width, snap.phys_height, t.r, t.g, t.b)
            alpha = alpha * t.a / 255
        target = ctx.get_target()
        # A tinted picture is embedded as (tinted) pixels in PDF/SVG: its colours changed, and
        # the pixels are exactly what was tinted (a vector replay could only approximate partly
        # transparent edges).
        if not isinstance(target, cairo.ImageSurface) and snap.history is not None and (op.tint is None or self._erase is not None):
            saved_base = self._base_matrix          # a nested picture's ResetMatrix must not
            try:                                      # disturb the frame around this Image op
                self._replay_image_history(ctx, op, snap, alpha)
            finally:
                self._base_matrix = saved_base
            return
        # contract P3: under no_smooth (anti-aliasing off) pictures scale without blurring
        nearest = ctx.get_antialias() == cairo.ANTIALIAS_NONE
        if op.sw is None:
            self._paint_picture(ctx, pixels, snap.phys_width, snap.phys_height,
                                op.x, op.y, op.width, op.height, alpha, nearest)
            return
        # S-078 (P6): the source rectangle (picture pixels) fills the destination box, clipped to it
        ctx.save()
        ctx.new_path(); ctx.rectangle(op.x, op.y, op.width, op.height); ctx.clip()
        ctx.translate(op.x, op.y)
        ctx.scale(op.width / op.sw, op.height / op.sh)
        self._paint_picture(ctx, pixels, snap.phys_width, snap.phys_height,
                            -op.sx, -op.sy, snap.logical_width, snap.logical_height, alpha, nearest)
        ctx.restore()

    def _paint_picture(self, ctx: cairo.Context, pixels, phys_w: int, phys_h: int, x: float, y: float,
                       logical_w: float, logical_h: float, alpha: float, nearest: bool) -> None:
        """Paint a picture's pixels; on a PDF or SVG from the one surface kept for those pixels (S-339)."""
        if phys_w <= 0 or phys_h <= 0:
            return
        if isinstance(ctx.get_target(), cairo.ImageSurface):
            img = picture_surface(pixels, phys_w, phys_h)
        else:
            img = self._vector_picture_surface(pixels, phys_w, phys_h)
        paint_picture_surface(ctx, img, phys_w, phys_h, x, y, logical_w, logical_h, alpha, nearest)

    def _vector_picture_surface(self, pixels, phys_w: int, phys_h: int) -> cairo.ImageSurface:
        """The surface for these pixels on a PDF or SVG: the same one each time they are drawn, so Cairo stores them once.

        A PDF or SVG keeps every surface painted on it; a cut-out puppet draws one drawing 80 times, each piece clipped
        (S-321). Painted again, one surface is stored once. (S-321 gave each new surface its pixels' digest as Cairo's
        unique id instead. pycairo's mime-data clean-up then wrote to the surface after it was freed, once the PDF's
        copy outlived it: Python crashed in the browser, D-173, spike 31. Reusing the surface needs no mime data.)"""
        key = pixels_id(pixels, phys_w, phys_h)
        img = self._picture_surfaces.get(key)
        if img is not None:
            self._picture_surfaces.move_to_end(key)            # mark as most recently used
            return img
        img = picture_surface(pixels, phys_w, phys_h)
        self._picture_surfaces[key] = img
        self._picture_bytes += img.get_stride() * phys_h
        while self._picture_bytes > PICTURE_SURFACE_CACHE_BYTES and len(self._picture_surfaces) > 1:
            _, old = self._picture_surfaces.popitem(last=False)   # evict least recently used, never the newest
            self._picture_bytes -= old.get_stride() * old.get_height()
        return img

    def _replay_image_history(self, ctx: cairo.Context, op: "ir.Image", snap, alpha: float) -> None:
        """PDF/SVG targets: replay the picture's history as vectors (contract P3)."""
        ctx.save()
        if op.sw is not None:        # S-078 (P6): the source rectangle fills the destination box
            ctx.new_path(); ctx.rectangle(op.x, op.y, op.width, op.height); ctx.clip()
            ctx.translate(op.x, op.y)
            ctx.scale(op.width / op.sw, op.height / op.sh)
            ctx.translate(-op.sx, -op.sy)
        else:
            ctx.translate(op.x, op.y)
            if snap.logical_width and snap.logical_height:
                ctx.scale(op.width / snap.logical_width, op.height / snap.logical_height)
        ctx.rectangle(0, 0, snap.logical_width, snap.logical_height)
        ctx.clip()
        self._base_matrix = ctx.get_matrix()
        ctx.push_group()
        erase, self._erase = self._erase, None      # the picture's own ops paint normally into the group
        if erase is not None:
            ctx.set_operator(cairo.OPERATOR_OVER)
        try:
            depth = self._draw_ops(ctx, ir.Frame(list(snap.history)), 0)
            while depth:
                ctx.restore(); depth -= 1
        finally:
            self._erase = erase
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(alpha)
        ctx.restore()

    # ---- helpers
    def _covers(self, c) -> bool:
        """Whether painting ``c`` over everything hides what was there, so "over" gives the same pixels as "replace".

        background() uses "over" then: SVG and PDF write "replace" as a mask and filter group, which load_svg and
        some viewers drop, losing the background (S-249).
        """
        return self._erase is None and self._alpha == 1 and isinstance(c, Color) and c.a == 255

    def _source(self, ctx, c, stroke: bool = False) -> None:
        if self._erase is not None:                     # S-107: opaque black; DEST_OUT removes alpha = strength
            ctx.set_source_rgba(0, 0, 0, self._erase[1 if stroke else 0] / 255)
            return
        k = self._alpha                                 # S-051 opacity multiplies every alpha
        if isinstance(c, Gradient):                     # S-050: in user space, so it follows the transform
            if c.kind == "linear":
                pattern = cairo.LinearGradient(*c.points)
            else:
                x, y, r = c.points
                pattern = cairo.RadialGradient(x, y, 0.0, x, y, r)
            for offset, stop in c.stops:
                pattern.add_color_stop_rgba(offset, *self.rgb_of(stop), stop.a / 255 * k)
            ctx.set_source(pattern)
            return
        ctx.set_source_rgba(*self.rgb_of(c), c.a / 255 * k)

    def rgb_of(self, c: Color) -> tuple[float, float, float]:
        """The red, green and blue to draw *c* with, each 0 to 1. A PDF draws a cmyk() colour in its stand-in (S17)."""
        if c.cmyk is not None and self.cmyk_standins is not None:
            return self.cmyk_standins.rgb_for(c.cmyk)
        return c.r / 255, c.g / 255, c.b / 255

    @staticmethod
    def _path(ctx, p: Path) -> None:
        ctx.new_path()
        for seg in p:
            k = seg[0]
            if k == "move": ctx.move_to(*seg[1])
            elif k == "line": ctx.line_to(*seg[1])
            elif k == "cubic": ctx.curve_to(*seg[1], *seg[2], *seg[3])
            elif k == "close": ctx.close_path()

    @classmethod
    def _rect_path(cls, ctx, op) -> None:
        if op.radii:
            cls._path(ctx, Path.rounded_rect(op.x, op.y, op.width, op.height, op.radii))
        else:
            ctx.new_path(); ctx.rectangle(op.x, op.y, op.width, op.height)

    @staticmethod
    def _ellipse(ctx, cx, cy, rx, ry) -> None:
        ctx.new_path()
        if rx <= 0 or ry <= 0:
            return
        ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()

    def _paint(self, ctx, st: GraphicsState) -> None:
        if st.fill is not None:
            self._source(ctx, st.fill); ctx.fill_preserve()
        if st.stroke is not None:
            self._source(ctx, st.stroke, True); ctx.set_line_width(st.stroke_width)
            self._state_stroke_style(ctx, st); ctx.stroke_preserve()
        ctx.new_path()

    _CAPS = {"round": cairo.LINE_CAP_ROUND, "square": cairo.LINE_CAP_SQUARE, "butt": cairo.LINE_CAP_BUTT}
    _JOINS = {"round": cairo.LINE_JOIN_ROUND, "miter": cairo.LINE_JOIN_MITER, "bevel": cairo.LINE_JOIN_BEVEL}

    def _stroke_style(self, ctx, cap, join, miter_limit, dash, dash_offset) -> None:
        ctx.set_line_cap(self._CAPS[cap])
        ctx.set_line_join(self._JOINS[join])
        ctx.set_miter_limit(miter_limit)
        ctx.set_dash(list(dash), dash_offset)

    def _state_stroke_style(self, ctx, st: GraphicsState) -> None:
        self._stroke_style(ctx, st.stroke_cap, st.stroke_join, st.miter_limit, st.dash, st.dash_offset)

    def _pdf_text_marker(self, ctx, op: ir.Text) -> bool:
        """S-094 (T15): draw *op* as a marker group for real PDF text; False to draw outlines.

        The group holds the run's colour or gradient clipped to a marker shape that the PDF
        exporter recognises after ``surface.finish()`` and replaces with the run's glyphs in clip
        mode, so the paint fills exactly the glyphs. Painting the group back respects the clip,
        transform, opacity (already in the source) and blend mode, as the outline fill would."""
        run = self._text_run(op)
        # S-102 (T18): a line in several fonts is several runs, each its own marker and its own font subset.
        parts = run.parts(op.x, op.y) if hasattr(run, "parts") else [(run, op.x, op.y)]
        matrix = tuple(ctx.get_matrix())
        markers = [self.pdf_text.add(part, px, py, matrix) for part, px, py in parts]
        if all(marker is None for marker in markers):
            return False
        for (part, px, py), marker in zip(parts, markers):
            if marker is None:                       # this run cannot be text: draw its outlines
                for sub in part.outline_ops(px, py, op.color):
                    self._path(ctx, sub.path); self._source(ctx, sub.color); ctx.fill()
                continue
            ctx.push_group()
            ctx.set_operator(cairo.OPERATOR_OVER)
            ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
            ctx.new_path()
            ctx.move_to(*marker[0])
            for point in marker[1:]:
                ctx.line_to(*point)
            ctx.close_path()
            ctx.clip()
            self._source(ctx, op.color)
            ctx.paint()
            ctx.pop_group_to_source()
            ctx.paint()
        return True

    def _svg_text_marker(self, ctx, op: ir.Text) -> bool:
        """S-097 (T19): draw *op* as a marker group for live SVG text; False to draw outlines.

        As `_pdf_text_marker`, but one marker for the whole line, fallback runs (T18) included: the
        group holds the line's colour or gradient clipped to the marker. The SVG exporter finds the
        marker after ``surface.finish()`` and replaces the painted marker with a ``<text>`` element
        that takes over its fill, so the clip, transform, opacity and layer stay as Cairo wrote them."""
        run = self._text_run(op)
        marker = self.svg_text.add(run, op.x, op.y, tuple(ctx.get_matrix()), op.style)
        if marker is None:
            return False
        ctx.push_group()
        ctx.set_operator(cairo.OPERATOR_OVER)
        rule = ctx.get_fill_rule()
        ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
        ctx.new_path()
        ctx.move_to(*marker[0])
        for point in marker[1:]:
            ctx.line_to(*point)
        ctx.close_path()
        ctx.clip()
        ctx.set_fill_rule(rule)
        self._source(ctx, op.color)
        ctx.paint()
        ctx.pop_group_to_source()
        ctx.paint()
        return True

    def _draw_layer(self, ctx, op: ir.Image) -> None:
        """S-096 (F16): a layer in a PDF or SVG file, drawn as a marker group (see export.layers).

        The marker holds the whole layer, so clipping to it changes nothing; Cairo keeps the group as
        one Form XObject or one SVG group, which the exporter makes a named layer. A hidden layer is
        never drawn without the exporter (not on screen, in a PNG or by get())."""
        layers = self.file_layers
        if layers is None:
            return
        marker = layers.add(op.layer, op.layer_hidden, (op.x, op.y, op.width, op.height), tuple(ctx.get_matrix()))
        if marker is None:                           # cannot be a file layer: drawn as before, hidden left out
            if not op.layer_hidden:
                self._draw_image(ctx, op, self._alpha)
            return
        ctx.push_group()
        ctx.set_operator(cairo.OPERATOR_OVER)
        ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
        ctx.new_path()
        ctx.move_to(*marker[0])
        for point in marker[1:]:
            ctx.line_to(*point)
        ctx.close_path()
        ctx.clip()
        self._draw_image(ctx, op, self._alpha)
        ctx.pop_group_to_source()
        ctx.paint()

    def _text_ops(self, op: ir.Text):
        return self._text_run(op).outline_ops(op.x, op.y, op.color)

    def _text_run(self, op: ir.Text) -> "TextRun | ShapedLine":
        from ..typography import effective_font, text_settings

        style = op.style
        # The key has no size (S-171): the shaped glyphs are the same at every size, so a text whose size
        # changes every frame reuses its run, and `at_size` gives it the size asked for. The key gains the
        # effective font only away from the plain default (S-054).
        if style.font is None and style.text_style == "normal":
            key = (op.text,)
        else:
            key = (op.text, style.font if style.font is not None else style.text_style)
        settings = text_settings(style)
        if style.text_tracking or style.text_features or style.font_variations:
            key += (style.text_tracking, style.text_features, style.font_variations)    # S-090 (T13)
        if style.text_fallback != ():
            key += ("fallback", style.text_fallback)           # S-102 (T18): the chain changes the runs
        if op.word_spacing:
            key += ("word_spacing", op.word_spacing)           # S-159 (T22): a justified line is stretched
        run = self._text_runs.get(key)
        if run is None:
            run = effective_font(op.style).shape(op.text, op.style.text_size, word_spacing=op.word_spacing, **settings)
            self._text_runs[key] = run
            while len(self._text_runs) > TEXT_RUN_CACHE_SIZE:
                self._text_runs.popitem(last=False)       # evict least recently used
        else:
            self._text_runs.move_to_end(key)              # mark as most recently used
        return run.at_size(style.text_size)


def pixels_id(pixel_bytes, phys_w: int, phys_h: int) -> bytes:
    """A name for a picture's pixels that is the same exactly when the pixels and the size are: their BLAKE2 digest."""
    digest = hashlib.blake2b(pixel_bytes, digest_size=16)
    digest.update(f"{phys_w}x{phys_h}".encode())
    return digest.hexdigest().encode()


def picture_surface(pixel_bytes, phys_w: int, phys_h: int) -> cairo.ImageSurface:
    """A Cairo surface over a Picture's raw pixels (BGRA premultiplied, Cairo's own ARGB32 layout: no conversion)."""
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, phys_w)
    data = bytearray(pixel_bytes) if isinstance(pixel_bytes, bytes) else pixel_bytes    # Cairo needs a writable buffer
    return cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, phys_w, phys_h, stride)


def paint_picture_surface(ctx: cairo.Context, img: cairo.ImageSurface, phys_w: int, phys_h: int,
                          x: float, y: float, logical_w: float, logical_h: float, alpha: float = 1.0,
                          nearest: bool = False) -> None:
    """Paint *img* so its *phys_w* x *phys_h* physical pixels fill *logical_w* x *logical_h* logical units at (x, y)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(logical_w / phys_w, logical_h / phys_h)
    ctx.set_source_surface(img, 0, 0)
    if nearest:                                  # crisp enlarged pixels (contract P3, no_smooth)
        ctx.get_source().set_filter(cairo.FILTER_NEAREST)
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def paint_picture_pixels(ctx: cairo.Context, pixel_bytes, phys_w: int, phys_h: int,
                          x: float, y: float, logical_w: float, logical_h: float, alpha: float = 1.0,
                          nearest: bool = False) -> None:
    """Paint a Picture's raw pixels (BGRA premultiplied, contract P3's raster path).

    *pixel_bytes* is exactly what ``CairoRenderer.pixels()`` returns copied to bytes: Cairo's
    own ARGB32 layout, so it can be wrapped in an ``ImageSurface`` with no conversion. The
    surface is scaled so its *phys_w* x *phys_h* physical pixels fill *logical_w* x
    *logical_h* logical units at (x, y) on *ctx* - crisp when that matches the picture's own
    HiDPI scale. Used as ``Picture.save()``'s PDF/SVG fallback, which paints one picture once
    (funground.picture); a renderer drawing ``Image`` ops uses its own cache (S-339).
    """
    if phys_w <= 0 or phys_h <= 0:
        return
    paint_picture_surface(ctx, picture_surface(pixel_bytes, phys_w, phys_h), phys_w, phys_h,
                          x, y, logical_w, logical_h, alpha, nearest)


def mask_pixels(pixel_bytes, phys_w: int, phys_h: int, mask: bytes, mask_w: int, mask_h: int) -> bytes:
    """A Picture's raw pixels (BGRA premultiplied) multiplied by a smaller or larger mask of one byte per pixel.

    The mask is stretched over the whole picture, smoothly (bilinear when it is enlarged), and each pixel is multiplied
    by it: 0 makes the pixel see-through, 255 leaves it as it was. Cairo does it in one paint, so it is fast where
    Python loops are not (a web page, where there is no numpy). The pixels must be Cairo's own layout, as in
    ``paint_picture_pixels``. Used by ``Picture._masked_copy`` (funground-ml's ``ml.person``).
    """
    if phys_w <= 0 or phys_h <= 0 or mask_w <= 0 or mask_h <= 0:
        raise ValueError("mask_pixels needs a picture and a mask that are not empty")
    if len(mask) != mask_w * mask_h:
        raise ValueError(f"a mask of {mask_w} x {mask_h} must be {mask_w * mask_h} bytes, not {len(mask)}")
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, phys_w)
    source = cairo.ImageSurface.create_for_data(bytearray(pixel_bytes), cairo.FORMAT_ARGB32, phys_w, phys_h, stride)
    mask_stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, mask_w)
    rows = bytearray(mask_stride * mask_h)                    # Cairo wants each row padded to a multiple of 4 bytes
    for y in range(mask_h):
        rows[y * mask_stride:y * mask_stride + mask_w] = mask[y * mask_w:(y + 1) * mask_w]
    pattern = cairo.SurfacePattern(cairo.ImageSurface.create_for_data(rows, cairo.FORMAT_A8, mask_w, mask_h, mask_stride))
    pattern.set_extend(cairo.EXTEND_PAD)                      # the mask's edge pixels carry on to the picture's edge
    pattern.set_filter(cairo.FILTER_GOOD)
    pattern.set_matrix(cairo.Matrix(xx=mask_w / phys_w, yy=mask_h / phys_h))     # picture pixels -> mask pixels
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, phys_w, phys_h)
    ctx = cairo.Context(out)
    ctx.set_source_surface(source, 0, 0)
    ctx.mask(pattern)
    out.flush()
    return bytes(out.get_data())
