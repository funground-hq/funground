"""The solid model: a description of an object as plain data (S-447, ADR-009).

A Solid holds a tree of small frozen records: shapes (box, cylinder, sphere, extrude, revolve), moves
(translate, rotate, scale) and joins (union, difference, intersection). No backend is imported here: the tree is
turned into a mesh by ``_engine.py``, the only file that imports manifold3d. Keeping the description as data
means it can be compared in tests and, later, written out for other tools (Objects_3D_Note.md).

Every length is in millimetres, as in a slicer. Angles are in degrees (contract F1).
"""
from __future__ import annotations

from dataclasses import dataclass
from numbers import Real
from pathlib import Path

Polygon = tuple[tuple[float, float], ...]


@dataclass(frozen=True, slots=True)
class Box:
    width: float
    depth: float
    height: float
    center: bool


@dataclass(frozen=True, slots=True)
class Cylinder:
    height: float
    radius: float
    top_radius: float
    sides: int
    center: bool


@dataclass(frozen=True, slots=True)
class Sphere:
    radius: float
    sides: int


@dataclass(frozen=True, slots=True)
class Extrude:
    polygons: tuple[Polygon, ...]
    height: float
    twist: float
    top_scale: float
    flattened: float = 0.0         # mm: how far the outline's flat segments sit from a drawn path's curves (0: typed points)


@dataclass(frozen=True, slots=True)
class Revolve:
    polygons: tuple[Polygon, ...]
    degrees: float
    sides: int
    flattened: float = 0.0         # mm, as for Extrude


@dataclass(frozen=True, slots=True)
class Move:
    child: "Node"
    x: float
    y: float
    z: float


@dataclass(frozen=True, slots=True)
class Turn:
    child: "Node"
    x: float
    y: float
    z: float


@dataclass(frozen=True, slots=True)
class Scale:
    child: "Node"
    x: float
    y: float
    z: float


@dataclass(frozen=True, slots=True)
class Join:
    kind: str                      # "union", "difference" or "intersection"
    children: tuple["Node", ...]


@dataclass(frozen=True, slots=True)
class Stamp:
    child: "Node"                  # what the engine builds: the solid with the drawing raised, pressed or cut
    solid: "Node"                  # the solid before, and the drawing's column: what the mesh approximates
    drawing: "Node"
    depth: float
    how: str                       # "raised", "pressed" or "through"


@dataclass(frozen=True, slots=True, eq=False)
class Heights:
    """A height map: a plate on the bed whose thickness at each point of a grid is given (FS-S-017)."""
    thickness: tuple[tuple[float, ...], ...]     # mm, row by row from the back (the picture's top) to the front
    cell: float                                  # mm between grid points, across and along
    lines: tuple = ()                            # its honest-model lines (_honest.Assumption), made by _relief


@dataclass(frozen=True, slots=True)
class Sweep:
    """A flat shape carried along a path in space (FS-S-035, SOL-7 split 2)."""
    polygons: tuple[Polygon, ...]
    path: tuple[tuple[float, float, float], ...]
    closed: bool
    flattened: float = 0.0


@dataclass(frozen=True, slots=True)
class Hollow:
    """A shell: the solid with its inside taken away, leaving walls at least *wall* mm thick (FS-S-034, SOL-7)."""
    child: "Node"
    wall: float                    # mm: the thinnest the walls may be
    open: str | None               # None, "top" or "bottom": the face left open
    sides: int                     # of the ball the inside is shrunk by


@dataclass(frozen=True, slots=True)
class Blend:
    """One outline turning into another as it rises (FS-S-036, SOL-7 split 3)."""
    outlines: tuple[Polygon, ...]                # one outline each, (x, y) in mm, anticlockwise
    heights: tuple[float, ...]                   # mm, one for each outline, going up
    flattened: float = 0.0


