"""The solid library: objects you can 3D print, made in code (S-447 spike, ADR-009).

Bring it in with one line, then every call says ``solid.``::

    import funground as f
    from funground import solid

    tag = solid.box(50, 30, 3) - solid.cylinder(10, 4).move(-18, 0, -1)
    tag.save("tag.3mf")

Lengths are millimetres and z is up, as in a slicer. Angles are degrees. A drawn path or a list of points becomes a
solid with extrude() or revolve(); its numbers are read as millimetres. A drawn path's y is flipped so that it reads
the same way seen from above as it did on the canvas; typed (x, y) points count y upward, as on a graph.

The library imports the core, and the core never imports it (ADR-007). The code is in the underscore modules beside
this file: ``_model`` (the Solid and its tree, plain data), ``_engine`` (the only user of manifold3d), ``_files``
(3MF and STL) and the preview below. **A spike:** the names here are provisional until the maintainer approves them
(ADR-007, "the maintainer approves each library's names before it is built").
"""
from __future__ import annotations

import math

from .. import api
from ..geometry import contours
from ..paths import PathBuilder
from . import _engine
from ._model import Box, Cylinder, Extrude, Revolve, Solid, Sphere, number, orient, positive

__all__ = ["box", "cylinder", "sphere", "extrude", "revolve", "draw", "render", "Solid"]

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


def cylinder(height: float, radius: float, top_radius: float | None = None, sides: int | None = None,
             center: bool = False) -> Solid:
    """Make a cylinder standing on the bed, height millimetres tall.

    Give top_radius to make a cone (0 for a point). sides is how many flat sides the round edge has; the default
    is 64. With center=True it is centred on (0, 0, 0) up and down as well.

    Example:
        hole = solid.cylinder(10, 3)
    """
    top = positive(radius, "radius") if top_radius is None else number(top_radius, "top_radius")
    if top < 0:
        raise ValueError("top_radius must be 0 or more")
    return Solid(Cylinder(positive(height, "height"), positive(radius, "radius"), top, _sides(sides), bool(center)))


def sphere(radius: float, sides: int | None = None) -> Solid:
    """Make a ball of this radius, centred on (0, 0, 0).

    Example:
        bead = solid.sphere(8).move(0, 0, 8)
    """
    return Solid(Sphere(positive(radius, "radius"), _sides(sides)))


def _polygons(shape) -> tuple:
    """A drawn path, one list of (x, y) points, or a list of such lists, as outlines in mm.

    A drawn path's y is flipped, because the canvas counts y downward: the shape reads the same seen from above as
    it did on the canvas. Typed points are read as on a graph, y upward, so (radius, height) means what it says."""
    flip = isinstance(shape, PathBuilder)
    if flip:
        rings = [pts for pts, _closed in contours(shape._path, 0.05)]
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
    return polys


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
    return Solid(Extrude(_polygons(shape), positive(height, "height"), t, s))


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
    return Solid(Revolve(_polygons(shape), d, _sides(sides)))


# -- the preview --------------------------------------------------------------------------------------------------

def _preview_mesh(s: Solid):
    if s._preview is None:
        x0, y0, z0, x1, y1, z1 = _engine.bounds(s)
        radius = 0.5 * math.dist((x0, y0, z0), (x1, y1, z1)) or 1.0
        points, triangles = _engine.mesh(s, refine=radius / 10)
        normals = []
        for i, j, k in triangles:
            a, b, c = points[i], points[j], points[k]
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
            length = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
            normals.append((n[0] / length, n[1] / length, n[2] / length))
        centre = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        s._preview = (points, triangles, normals, centre, radius)
    return s._preview


