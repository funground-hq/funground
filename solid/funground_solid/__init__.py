"""The solid library: objects you can 3D print, made in code (S-447 spike, ADR-009, D-224).

This is the separate package ``funground-solid`` (``funground_solid``), as funground-ml is: ``python -m pip install
funground-solid`` brings it with manifold3d and numpy. Bring it in with one line, then every call says ``solid.``::

    import funground as f
    from funground import solid

    tag = solid.box(50, 30, 3) - solid.cylinder(10, 8).translate(-18, 0, -1)
    tag.save("tag.3mf")

Lengths are millimetres and z is up, as in a slicer. Angles are degrees. A drawn path or a list of points becomes a
solid with extrude() or revolve(); its numbers are read as millimetres. A drawn path's y is flipped so that it reads
the same way seen from above as it did on the canvas; typed (x, y) points count y upward, as on a graph.

The library imports the core, and the core never imports it (ADR-007): ``funground/solid/__init__.py`` in the core
is a stub that imports this package, or says in one sentence that it is a separate install. The code is in the underscore modules beside
this file: ``_model`` (the Solid and its tree, plain data), ``_engine`` (the only user of manifold3d), ``_files``
(3MF and STL) and the preview below. **A spike:** the names here are provisional until the maintainer approves them
(ADR-007, "the maintainer approves each library's names before it is built").
"""
from __future__ import annotations

import math

from funground import api
from funground.geometry import contours
from funground.paths import PathBuilder
from . import _blend, _checks, _engine, _fit, _printers, _resource, _sketch, _svg, _sweep, _text
from ._resource import MeshResource
from ._model import Blend, Box, Cylinder, Extrude, Revolve, Solid, Sphere, Sweep, number, orient, positive

__all__ = ["box", "cylinder", "sphere", "extrude", "revolve", "sweep", "blend", "draw", "render", "mesh_resource", "MeshResource",
           "printer", "printers", "check", "svg_shape", "sketch_shape", "text_shape", "relief", "lithophane", "save", "load", "standoff", "clashes", "Solid"]

_ROUND = 64            # sides of a round solid by default: smooth enough to print, light enough to preview


def _sides(sides) -> int:
    if sides is None:
        return _ROUND
    if isinstance(sides, bool) or not isinstance(sides, int) or sides < 3:
        raise ValueError(f"sides must be a whole number, 3 or more (it is {sides!r})")
    return sides


def box(width: float, depth: float, height: float, center: bool = False) -> Solid:
    """Make a box, width (x) by depth (y) by height (z) millimetres.

    It sits on the bed with one corner at (0, 0, 0). With center=True its middle is at (0, 0, 0).

    Example:
        plate = solid.box(60, 40, 3)
    """
    return Solid(Box(positive(width, "width"), positive(depth, "depth"), positive(height, "height"), bool(center)))


def cylinder(height: float, diameter: float, top_diameter: float | None = None, sides: int | None = None,
             center: bool = False) -> Solid:
    """Make a cylinder standing on the bed, height millimetres tall and diameter millimetres across.

    Round things take a diameter, as f.circle() does and as calipers measure: cylinder(10, 3) is a rod 3 mm across.
    Give top_diameter to make a cone (0 for a point). sides is how many flat sides the round edge has; the default
    is 64. With center=True it is centred on (0, 0, 0) up and down as well.

    Example:
        hole = solid.cylinder(10, 6)
    """
    d = positive(diameter, "diameter")
    top = d if top_diameter is None else number(top_diameter, "top_diameter")
    if top < 0:
        raise ValueError("top_diameter must be 0 or more")
    return Solid(Cylinder(positive(height, "height"), d / 2, top / 2, _sides(sides), bool(center)))


def standoff(height: float, diameter: float = 6, pilot: float = 2.5) -> Solid:
    """Make a standoff: a post to screw a circuit board to, height millimetres tall, standing on the bed.

    Its middle is at (0, 0); translate() it under the board's hole. A pilot hole pilot mm across goes down its
    middle, smaller than the screw on purpose, so a self-tapping screw cuts its own thread as it goes in. The
    defaults suit an M3 screw: a post 6 mm across, a pilot 2.5 mm across (typical, not checked: measure your
    screws). Stood on a floor, the floor closes the hole's bottom.

    Example:
        post = solid.standoff(5).translate(10, 10, 2)        # under a hole 10 mm in, on a 2 mm floor
    """
    h, d, p = positive(height, "height"), positive(diameter, "diameter"), positive(pilot, "pilot")
    if p >= d:
        raise ValueError(f"standoff(): the pilot hole ({p:g} mm) must be narrower than the post ({d:g} mm)")
    return cylinder(h, d) - cylinder(h + 2, p).translate(0, 0, -1)


