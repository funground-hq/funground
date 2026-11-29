"""DXF files for laser cutters (story S-346, contract D6).

A laser cutter follows lines. A DXF holds lines with no colours to paint and no page, so `f.save("box.dxf")`
writes what the sketch *outlines*, in millimetres, one DXF layer per colour, for the cutter's program to turn
into cut, score or engrave.

How it is drawn. The ordinary Cairo renderer draws the frame onto a recording surface through `LineCollector`,
a `cairo.Context` that notes each path just before it is stroked or filled. So every shape funground can draw
reaches the DXF the way it reaches a PDF, and no drawing code knows about DXF. Each path is read back flattened
into straight segments in device units (the page drawn `DEVICE_SCALE` times bigger), with the transform of the
moment applied, so curves become short lines no further than `TOLERANCE_MM` from the true curve.

What goes in (the rules a learner can rely on):
- A stroked path is one line on the stroke colour's layer. Its width is not kept: a laser cuts along the middle.
  A dashed stroke is written as its dashes, so what is dashed on screen is dashed on the cutter.
- A filled path with no stroke (text, `f.no_stroke()` shapes) is written as its outline on the fill colour's
  layer, so it can be engraved or scored. A shape both filled and stroked is written once, as its stroke.
- The same line drawn twice is written once: a laser that cuts a line twice burns the edge.
- Left out: backgrounds, pictures and pixels, gradients and fully transparent colours. A clip does not trim lines.

The file is DXF R12 (AC1009), the version every cutter program reads: POLYLINE and LINE entities, a LAYER table
whose names are the colours ("RED", "BLUE", or the hex such as "1F5FBF") and whose colour is the nearest AutoCAD
index, `$INSUNITS` = 4 (millimetres). y grows up in a DXF, so the page is turned over: (0, 0) is its bottom-left.
"""
from __future__ import annotations

import math

import cairo

POINTS_PER_MM = 72 / 25.4
TOLERANCE_MM = 0.01           # the most a flattened curve is off the true one
_ROUND_MM = 3                 # coordinates written and compared to 0.001 mm
DEVICE_SCALE = 64             # Cairo keeps coordinates in 1/256 of a device unit: drawn 64 times bigger, that is
                              # under 0.0001 mm, so a 10 mm line is written as 10, not 10.001

# AutoCAD colour index (ACI) 1 to 9, the colours every cutter program shows the same way
_ACI = {1: (255, 0, 0), 2: (255, 255, 0), 3: (0, 255, 0), 4: (0, 255, 255), 5: (0, 0, 255), 6: (255, 0, 255),
        7: (0, 0, 0), 8: (128, 128, 128), 9: (192, 192, 192)}
_NAMES = {(255, 0, 0): "RED", (255, 255, 0): "YELLOW", (0, 255, 0): "GREEN", (0, 255, 255): "CYAN",
          (0, 0, 255): "BLUE", (255, 0, 255): "MAGENTA", (0, 0, 0): "BLACK", (255, 255, 255): "WHITE"}


class LineCollector(cairo.Context):
    """A Cairo context that notes every path it strokes or fills, in device units, before drawing it."""

    lines: list
    fills: list

    def stroke(self) -> None:
        self._note("stroke")
        super().stroke()

    def stroke_preserve(self) -> None:
        self._note("stroke")
        super().stroke_preserve()

    def fill(self) -> None:
        self._note("fill")
        super().fill()

    def fill_preserve(self) -> None:
        self._note("fill")
        super().fill_preserve()

    def _note(self, kind: str) -> None:
        colour = _solid_rgb(self.get_source())
        if colour is None:
            return
        m = self.get_matrix()
        scale = math.sqrt(abs(m.xx * m.yy - m.xy * m.yx))  # dash lengths are in user units; the path is not
        dashes, offset = self.get_dash()
        self.save()
        self.identity_matrix()                       # the path is read back in device units
        self.set_tolerance(TOLERANCE_MM * POINTS_PER_MM * DEVICE_SCALE)
        runs = _runs(self.copy_path_flat())
        self.restore()
        if kind == "stroke" and dashes and any(dashes):
            runs = [piece for run in runs for piece in _dashed(run, [d * scale for d in dashes], offset * scale)]
        (self.lines if kind == "stroke" else self.fills).append((colour, runs))


def write_dxf(path: str, draw, width: float, height: float) -> None:
    """Write *path*: *draw(renderer, ctx)* draws one page of *width* x *height* points onto a `LineCollector`."""
    from ..renderers.cairo2d import CairoRenderer

    surface = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA,
                                     cairo.Rectangle(0, 0, width * DEVICE_SCALE, height * DEVICE_SCALE))
    renderer = CairoRenderer()
    ctx = renderer.context_for(surface, DEVICE_SCALE, context_type=LineCollector)
    ctx.lines, ctx.fills = [], []
    draw(renderer, ctx)
    surface.finish()
    entities = _entities(ctx.lines, ctx.fills, height)
    with open(path, "w", encoding="ascii", newline="\r\n") as file:
        file.write(_document(entities, width / POINTS_PER_MM, height / POINTS_PER_MM))


def _solid_rgb(source) -> tuple[int, int, int] | None:
    if not isinstance(source, cairo.SolidPattern):
        return None                                  # a gradient or a picture: nothing to outline
    r, g, b, a = source.get_rgba()
    if a <= 0:
        return None
    return round(r * 255), round(g * 255), round(b * 255)