def draw(s: Solid, x: float, y: float, size: float = 200, turn: float = -30, tilt: float = 30) -> None:
    """Draw a solid on the canvas, shaded, so you can see it while you make it.

    It is drawn in the current fill colour, centred on (x, y) and fitted to a square size pixels wide. turn spins
    it about its up axis and tilt is how far you look down on it, both in degrees: tilt=90 looks straight down,
    0 from the side. Turn it with the mouse by giving turn=f.mouse_x.

    Example:
        f.fill("orange")
        solid.draw(tag, f.width / 2, f.height / 2, 300, turn=f.mouse_x)

    See also: render
    """
    if not isinstance(s, Solid):
        raise TypeError(f"draw() needs a solid, not {type(s).__name__}")
    points, triangles, normals, (cx, cy, cz), radius = _preview_mesh(s)
    scale = number(size, "size") / (2 * radius)
    ox, oy = number(x, "x"), number(y, "y")
    a, t = math.radians(number(turn, "turn")), math.radians(number(tilt, "tilt"))
    ca, sa, ct, st = math.cos(a), math.sin(a), math.cos(t), math.sin(t)
    # The camera: right r = (1, 0, 0), up u = (0, st, ct), looking along d = (0, ct, -st), after turning the
    # solid by `turn` about z. Orthographic: no perspective, so sizes stay comparable across the object.
    light = (-0.45, 0.6, -0.66)                       # toward the light, in (r, u, d): up, left, in front

    def view(p):
        px, py, pz = p[0] - cx, p[1] - cy, p[2] - cz
        rx, ry = px * ca - py * sa, px * sa + py * ca
        return rx, ry * st + pz * ct, ry * ct - pz * st          # right, up, depth

    projected = [view(p) for p in points]
    faces = []
    for (i, j, k), (nx, ny, nz) in zip(triangles, normals):
        rnx, rny = nx * ca - ny * sa, nx * sa + ny * ca
        nu, nd = rny * st + nz * ct, rny * ct - nz * st
        if nd >= 0:                                    # turned away from the camera
            continue
        shade = 0.35 + 0.65 * max(0.0, rnx * light[0] + nu * light[1] + nd * light[2])
        pa, pb, pc = projected[i], projected[j], projected[k]
        faces.append((pa[2] + pb[2] + pc[2], shade,
                      [(ox + p[0] * scale, oy - p[1] * scale) for p in (pa, pb, pc)]))
    faces.sort(key=lambda face: -face[0])              # far faces first: the painter's algorithm

    colour = api.active_sketch()._states.current.fill
    r, g, b = (colour.red, colour.green, colour.blue) if colour is not None else (90, 160, 150)
    api.push()
    api.stroke_width(1)
    for _depth, shade, tri in faces:
        c = (round(r * shade), round(g * shade), round(b * shade))
        api.fill(*c)
        api.stroke(*c)                                 # the same colour hides the seams between triangles
        api.polygon(tri)
    api.pop()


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

    Example:
        import funground as f
        from funground import solid

        f.size(400, 400)
        vase = solid.cylinder(60, 20, top_radius=28) - solid.cylinder(60, 18, top_radius=26).move(0, 0, 2)
        f.fill("teal")
        picture = solid.render(vase, 400, 400)
        f.image(picture, 0, 0)

    See also: draw
    """
    from . import _raster
    from ..picture import Picture
    from ..color import parse_in_mode

    solids = list(s) if isinstance(s, (list, tuple)) else [s]
    if not solids:
        raise ValueError("render() needs at least one solid")
    for one in solids:
        if not isinstance(one, Solid):
            raise TypeError(f"render() needs solids, not {type(one).__name__}")
    if style not in _raster.STYLES:
        raise ValueError(f"style must be one of {', '.join(repr(x) for x in _raster.STYLES)}, not {style!r}")
    w = int(positive(width, "width"))
    h = w if height is None else int(positive(height, "height"))
    if isinstance(color, (list, tuple)) and color and not isinstance(color[0], (int, float)):
        colours = list(color)
        if len(colours) != len(solids):
            raise ValueError(f"give one colour for each solid: {len(solids)} solids, {len(colours)} colours")
    else:
        colours = [color] * len(solids)
    current = api.active_sketch()._states.current.fill
    parts = []
    for one, colour in zip(solids, colours):
        if colour is None:
            rgb = (current.red, current.green, current.blue) if current is not None else (90, 160, 150)
        else:
            c = parse_in_mode(colour)
            rgb = (c.red, c.green, c.blue)
        points, triangles = _engine.arrays(one)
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