def clashes(parts) -> list:
    """Every pair of parts that overlap, and by how much, largest first: [(name, name, mm³), ...].

    parts is a dict, {name: solid}, or a list of solids (named "part 1", "part 2", ...). Parts that only touch do
    not count. Check a whole assembly before printing: a screw biting into its own standoff is meant, any other
    overlap is a mistake, such as a hole a millimetre off. Round parts are many-sided, so an overlap is a little
    under what the formula for true circles gives.

    Example:
        for a, b, overlap in solid.clashes({"board": board, "screw 1": screw, "standoff 1": post}):
            print(a, "and", b, "overlap by", round(overlap, 1), "mm³")
    """
    return _fit.clashes(parts)


def sphere(diameter: float, sides: int | None = None) -> Solid:
    """Make a ball diameter millimetres across, centred on (0, 0, 0).

    Example:
        bead = solid.sphere(16).translate(0, 0, 8)
    """
    return Solid(Sphere(positive(diameter, "diameter") / 2, _sides(sides)))


_FLATNESS = 0.05      # mm: a drawn path's curves become flat segments no further than this from the curve


def _gap(fine, coarse) -> float:
    """The furthest any point of *fine* (the curve, finely sampled) lies from the polyline *coarse*.

    Both rings run the same way round the same curve, so the nearest segment is found by walking forward from the
    last one, not by searching them all."""
    def distance(p, a, b):
        ax, ay = b[0] - a[0], b[1] - a[1]
        length2 = ax * ax + ay * ay
        t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / length2))
        return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)

    segments = list(zip(coarse, coarse[1:] + coarse[:1]))
    worst, at = 0.0, 0
    for p in fine:
        best, best_at = distance(p, *segments[at]), at
        for step in range(1, 4):                          # the next few segments: a fine point never skips more
            k = (at + step) % len(segments)
            d = distance(p, *segments[k])
            if d < best:
                best, best_at = d, k
        at = best_at
        worst = max(worst, best)
    return worst


def _polygons(shape) -> tuple[tuple, float]:
    """A drawn path, one list of (x, y) points, or a list of such lists, as outlines in mm, and how far (mm) the
    outlines' flat segments sit from a drawn path's curves (0 for typed points, which are the shape itself).

    A drawn path's y is flipped, because the canvas counts y downward: the shape reads the same seen from above as
    it did on the canvas. Typed points are read as on a graph, y upward, so (radius, height) means what it says."""
    flip = isinstance(shape, PathBuilder)
    flattened = 0.0
    if flip:
        rings = [pts for pts, _closed in contours(shape._path, _FLATNESS)]
        fine = [pts for pts, _closed in contours(shape._path, _FLATNESS / 64)]
        if len(fine) == len(rings):
            flattened = max((_gap(f_ring, c_ring) for f_ring, c_ring in zip(fine, rings) if len(c_ring) > 1),
                            default=0.0)
        else:                                             # cannot happen for one path; say the bound if it does
            flattened = _FLATNESS
    elif isinstance(shape, (list, tuple)) and shape and all(isinstance(p, (list, tuple)) and len(p) == 2
                                                            and not isinstance(p[0], (list, tuple)) for p in shape):
        rings = [shape]
    elif isinstance(shape, (list, tuple)) and shape:
        rings = list(shape)
    else:
        raise TypeError("the shape must be a path (from f.path() or f.text_path()) or a list of (x, y) points, "
                        f"not {type(shape).__name__}")
    sign = -1.0 if flip else 1.0
    read = [[(number(x, "x"), sign * number(y, "y")) for x, y in ring] for ring in rings]
    polys = orient(read)
    if not polys:
        raise ValueError("the shape has no area: it needs at least three points that are not in a line")
    return polys, flattened