def _runs(path) -> list[tuple[list[tuple[float, float]], bool]]:
    """The flattened path as runs of points, each (points, closed)."""
    runs, points = [], []
    for kind, xy in path:
        if kind == cairo.PATH_MOVE_TO:
            if len(points) > 1:
                runs.append((points, False))
            points = [xy]
        elif kind == cairo.PATH_LINE_TO:
            points.append(xy)
        elif kind == cairo.PATH_CLOSE_PATH:
            if len(points) > 1:
                runs.append((points, True))
            points = [points[0]] if points else []
    if len(points) > 1:
        runs.append((points, False))
    return runs


def _dashed(run, dashes: list[float], offset: float):
    """The dashes of one run, as open runs, following Cairo's dash rule (on, off, on, ... from *offset*)."""
    points, closed = run
    if closed:
        points = points + [points[0]]
    total = sum(dashes)
    if total <= 0:
        return [run]
    index, left, on = 0, dashes[0], True
    offset %= total
    while offset > 0:                                # skip into the pattern by the offset
        step = min(offset, left)
        offset -= step
        left -= step
        if left <= 0:
            index = (index + 1) % len(dashes); left = dashes[index]; on = not on
    pieces, current = [], [points[0]] if on else []
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        length = math.hypot(x2 - x1, y2 - y1)
        done = 0.0
        while length - done > left:
            done += left
            t = done / length
            at = (x1 + (x2 - x1) * t, y1 + (y2 - y1) * t)
            if on:
                current.append(at)
                pieces.append((current, False))
                current = []
            else:
                current = [at]
            index = (index + 1) % len(dashes); left = dashes[index]; on = not on
        left -= length - done
        if on:
            current.append((x2, y2))
    if on and len(current) > 1:
        pieces.append((current, False))
    return [p for p in pieces if len(p[0]) > 1]


def _entities(lines, fills, height: float) -> list[tuple[str, tuple[int, int, int], tuple, bool]]:
    """(layer, colour, points in mm, closed) for every line once, strokes first, then outlines of fills."""
    out, seen = [], set()
    per_mm = POINTS_PER_MM * DEVICE_SCALE
    for colour, runs in lines + fills:
        for points, closed in runs:
            mm = tuple((round(x / per_mm, _ROUND_MM), round((height * DEVICE_SCALE - y) / per_mm, _ROUND_MM))
                       for x, y in points)
            if len(mm) > 2 and mm[-1] == mm[0]:          # ends that meet (a circle is an arc round): a loop
                mm, closed = mm[:-1], True
            key = _loop_key(mm) if closed else min(mm, mm[::-1])
            if key in seen or len(mm) < 2:
                continue
            seen.add(key)
            out.append((layer_name(colour), colour, mm, closed))
    return out


def _loop_key(points: tuple) -> tuple:
    """The same closed loop gives the same key whichever point it starts at and whichever way it runs."""
    keys = []
    for loop in (points, points[::-1]):
        start = loop.index(min(loop))
        keys.append(("loop",) + loop[start:] + loop[:start])
    return min(keys)


def layer_name(colour: tuple[int, int, int]) -> str:
    """The DXF layer of a colour: its name for the eight plain colours, its hex otherwise."""
    return _NAMES.get(colour, "%02X%02X%02X" % colour)


def nearest_aci(colour: tuple[int, int, int]) -> int:
    """The AutoCAD colour index (1 to 9) closest to *colour*; white is 7, as black is, the 'ink' colour."""
    if colour == (255, 255, 255):
        return 7
    return min(_ACI, key=lambda i: sum((a - b) ** 2 for a, b in zip(_ACI[i], colour)))


def _document(entities, width_mm: float, height_mm: float) -> str:
    out: list[str] = []

    def put(code: int, value) -> None:
        out.append(str(code))
        out.append(_number(value) if isinstance(value, float) else str(value))

    put(0, "SECTION"); put(2, "HEADER")
    put(9, "$ACADVER"); put(1, "AC1009")
    put(9, "$INSUNITS"); put(70, 4)
    put(9, "$MEASUREMENT"); put(70, 1)
    put(9, "$EXTMIN"); put(10, 0.0); put(20, 0.0)
    put(9, "$EXTMAX"); put(10, float(width_mm)); put(20, float(height_mm))
    put(0, "ENDSEC")
    layers = {}
    for name, colour, _, _ in entities:
        layers.setdefault(name, nearest_aci(colour))
    put(0, "SECTION"); put(2, "TABLES")
    put(0, "TABLE"); put(2, "LTYPE"); put(70, 1)
    put(0, "LTYPE"); put(2, "CONTINUOUS"); put(70, 0); put(3, "Solid line"); put(72, 65); put(73, 0); put(40, 0.0)
    put(0, "ENDTAB")
    put(0, "TABLE"); put(2, "LAYER"); put(70, len(layers))
    for name, aci in layers.items():
        put(0, "LAYER"); put(2, name); put(70, 0); put(62, aci); put(6, "CONTINUOUS")
    put(0, "ENDTAB")
    put(0, "ENDSEC")
    put(0, "SECTION"); put(2, "ENTITIES")
    for name, _, points, closed in entities:
        if len(points) == 2 and not closed:
            (x1, y1), (x2, y2) = points
            put(0, "LINE"); put(8, name)
            put(10, x1); put(20, y1); put(30, 0.0); put(11, x2); put(21, y2); put(31, 0.0)
            continue
        put(0, "POLYLINE"); put(8, name); put(66, 1); put(10, 0.0); put(20, 0.0); put(30, 0.0); put(70, 1 if closed else 0)
        for x, y in points:
            put(0, "VERTEX"); put(8, name); put(10, x); put(20, y); put(30, 0.0)
        put(0, "SEQEND"); put(8, name)
    put(0, "ENDSEC")
    put(0, "EOF")
    return "\n".join(out) + "\n"


def _number(value: float) -> str:
    text = f"{value:.{_ROUND_MM}f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text