@dataclass(frozen=True, slots=True, eq=False)
class Mesh:
    """A closed surface read from a file (solid.load()): it has points and triangles, and no recipe."""
    points: object                 # an n x 3 array of mm, z-up
    triangles: object              # an m x 3 array of point numbers, anticlockwise seen from outside
    name: str                      # the object's name in the file
    source: str                    # the file's name


Node = Box | Cylinder | Sphere | Extrude | Revolve | Move | Turn | Scale | Join | Stamp | Heights | Sweep | Hollow | Blend | Mesh


def number(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(f"{name} must be a number, not {type(value).__name__}")
    return float(value)


def positive(value, name: str) -> float:
    v = number(value, name)
    if not v > 0:
        raise ValueError(f"{name} must be more than 0 (it is {v:g})")
    return v


HOLLOW_SIDES = 16       # of the ball a solid's inside is shrunk by in hollow(): its walls are at most 2% thick over


class Solid:
    """An object you can print: made in code, measured in millimetres.

    You get one from solid.box(), solid.cylinder(), solid.sphere(), solid.extrude() and solid.revolve(). Join
    solids with + (stick together), - (cut away) and & (keep only the part they share), or with the methods join(),
    cut() and common(), which mean the same. Place one with translate(), rotate() and scale(), or with centered()
    and on_bed(): each gives a new solid and leaves the old one as it was. A solid cannot be changed.

    Draw it on the canvas with solid.draw(), measure it with size and volume, and save it for a slicer with
    save("name.3mf") or save("name.stl").
    """

    __slots__ = ("_node", "_mesh", "_preview", "_resources")

    def __init__(self, node: Node) -> None:
        self._node = node
        self._mesh = None          # filled by _engine on first use
        self._preview = None       # the preview's middle and radius, filled by solid.draw() on first use
        self._resources = None     # mesh resources in metres, by (tolerance, refine): _resource.mesh_resource

    # -- joining ---------------------------------------------------------------------------------------------
    def _join(self, other, kind: str, sign: str) -> "Solid":
        if not isinstance(other, Solid):
            raise TypeError(f"a solid can only be joined to another solid with {sign}, not {type(other).__name__}")
        return Solid(Join(kind, (self._node, other._node)))

    def __add__(self, other):
        return self._join(other, "union", "+")

    def __sub__(self, other):
        return self._join(other, "difference", "-")

    def __and__(self, other):
        return self._join(other, "intersection", "&")

    def join(self, other: "Solid") -> "Solid":
        """The two stuck together: the same as self + other."""
        return self._join(other, "union", "join()")

    def cut(self, other: "Solid") -> "Solid":
        """This solid with other cut away: the same as self - other."""
        return self._join(other, "difference", "cut()")

    def common(self, other: "Solid") -> "Solid":
        """Only the part the two share: the same as self & other."""
        return self._join(other, "intersection", "common()")

    # -- moving ----------------------------------------------------------------------------------------------
    def hollow(self, wall: float, open: str | None = None) -> "Solid":
        """A shell: this solid with its inside taken away, leaving walls wall mm thick, so a print uses less plastic.

        Every wall, the top and the bottom are at least wall mm thick, and at most about 2% thicker. Give open="top"
        to leave the top open, as a cup or a box is; the walls keep their thickness up to the rim. open="bottom"
        leaves the bottom open. A closed shell traps its inside: the slicer prints it hollow, with no way for the
        material inside to get out, which matters for resin printers, not for plastic ones.

        Parameters:
            wall: how thick the walls are, in mm. 1.2 mm or more prints well on a 0.4 mm nozzle.
            open: None (closed all round), "top" or "bottom".

        Example:
            cup = solid.cylinder(80, 60).hollow(2, open="top")       # a cup with 2 mm walls and a 2 mm floor
            print(cup.volume)
        """
        w = positive(wall, "wall")
        if open not in (None, "top", "bottom"):
            raise ValueError(f'hollow(): open is None, "top" or "bottom": the face left open (it is {open!r})')
        return Solid(Hollow(self._node, w, open, HOLLOW_SIDES))

    def translate(self, x: float = 0, y: float = 0, z: float = 0) -> "Solid":
        """A copy moved by x, y and z millimetres. z is up.

        Unlike f.translate() in 2D, which changes where everything after it is drawn, this changes nothing else:
        it gives a new solid, moved."""
        return Solid(Move(self._node, number(x, "x"), number(y, "y"), number(z, "z")))

    def rotate(self, x: float = 0, y: float = 0, z: float = 0) -> "Solid":
        """A copy turned about the x, then y, then z axis, in degrees. rotate(z=90) is a quarter turn seen from above.

        Unlike f.rotate() in 2D, it gives a new solid and changes nothing else."""
        return Solid(Turn(self._node, number(x, "x"), number(y, "y"), number(z, "z")))

    def scale(self, x: float = 1, y: float | None = None, z: float | None = None) -> "Solid":
        """A copy made bigger or smaller. One number scales every way; three scale each axis."""
        sx = positive(x, "x")
        sy = sx if y is None else positive(y, "y")
        sz = sx if z is None else positive(z, "z")
        return Solid(Scale(self._node, sx, sy, sz))

    def mirror(self, axis: str) -> "Solid":
        """A mirror image, reflected in a flat mirror through 0: mirror("x") turns every x into -x.

        A left hand becomes a right hand. Join the two for a symmetrical part: half + half.mirror("x").

        Parameters:
            axis: "x", "y" or "z": the direction that is turned round.

        Example:
            half = solid.extrude([(0, 0), (30, 0), (10, 40), (0, 40)], 5)
            whole = half + half.mirror("x")          # 60 mm wide, the same on both sides of x = 0
        """
        flips = {"x": (-1, 1, 1), "y": (1, -1, 1), "z": (1, 1, -1)}
        if axis not in flips:
            raise ValueError(f'mirror() takes "x", "y" or "z": the direction that is turned round (it is {axis!r})')
        return Solid(Scale(self._node, *flips[axis]))

    def row(self, count: int, x: float = 0, y: float = 0, z: float = 0) -> "Solid":
        """count copies in a row, each moved x, y and z mm further than the one before, joined as one solid.

        The first copy is where this solid is. A row of rows is a grid.

        Example:
            hole = solid.cylinder(10, 3).translate(10, 10, -1)
            holes = hole.row(5, x=12).row(3, y=12)           # 5 across and 3 deep, 12 mm apart
            plate = solid.box(68, 44, 4) - holes
        """
        n = _count(count, "row()")
        dx, dy, dz = (number(v, name) for v, name in ((x, "x"), (y, "y"), (z, "z")))
        return Solid(Join("union", tuple(self._node if i == 0 else Move(self._node, i * dx, i * dy, i * dz)
                                         for i in range(n))))

    def ring(self, count: int, degrees: float = 360) -> "Solid":
        """count copies turned round the up (z) axis, joined as one solid: spokes, teeth, petals.

        Place the solid away from the axis first; each copy is turned round x = 0, y = 0. Round the whole circle
        (degrees=360) the copies are spaced evenly; over a part of it, the first and last are at its two ends.

        Example:
            tooth = solid.box(4, 6, 5).translate(-2, 18, 0)
            teeth = tooth.ring(20)                          # 20 teeth, 18 degrees apart
            gear = solid.cylinder(5, 38) + teeth
        """
        n = _count(count, "ring()")
        d = number(degrees, "degrees")
        if not 0 < d <= 360:
            raise ValueError(f"ring(): degrees must be more than 0 and at most 360 (it is {d:g})")
        step = d / n if d == 360 else (d / (n - 1) if n > 1 else 0.0)
        return Solid(Join("union", tuple(self._node if i == 0 else Turn(self._node, 0, 0, i * step)
                                         for i in range(n))))

    def centered(self) -> "Solid":
        """A copy moved so the middle of its box is at x = 0, y = 0; its bottom stays where it is.

        Example:
            f.text_size(10)
            name = solid.extrude(f.text_path("Asha", 0, 0), 2).centered().translate(0, 0, 3)"""
        from . import _engine
        x0, y0, _z0, x1, y1, _z1 = _engine.bounds(self)
        return self.translate(-(x0 + x1) / 2, -(y0 + y1) / 2, 0)

    def on_bed(self) -> "Solid":
        """A copy moved up or down so its lowest point is at z = 0, on the printer's bed."""
        from . import _engine
        return self.translate(0, 0, -_engine.bounds(self)[2])

    def lay_flat(self) -> "Solid":
        """A copy turned onto the side that prints best, its lowest point on the bed.

        The best side needs the least support (faces leaning out more than 45 degrees past upright), then has the
        most area on the bed, then is the lowest. The sides tried are the six faces of its box and the biggest flat
        faces it could rest on. solid.check() says whether supports are still needed."""
        from . import _orient
        return _orient.lay_flat(self)

    def stamp(self, shape, depth: float = 1, how: str = "raised", side: str = "top", at=(0, 0)) -> "Solid":
        """A copy with a drawing stamped on one side: raised, pressed in, or cut through.

        shape is a path (f.path(), f.text_path(), solid.svg_shape()) or a list of (x, y) points, in millimetres.
        how is "raised" (stands up depth mm), "pressed" (sinks in depth mm) or "through" (a hole of that shape).
        side is "top", "bottom", "front", "back", "left" or "right": the drawing reads as you see it standing in
        front of that side, its middle at the side's middle, moved by at=(x, y) mm. On a curved or sloping side
        the stamp follows the surface. If part of the drawing is past the solid's edge, a warning says how much.

        Example:
            f.text_size(8)
            tag = solid.box(50, 20, 3).stamp(f.text_path("Asha", 0, 0), 0.6)
        """
        from . import _stamp
        return _stamp.stamp(self, shape, depth, how, side, at)

    # -- measuring and saving (the engine does the work) -----------------------------------------------------
    @property
    def size(self) -> tuple[float, float, float]:
        """The width, depth and height of the box around the solid, in millimetres."""
        from . import _engine
        x0, y0, z0, x1, y1, z1 = _engine.bounds(self)
        return (x1 - x0, y1 - y0, z1 - z0)

    def bounds(self) -> tuple[float, float, float, float, float, float] | None:
        """Where the solid is: (x, y, z, width, depth, height) in millimetres, as a path's bounds() gives (x, y, w, h).

        x, y and z are the lowest corner of the box around the solid: its left, front and bottom. width, depth and
        height are its size, as size gives them. Use it to place one part against another.

        Returns:
            Six numbers, or None for an empty solid, which is nowhere.

        Example:
            base = solid.box(60, 40, 5)
            x, y, z, width, depth, height = base.bounds()
            post = solid.cylinder(20, 8).translate(x + width - 6, y + depth / 2, z + height)   # on its top, at the end
        """
        from . import _engine
        if _engine.manifold(self).is_empty():
            return None
        x0, y0, z0, x1, y1, z1 = _engine.bounds(self)
        return (x0, y0, z0, x1 - x0, y1 - y0, z1 - z0)

    @property
    def center(self) -> tuple[float, float, float] | None:
        """The middle of the box around the solid, (x, y, z) in millimetres; None for an empty solid.

        It is the box's middle, not where the solid balances: an L-shaped part's center can be outside it.

        Example:
            cup = solid.cylinder(40, 30).translate(10, 20, 0)
            x, y, z = cup.center             # (10, 20, 20): its axis, half way up
        """
        found = self.bounds()
        if found is None:
            return None
        x, y, z, width, depth, height = found
        return (x + width / 2, y + depth / 2, z + height / 2)

    @property
    def volume(self) -> float:
        """How much material the solid holds, in cubic millimetres."""
        from . import _engine
        return _engine.volume(self)

    def is_printable(self) -> bool:
        """True when the solid is one closed, valid object that a slicer can read; False when it is empty.

        This is exact: it checks the full mesh that save() writes, never the simplified one the preview draws.
        If the 3D engine could not make the solid at all, this raises an error that gives the engine's own reason
        (its status) rather than answering False."""
        from . import _engine
        return _engine.is_printable(self)

    def save(self, path: str, printer=None, material: str = "PLA", color=None, name: str | None = None) -> None:
        """Save the solid for a slicer: a .3mf file (recommended: it says the units are millimetres) or a .stl file.

        Or save it as a .glb file to look at in a 3D viewer, a web page or a game engine (not for printing).

        Give printer (a name from solid.printers()) to check the part first, as solid.check() does: each problem
        found is shown as a warning, and the file is still saved. A .3mf also keeps a color (any funground colour)
        and a name, which the slicer shows; to save several solids in one file, use solid.save().

        A .3mf or .stl then prints what was not checked, so the file never looks checked when it was not: without a
        printer, the bed, wall and overhang checks; and always, what only the slicer shows."""
        from . import _files
        warn_before_printing([self], path, printer, material)
        _files.save_parts([(self, _name(name), rgb_or_none(color))], path)

    def __repr__(self) -> str:
        return f"<Solid {type(self._node).__name__.lower()}>"


def warn_before_printing(solids, path, printer, material) -> None:
    """Before a file for a printer is saved: each problem solid.check() finds, as a warning (the file is saved all
    the same), then what was not checked, printed, so a saved file never looks checked when it was not (SOL-13).

    A .glb is for looking at, not printing, so it says nothing."""
    if Path(str(path)).suffix.lower() not in (".3mf", ".stl"):
        return
    import warnings
    from funground.capabilities import FungroundWarning
    from . import _checks
    name = Path(str(path)).name
    if printer is None:
        unknowns = _checks.not_checked_without_printer()
    else:
        unknowns = []
        for k, one in enumerate(solids):
            which = "" if len(solids) == 1 else f"solid {k + 1}: "
            report = _checks.check(one, printer, material)
            for line in report.problems:
                warnings.warn(f"before printing {name}: {which}{line.subject}: {line.text}", FungroundWarning,
                              stacklevel=3)
            unknowns += [line for line in report.unknowns if line not in unknowns]
    for line in unknowns:
        print(f"{name}, not checked: {line.text}")


def rgb_or_none(color):
    """A colour for a file, as (r, g, b), or None for none: unlike a picture, a file has no current fill colour."""
    if color is None:
        return None
    from funground.color import parse_in_mode
    c = parse_in_mode(color)
    return (c.red, c.green, c.blue)


def _name(name):
    if name is None:
        return None
    if not isinstance(name, str):
        raise TypeError(f"a name must be text, not {type(name).__name__}")
    return name


def _area(poly) -> float:
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))


def _inside(pt, poly) -> bool:
    x, y = pt
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def orient(polygons) -> tuple[Polygon, ...]:
    """Wind each closed outline by how deeply it is nested: an outline counter-clockwise, a hole in it clockwise,
    an island in the hole counter-clockwise again. This is the even-odd rule, and it is what letters need: the
    counter of an "o" is a hole whichever way the font drew it."""
    polys = []
    for poly in polygons:
        pts = [(float(x), float(y)) for x, y in poly]
        if len(pts) > 1 and pts[0] == pts[-1]:
            pts.pop()
        if len(pts) >= 3 and abs(_area(pts)) > 1e-12:
            polys.append(pts)
    out = []
    for i, poly in enumerate(polys):
        depth = sum(1 for j, other in enumerate(polys) if j != i and _inside(poly[0], other))
        ccw = _area(poly) > 0
        if ccw != (depth % 2 == 0):
            poly = poly[::-1]
        out.append(tuple(poly))
    return tuple(out)


def _count(count, who: str) -> int:
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError(f"{who}: count is how many copies, a whole number, 1 or more (it is {count!r})")
    return count