def extrude(shape, height: float, twist: float = 0, top_scale: float = 1) -> Solid:
    """Lift a flat shape straight up into a solid, height millimetres tall.

    The shape is a path (f.path(), f.text_path(), f.svg_paths()) or a list of (x, y) points. Its numbers are read
    as millimetres. A path reads as it looks on the canvas, seen from above; typed points count y upward, as on a
    graph. Holes in it (the middle of an "o") stay holes. twist turns the top by that many degrees;
    top_scale makes the top bigger or smaller than the bottom.

    Example:
        f.text_size(12)
        name = solid.extrude(f.text_path("Asha", 0, 0), 2)
    """
    t = number(twist, "twist")
    s = number(top_scale, "top_scale")
    if s < 0:
        raise ValueError("top_scale must be 0 or more")
    polys, flattened = _polygons(shape)
    return Solid(Extrude(polys, positive(height, "height"), t, s, flattened))


def revolve(shape, degrees: float = 360, sides: int | None = None) -> Solid:
    """Spin a flat shape around the up (z) axis, as on a potter's wheel.

    The shape is a half outline: its x is the distance from the axis (0 or more) and its y the height. Typed
    points count y upward; a drawn path is read as it looks on the canvas, so up the canvas is up.

    Example:
        vase = solid.revolve([(0, 0), (20, 0), (12, 40), (16, 60), (0, 60)])
    """
    d = number(degrees, "degrees")
    if not 0 < d <= 360:
        raise ValueError("degrees must be more than 0 and at most 360")
    # revolve spins about the 2D y axis, which becomes z: the drawing's up stays up.
    polys, flattened = _polygons(shape)
    return Solid(Revolve(polys, d, _sides(sides), flattened))


def sweep(shape, path, closed: bool = False) -> Solid:
    """Carry a flat shape along a path in space, as icing is piped: a handle, a spring, a ring, a rail.

    The shape is a path or a list of (x, y) points, in mm, as for extrude(); its (0, 0) rides on the path. The
    path is a list of points (x, y, z), or (x, y) on the bed, in mm. At each point the shape is set square to the
    path and does not spin about it. closed=True joins the path's end to its start, for a ring with no ends.
    More points round the bends: a bend tighter than the shape is wide makes the solid cross itself, which is an
    error that names the sharpest bend.

    Example:
        hoop = [(30 * math.cos(math.radians(a)), 30 * math.sin(math.radians(a))) for a in range(0, 360, 10)]
        bangle = solid.sweep([(-3, -4), (3, -4), (3, 4), (-3, 4)], hoop, closed=True)
    """
    if not isinstance(closed, bool):
        raise TypeError("sweep(): closed is True or False")
    polys, flattened = _polygons(shape)
    points = _sweep.check_path(path, closed)
    _sweep.check_crossing(polys, points, closed)
    return Solid(Sweep(polys, points, closed, flattened))


# -- the preview --------------------------------------------------------------------------------------------------

def blend(shapes, heights) -> Solid:
    """Blend one outline into another as it rises: a square foot that becomes a round rim, a star that becomes a
    flower.

    shapes is a list of two or more outlines, each a path or a list of (x, y) points in mm, as for extrude(), with
    no holes. heights says how high each one is laid, in mm, going up. Between two outlines the sides are
    straight. Points are matched going round each outline the same way from its right-hand side, so outlines that
    are alike blend smoothly; two that would cross each other on the way are an error that says so.

    Example:
        foot = [(-20, -20), (20, -20), (20, 20), (-20, 20)]
        rim = [(15 * math.cos(math.radians(a)), 15 * math.sin(math.radians(a))) for a in range(0, 360, 5)]
        pot = solid.blend([foot, rim], [0, 60])
    """
    if not isinstance(shapes, (list, tuple)) or isinstance(shapes, (str, bytes)) or len(shapes) < 2:
        raise TypeError("blend(): shapes is a list of two or more outlines")
    if not isinstance(heights, (list, tuple)) or len(heights) != len(shapes):
        raise TypeError(f"blend(): heights is a list of one height (mm) for each outline: {len(shapes)} of them")
    zs = tuple(number(z, "height") for z in heights)
    for k in range(len(zs) - 1):
        if zs[k + 1] <= zs[k]:
            raise ValueError(f"blend(): each outline must be higher than the one before (outline {k + 1} is at "
                             f"{zs[k + 1]:g} mm, outline {k} at {zs[k]:g} mm)")
    outlines, flattened = [], 0.0
    for k, shape in enumerate(shapes):
        polys, gap = _polygons(shape)
        if len(polys) != 1:
            raise ValueError(f"blend(): outline {k} has {len(polys)} outlines in it; blend takes one each, with no "
                             "holes. For a hollow form, blend the outside and the inside and take one from the other")
        outlines.append(polys[0])
        flattened = max(flattened, gap)
    _blend.check(outlines, zs)
    return Solid(Blend(tuple(outlines), zs, flattened))


# -- the preview --------------------------------------------------------------------------------------------------

def _preview_cache(s: Solid) -> dict:
    """The solid's middle and radius, kept on the solid."""
    if s._preview is None:
        x0, y0, z0, x1, y1, z1 = _engine.bounds(s)
        radius = 0.5 * math.dist((x0, y0, z0), (x1, y1, z1)) or 1.0
        centre = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        s._preview = {"centre": centre, "radius": radius}
    return s._preview


def _preview_mesh(s: Solid, scale: float):
    """The preview's mesh for a drawing *scale* pixels per mm, read from the solid's mesh resource (FS-S-001) and
    turned back into mm. Details under half a pixel are simplified away; long edges are split to a tenth of the
    radius for the far-to-near sort (S-454)."""
    radius = _preview_cache(s)["radius"]
    tolerance = 0.5 / scale if scale > 0 else 0.0
    bucket = 2.0 ** math.floor(math.log2(tolerance)) if tolerance > 0 else 0.0   # one mesh per doubling of size
    resource = _resource.mesh_resource(s, bucket, radius / 10)
    return resource.vertices.astype("float64") / _resource.METRES_PER_MM, resource.triangles


def _solids(s, name: str) -> list[Solid]:
    """One solid, or a list of them, as a list; anything else is a clear error."""
    solids = list(s) if isinstance(s, (list, tuple)) else [s]
    if not solids:
        raise ValueError(f"{name}() needs at least one solid")
    for one in solids:
        if not isinstance(one, Solid):
            raise TypeError(f"{name}() needs a solid, not {type(one).__name__}")
    return solids


def _colours(color, count: int) -> list:
    """The colour argument as one colour (or None) for each of *count* solids."""
    if isinstance(color, (list, tuple)) and color and not isinstance(color[0], (int, float)):
        if len(color) != count:
            raise ValueError(f"give one colour for each solid: {count} solids, {len(color)} colours")
        return list(color)
    return [color] * count


def _rgb(colour) -> tuple[int, int, int]:
    """A colour as (r, g, b); None is the current fill colour (teal if there is none)."""
    from funground.color import parse_in_mode
    if colour is None:
        current = api.active_sketch()._states.current.fill
        return (current.red, current.green, current.blue) if current is not None else (90, 160, 150)
    c = parse_in_mode(colour)
    return (c.red, c.green, c.blue)


def draw(s, x: float, y: float, size: float = 200, turn: float = -30, tilt: float = 30, color=None) -> None:
    """Draw a solid on the canvas, shaded, so you can see it while you make it.

    It is drawn in the current fill colour, centred on (x, y) and fitted to a square size pixels wide. turn spins
    it about its up axis and tilt is how far you look down on it, both in degrees: tilt=90 looks straight down,
    0 from the side. Turn it with the mouse by giving turn=f.mouse_x.

    Give a list of solids to draw them together, placed where translate() and rotate() put them, and a list of colours
    to give each its own. The quick preview paints far to near, so solids that pass through each other can show
    the wrong one in front where they cross; render() always gets it right. It also leaves out details smaller
    than half a pixel, which the printed object keeps: solid.mesh_resource(s).approximations says what else is
    close rather than exact.

    Example:
        f.fill("orange")
        solid.draw(tag, f.width / 2, f.height / 2, 300, turn=f.mouse_x)

    See also: render
    """
    solids = _solids(s, "draw")
    rgbs = [_rgb(c) for c in _colours(color, len(solids))]
    x, y = number(x, "x"), number(y, "y")
    turn, tilt = number(turn, "turn"), number(tilt, "tilt")
    if len(solids) == 1:
        cache = _preview_cache(solids[0])
        centre, radius = cache["centre"], cache["radius"]
    else:                                              # fit the box round all of them
        boxes = [_engine.bounds(one) for one in solids]
        lo = [min(b[i] for b in boxes) for i in range(3)]
        hi = [max(b[i + 3] for b in boxes) for i in range(3)]
        centre = tuple((a + b) / 2 for a, b in zip(lo, hi))
        radius = 0.5 * math.dist(lo, hi) or 1.0
    scale = number(size, "size") / (2 * radius)
    meshes = [_preview_mesh(one, scale) for one in solids]
    from . import _raster
    runs = _raster.preview_parts(meshes, centre, scale, x, y, turn, tilt)
    api.push()
    api.stroke_width(1)
    for part, shade, tris in runs:
        r, g, b = rgbs[part]
        c = (round(r * shade), round(g * shade), round(b * shade))
        api.fill(*c)
        api.stroke(*c)                                 # the same colour hides the seams between triangles
        if len(tris) == 1:
            api.polygon([tuple(p) for p in tris[0]])
        else:                                          # neighbours in painting order with one shade: one path
            p = api.path()
            for tri in tris:
                p.polygon([tuple(q) for q in tri])
            api.draw_path(p)
    api.pop()


# -- the mesh for others ------------------------------------------------------------------------------------------

def svg_shape(file: str, width: float | None = None) -> PathBuilder:
    """Read a drawing from an SVG file as one shape, at its true size in millimetres, ready for extrude() or revolve().

    Draw a logo, a cookie cutter or a plate in Inkscape, Illustrator, Figma or any program that saves SVG, then make
    it solid. A file whose size is in mm, cm, inches or points comes in at exactly that size. A file in pixels does
    not say how big it is: it is read at 96 pixels to the inch (72 for Adobe Illustrator, which means points), and
    a warning says the size it got. Give width to choose the size yourself.

    What would print is what is dark on the page: shapes are painted in order, a coloured or black one adds, a
    white one takes away, and a white background is ignored. Outlines with no fill (a laser-cutting file) count by
    what they enclose; an outline inside another is a hole.

    Parameters:
        file: the SVG file. A relative name is looked for next to your sketch first, then in the current folder.
        width: the shape's width in mm. The height follows, keeping its proportions.

    Returns:
        A path, as from f.path() or f.text_path(), in millimetres, where the drawing was on its page.

    Example:
        logo = solid.svg_shape("logo.svg", width=60)
        badge = solid.extrude(logo, 3)
        badge.save("badge.3mf")

    See also: extrude, revolve
    """
    return _svg.svg_shape(file, width)


def text_shape(message, height: float, font=None, style: str = "normal", spacing: float = 1.0) -> PathBuilder:
    """Turn a word into one shape whose capital letters are height mm tall, ready for extrude() or stamp().

    f.text_size() sets the font's em, which is taller than its letters: f.text_size(12) gives capitals about 8.7 mm
    tall. text_shape() measures the font's capital H and sizes the word so a capital is exactly height mm. Letters
    with tails, such as g and y, go below; the dots on i and j and some round letters reach a little above. It
    leaves the canvas's own text settings as they were.

    Parameters:
        message: what to write. A new line ("\\n") starts a line below.
        height: how tall a capital letter is, in mm.
        font: a font from f.load_font() or f.system_font(), or a font file's name. Leave it out for funground's own.
        style: "normal", "bold", "italic" or "bold_italic". Bold letters print better: their strokes are thicker.
        spacing: how far apart lines are, 1 for usual.

    Returns:
        A path, as from f.path(), solid.svg_shape() or solid.sketch_shape(), in millimetres. The writing starts at
        x = 0 and sits on y = 0, its baseline.

    Example:
        name = solid.text_shape("Asha", 10, style="bold")     # capitals 10 mm tall
        letters = solid.extrude(name, 2)
        letters.save("name.3mf")

    See also: svg_shape, sketch_shape, extrude
    """
    return _text.text_shape(message, height, font, style, spacing)


def sketch_shape(picture=None, width: float | None = None, unit: str = "mm") -> PathBuilder:
    """Turn what your sketch has drawn into one shape in millimetres, ready for extrude() or revolve().

    Draw with funground's own commands, as the gallery's examples do, then make the drawing solid. As everywhere in
    the solid library, a number is a millimetre: f.circle(30, 30, 50) becomes a circle 50 mm across. A drawing made
    for a 640-wide window comes out 640 mm wide, so give width to choose its size. A drawing sized with f.mm(), as
    for a PDF or a laser cutter, counts in points: give unit="pt" and it comes out at its true size.

    What would print is what is dark on the page: shapes are taken in the order drawn, a coloured or black one adds,
    a white one takes away. background() is the paper, whatever its colour. Letters from f.text() count by their
    shapes. Lines with no fill count only when they close: an outline inside another is a hole.

    Parameters:
        picture: a picture from f.create_graphics() or f.layer(). Leave it out for what this frame has drawn on
            the canvas so far.
        width: the shape's width in mm. The height follows, keeping its proportions.
        unit: "mm" (the default): one unit is a millimetre. "pt": one unit is a point, 1/72 inch, as f.mm() counts.

    Returns:
        A path, as from f.path(), f.text_path() or solid.svg_shape(), in millimetres, where it was drawn.

    Example:
        f.fill("black")
        f.circle(30, 30, 50)
        f.fill("white")
        f.circle(30, 30, 10)                  # white: a hole
        coaster = solid.extrude(solid.sketch_shape(), 4)    # 50 mm across, 4 mm tall
        coaster.save("coaster.3mf")

    See also: svg_shape, extrude, revolve
    """
    return _sketch.sketch_shape(picture, width, unit)


def save(s, path: str, color=None, names=None, printer=None, material: str = "PLA") -> None:
    """Save one solid, or several together, in one file, each with its own name and colour: a .3mf for a slicer, or a
    .glb for a 3D program such as Blender.

    Each solid stays a separate object where it was built, so the slicer can print each in its own filament (on a
    printer with several) or move them apart. The file says its unit, millimetres, so each arrives at its true
    size. In a .glb each keeps its place too, and the point that was (0, 0, 0) when it was made is the point the 3D
    program turns it about; solid.load() brings the file back. One solid can also be saved as .stl.

    Arguments:
        s: a solid, or a list of solids.
        path: the file name, ending in .3mf or .glb.
        color: one colour, or a list with one for each solid (any funground colour: "gold", "#336699", (r, g, b)).
            The slicer shows it; which filament prints it is still set in the slicer.
        names: a list of names, one for each solid, that the slicer lists them by.
        printer, material: check each solid first, as solid.check() does, and warn about each problem.

    It then prints what was not checked, once: without a printer, the bed, wall and overhang checks; and always,
    what only the slicer shows (how it fills the part, bridges, whether the first layer sticks).

    Example:
        box = solid.box(40, 40, 20)
        lid = solid.box(40, 40, 3).translate(50, 0, 0)
        solid.save([box, lid], "box_and_lid.3mf", color=["cornflowerblue", "gold"], names=["box", "lid"])

    See also: load, render, check
    """
    from . import _files
    from ._model import _name, rgb_or_none, warn_before_printing
    solids = _solids(s, "save")
    colours = _colours(color, len(solids))
    if names is None:
        labels = [None] * len(solids)
    elif isinstance(names, str):
        labels = [names] if len(solids) == 1 else [f"{names} {k + 1}" for k in range(len(solids))]
    else:
        labels = list(names)
        if len(labels) != len(solids):
            raise ValueError(f"give one name for each solid: {len(solids)} solids, {len(labels)} names")
    warn_before_printing(solids, path, printer, material)
    _files.save_parts([(one, _name(label), rgb_or_none(colour))
                       for one, label, colour in zip(solids, labels, colours)], path)


def load(path: str) -> dict[str, Solid]:
    """Load the objects in a .glb file as solids, each under its name: a part you reshaped in Blender, for example.

    solid.save([...], "cup.glb", names=[...]) takes your parts to a 3D program; this brings them back. Each object is a
    solid again, at its true size and where the file puts it, so you can cut it, join it, check it and print it. It
    comes back as a mesh: its shape is kept, but not the calls that first made it.

    Every object must be a closed surface, as a printer needs. One that is not is an error that names it.

    Arguments:
        path: the file name, ending in .glb (binary glTF 2.0; in Blender, File > Export > glTF 2.0).

    Returns: a dictionary: each object's name, and its solid.

    Example:
        parts = solid.load("cup.glb")
        cup = parts["cup"] - solid.cylinder(200, 6, center=True)      # drill through what came back
        cup.save("cup.3mf")

    See also: save, check
    """
    from . import _glb
    return _glb.load(path)


def relief(picture, width: float, depth: float = 2, base: float = 1) -> Solid:
    """Turn a picture into a relief: a plate whose surface stands higher where the picture is lighter.

    Light parts stand up and dark parts sink, so the picture shows in the shadows when light comes from the side.
    It lies on the bed, the picture's top at the back. The picture is shrunk to points 0.2 mm apart at most (never
    more points than it has pixels); see-through parts count as white.

    Parameters:
        picture: a picture from f.load_image() or f.create_graphics(), or an image file name.
        width: the plate's width in mm. Its depth follows, keeping the picture's proportions.
        depth: how much higher white stands than black, in mm.
        base: how thick black is, in mm: the plate under the picture.

    Returns:
        A Solid. solid.mesh_resource(part).approximations says what it assumes.

    Example:
        tile = solid.relief("moon.png", 80, depth=3)
        tile.save("moon_tile.3mf")

    See also: lithophane, svg_shape
    """
    from . import _relief
    return _relief.relief(picture, width, depth, base)


def lithophane(picture, width: float, thinnest: float = 0.8, thickest: float = 3.0) -> Solid:
    """Turn a picture into a lithophane: a thin plate that shows the picture when you hold it up to a light.

    It is thin where the picture is light, so light glows through there, and thick where it is dark. Print it in
    white, standing up or flat. 0.8 to 3 mm is a common range for white PLA, but how much light gets through depends
    on your filament: print a small one first. It lies on the bed, the picture's top at the back, and reads the
    right way round from its rough side.

    Parameters:
        picture: a picture from f.load_image() or f.create_graphics(), or an image file name.
        width: the plate's width in mm. Its depth follows, keeping the picture's proportions.
        thinnest: how thick white is, in mm.
        thickest: how thick black is, in mm.

    Returns:
        A Solid. solid.mesh_resource(part).approximations says what it assumes, light model included.

    Example:
        window = solid.lithophane("cat.jpg", 100)
        window.save("cat_lithophane.3mf")

    See also: relief
    """
    from . import _relief
    return _relief.lithophane(picture, width, thinnest, thickest)


def printers() -> tuple[str, ...]:
    """The names of the 3D printers funground knows, for solid.printer() and solid.check().

    Each one's bed size, nozzle and temperatures are typical for it, not yet checked: check yours. Not listed? Give yours by
    its numbers: solid.printer(bed=(220, 220, 250), nozzle=0.4).

    Example:
        for name in solid.printers():
            print(solid.printer(name))

    See also: printer, check
    """
    return _printers.printers()


def printer(name: str | None = None, *, bed=None, nozzle: float = 0.4, nozzle_max: float | None = None,
            bed_max: float | None = None, enclosed: bool | None = None) -> _printers.Printer:
    """A 3D printer, chosen by its name, or your own given by its bed size and nozzle width.

    Parameters:
        name: a name from solid.printers(), such as "Prusa MK4" (capitals and spaces do not matter).
        bed: instead of a name, (width, depth, height) in mm: the biggest part your printer can print.
        nozzle: your nozzle's width in mm (0.4 on most printers).
        nozzle_max, bed_max: for your own printer, the hottest its nozzle and bed get, in °C, if you know them.
        enclosed: for your own printer, True if it has a closed case.

    Returns:
        A Printer: name, bed, nozzle, nozzle_max and bed_max (the hottest each gets, in °C), enclosed (a closed case)
        and source (where the numbers come from). With no name and no bed, a typical printer.

    Example:
        mine = solid.printer("Prusa MK4")
        print(mine.bed)                      # (250, 210, 220)

    See also: printers, check
    """
    return _printers.printer(name, bed=bed, nozzle=nozzle, nozzle_max=nozzle_max, bed_max=bed_max, enclosed=enclosed)


def check(s: Solid, printer=None, material: str = "PLA") -> _checks.PrintCheck:
    """Check a solid before printing it: does it fit the printer, and can the printer print the material?

    Each check gives one sentence: ok (it passed), PROBLEM (a limit is broken, with the number, the limit and where
    the limit comes from), or not checked (the check did not run, so it is never counted as passed).

    Parameters:
        s: the solid.
        printer: a name from solid.printers(), or a printer from solid.printer(); a typical printer if not given.
        material: "PLA" (the default), "PETG", "ABS", "ASA" or "TPU".

    Returns:
        A PrintCheck. Print it to read every sentence; .ok is True when no check found a problem, .problems lists
        the problems and .unknowns the checks that did not run. Each sentence keeps its numbers in .values.

    Example:
        tag = solid.box(300, 20, 3)
        result = solid.check(tag, "Prusa MINI+")
        print(result)                        # PROBLEM  too big for the bed: 300 x 20 x 3 mm ...

    See also: printer, printers
    """
    return _checks.check(s, printer, material)


def mesh_resource(s: Solid) -> MeshResource:
    """The solid's triangles for a 3D scene, a physics world or a file: in metres, z up, keyed by content.

    A solid is measured in millimetres, as for printing; a 3D scene and a physics world measure in metres. This
    gives the solid's mesh in metres, with a key that is the same whenever the mesh is the same, and says where the
    mesh is only close to the shape you asked for (round sides are flat faces, for example), and by how much.

    Returns:
        A MeshResource: key, vertices (n x 3, float32, metres), triangles (m x 3, int32), exact (True or False),
        approximations (one line each: print it for its sentence; line.values holds its numbers) and rounding
        (how far float32 moved any point, in mm).

    Example:
        from funground import solid

        cup = solid.cylinder(40, 40) - solid.cylinder(40, 36).translate(0, 0, 2)
        mesh = solid.mesh_resource(cup)
        print(mesh.key, len(mesh.triangles))
        for line in mesh.approximations:
            print(line)

    See also: render
    """
    if isinstance(s, Solid) and not _engine.is_printable(s):
        raise ValueError("this solid is empty, so it has no mesh. Check that a cut (-) did not remove everything")
    return _resource.mesh_resource(s)


# -- the picture --------------------------------------------------------------------------------------------------

def render(s, width: int = 400, height: int | None = None, turn: float = -30, tilt: float = 30,
           style: str = "shaded", color=None, sun=None, shadow: bool = True, edges: bool | None = None,
           perspective: float = 0, background=None):
    """Make a finished picture of a solid: lit by a sun, with a shadow on the floor and smooth curves.

    draw() is quick and follows the mouse; render() takes longer (about half a second) and looks like a photo of
    the print. Put the picture on the canvas with f.image(), or save it with .save("name.png").

    Arguments:
        s: a solid, or a list of solids to show together (each can have its own colour).
        width, height: the picture's size in pixels; height is width if you leave it out.
        turn, tilt: the view, as in draw(): turn spins round the up axis, tilt=90 looks straight down (a plan),
            tilt=0 from the side (an elevation).
        style: "shaded" (colour and shine), "clay" (a white model, as architects make, with outlines) or
            "lines" (black outlines on white: a drawing).
        color: the colour, or a list of colours, one for each solid. The current fill colour if you leave it out.
        sun: where the sun is, as (compass direction, height), in degrees: (180, 30) is low in the south.
            Leave it out to keep the sun over your left shoulder however you turn.
        shadow: False for no shadows.
        edges: True or False to draw outlines or not; "clay" and "lines" have them, "shaded" does not.
        perspective: how wide the camera sees, in degrees (try 40); 0 keeps parallel lines parallel.
        background: a colour behind the solid; leave it out for a see-through background.

    Returns:
        A picture (as from f.create_graphics()), width by height pixels.

    What the picture does not show: curves look smooth because faces that meet at less than 35 degrees are shaded
    as one curve, but the print has the flat faces. solid.mesh_resource(s).approximations says how far they are
    from the true curve (0.024 mm for a radius of 20 mm with the default 64 sides).

    Example:
        import funground as f
        from funground import solid

        f.size(400, 400)
        vase = solid.cylinder(60, 40, top_diameter=56) - solid.cylinder(60, 36, top_diameter=52).translate(0, 0, 2)
        f.fill("teal")
        picture = solid.render(vase, 400, 400)
        f.image(picture, 0, 0)

    See also: draw
    """
    from . import _raster
    from funground.picture import Picture
    from funground.color import parse_in_mode

    solids = _solids(s, "render")
    if style not in _raster.STYLES:
        raise ValueError(f"style must be one of {', '.join(repr(x) for x in _raster.STYLES)}, not {style!r}")
    w = int(positive(width, "width"))
    h = w if height is None else int(positive(height, "height"))
    parts = []
    for one, colour in zip(solids, _colours(color, len(solids))):
        rgb = _rgb(colour)
        resource = _resource.mesh_resource(one)               # the same mesh three.js and physics get (FS-S-001)
        points = resource.vertices.astype("float64") / _resource.METRES_PER_MM
        triangles = resource.triangles
        if len(triangles):
            parts.append((points, triangles, rgb))
    if not parts:
        raise ValueError("there is nothing to render: the solid is empty")
    back = None
    if background is not None:
        c = parse_in_mode(background)
        back = (c.red, c.green, c.blue)
    if sun is not None:
        sun = (number(sun[0], "sun direction"), number(sun[1], "sun height"))
    bgra = _raster.render(parts, w, h, number(turn, "turn"), number(tilt, "tilt"), style, sun, bool(shadow),
                          edges, number(perspective, "perspective"), back)
    return Picture.from_pixels(w, h, bgra, "solid")
