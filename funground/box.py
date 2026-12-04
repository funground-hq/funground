"""box: a box for a laser cutter, written the way a funground sketch is written.

funground's box library (S-396, S-409; D-199, D-202; guide project 12; contract BX1 to BX6). A sketch asks for it
by name, `from funground import box`: it adds nothing to `f`.

setup() says what the box is: its size, its material and thickness, which faces are left out or loose, the joints
and the hinges. draw() marks the faces (what is cut and what is engraved), then shows the sheet and saves it:

    import funground as f
    from funground import box

    def setup():
        f.size(840, 594)
        box.size(160, 100, 65)                       # width, depth, height in mm, outside
        box.material("MDF", thickness=3, kerf=0.2)   # kerf: ask the shop, or cut a test
        box.loose("B", "on")                         # the top is a loose lid that sits on the walls
        box.hinge("BF")                              # hinged at its back side, with bought hinges
        f.no_loop()

    def draw():
        front()
        box.show()
        box.save("my_box")                           # my_box.pdf, .svg, .dxf at real size; the parts list printed

    def front():
        face = box.face("A")                         # the front, as seen from outside, in mm
        face.circle(24, 19, 8)                       # cut out (red)
        face.engrave()
        face.text("size", 24, 30)                    # engraved (blue)

    f.run()

Faces are lettered as the six views of a technical drawing (ISO 128, ISO 5456-2):

    A front    B top    C left    D right    E bottom    F back

and each face is drawn as its view shows it, from outside, x to the right and y down from its top-left corner, in
mm: A, C, D and F upright (B above each; A has C on its left, C has F on its left, F has D on its left, D has A on
its left); B seen from above with the front (A) at the bottom; E seen from below with the front at the top. First
angle projection (India, Europe) and third angle show each view the same way; they only place the views differently.

Two letters name a side of a face: "BA" is the top face's front side, where the top meets the front.
"""
from __future__ import annotations

import functools
import inspect
import math
import weakref
from contextlib import contextmanager

import funground as f
from funground import api

FACES = "ABCDEF"
NAMES = {"A": "front", "B": "top", "C": "left", "D": "right", "E": "bottom", "F": "back"}

# Each face's neighbours as its view shows them: (above, right, below, left).
NEIGHBOURS = {
    "A": ("B", "D", "E", "C"),
    "B": ("F", "D", "A", "C"),
    "C": ("B", "A", "E", "F"),
    "D": ("B", "F", "E", "A"),
    "E": ("A", "D", "F", "C"),
    "F": ("B", "C", "E", "D"),
}
SIDES = ("above", "right", "below", "left")

# Which face wins a finger joint: it owns the end fingers (and so the corner). Faces of equal rank never meet.
RANK = {"B": 3, "E": 3, "A": 2, "F": 2, "C": 1, "D": 1}
FINGER = 10               # about how wide a finger is, in mm, as gallery 10 and the maker box

JOINTS = ("finger", "butt")
LOOSE = ("on", "in")      # a loose face sits on the edges of the faces round it, or drops in between them
FIT = 0.2                 # the gap all round a face that drops in, unless loose() is given another

# Screen colours for materials people often name; any other name is drawn in a plain colour. Only for the screen.
COLOURS = {"mdf": "#ecd9b4", "plywood": "#e8c99a", "acrylic": "#dff3f7", "cardboard": "#d9b98c"}
OTHER_COLOUR = "#e6e6e6"

SHEETS = {"A4": (297, 210), "A3": (420, 297), "A2": (594, 420)}   # landscape, in mm

# Bolts and nuts for bought hinges. Clearance holes: ISO 273, medium series. Nuts: ISO 4032, (width across flats,
# height). Bolt lengths: the usual stock lengths of small machine screws.
CLEARANCE = {"M2": 2.4, "M2.5": 2.9, "M3": 3.4, "M4": 4.5}
NUT = {"M2": (4, 1.6), "M2.5": (5, 2.0), "M3": (5.5, 2.4), "M4": (7, 3.2)}
BOLT_LENGTHS = (4, 5, 6, 8, 10, 12, 16, 20, 25, 30)
LEAF_PLATE = 1.0          # how thick a small hinge's leaf is, in mm (assumed; measure yours)
HOLE_FROM_PIN = 0.6       # a leaf's holes sit this far across it from the pin (a common small hinge; measure yours)

CUT, ENGRAVE = "red", "blue"   # the colours laser shops read: red is cut, blue is engraved
EDGE, GAP = 8, 4               # mm around a sheet and between the parts on it
LABEL = "saddlebrown"          # the letter of a face that has its own engraving, on the screen only
# Face labels (D-205): engraved on a face with no engraving of its own, to assemble facing inside. Text heights in mm.
LETTER_MM, EDGE_LABEL_MM = 8, 4
LABEL_SPOTS = (0.5, 0.3, 0.7)  # where along a side its label may go, tried in turn until it misses every hole
LABEL_INSET = (2, 5, 8, 11)    # and how far in from the joint's band, mm


class Box:
    """One box. A sketch normally uses the module's functions (box.size(), box.face() ...), which share one Box."""

    def __init__(self) -> None:
        self._size: tuple[float, float, float, bool] | None = None
        self._material: tuple[str, float, float] | None = None
        self._sheet = SHEETS["A3"]
        self._sheet_for: dict[str, tuple[float, float]] = {}   # a material's own sheet size, by material name
        self._joints: dict[frozenset, tuple[str, str | None]] = {}
        self._left_out: set[str] = set()
        self._loose: dict[str, dict] = {}
        self._hinges: list[dict] = []
        self._faces: dict[str, Face] = {}
        self._frame = -1

    # ================================================================== setup(): what the box is
    def size(self, width: float, depth: float, height: float, inside: bool = False) -> None:
        """The box's size in mm: width left to right (C to D), depth front to back (A to F), height bottom to top
        (E to B). Outside sizes, or inside sizes with inside=True."""
        for value in (width, depth, height):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
                raise ValueError(f"box.size(): sizes are numbers of mm above 0, not {value!r}")
        self._size = (width, depth, height, inside)

    def material(self, name: str, thickness: float, kerf: float) -> None:
        """What the box is cut from: a name (it only colours the screen), the sheet's thickness in mm (measure it:
        the fingers are this long) and the kerf in mm (how wide a line the laser burns away: ask the shop)."""
        if thickness <= 0 or kerf < 0:
            raise ValueError("box.material(): thickness must be above 0 mm and kerf 0 mm or more")
        self._material = (str(name), thickness, kerf)

    def sheet(self, size: str | tuple[float, float], material: str | None = None) -> None:
        """The sheet the parts are laid out on: "A4", "A3" (the start) or "A2", landscape, or (width, height) in mm.
        Give material= to size only that material's sheet, e.g. box.sheet("A4", material="acrylic") for a lid."""
        if isinstance(size, str):
            if size not in SHEETS:
                raise ValueError(f"box.sheet(): one of {', '.join(SHEETS)} or (width, height), not {size!r}")
            size = SHEETS[size]
        if material is None:
            self._sheet = tuple(size)
        else:
            self._sheet_for[str(material)] = tuple(size)

    def _sheet_size(self, material: tuple[str, float, float]) -> tuple[float, float]:
        return self._sheet_for.get(material[0], self._sheet)

    def leave_out(self, faces: str) -> None:
        """Make the box without these faces, e.g. "B" for an open tray. The sides they would meet stay straight."""
        for letter in faces.replace(" ", ""):
            _face_letter(letter)
            self._loose.pop(letter, None)
            self._left_out.add(letter)

    def loose(self, letter: str, fit: str = "on", material: str | None = None, thickness: float | None = None,
              kerf: float | None = None, gap: float = FIT) -> None:
        """Make a face a loose part, not joined to the others: a lid, or a panel to screw on.

        fit="on": it sits on the edges of the faces round it and covers them, so it is the box's full size and they
        are its thickness shorter. fit="in": it drops in between them, the inside size less gap mm all round, and
        needs something to rest on (corner posts, a ledge). A loose face may be cut from another material: give its
        name, thickness and kerf (left out, the box's).
        """
        _face_letter(letter)
        if fit not in LOOSE:
            raise ValueError(f"box.loose(): fit is \"on\" or \"in\", not {fit!r}")
        self._left_out.discard(letter)
        self._loose[letter] = {"fit": fit, "material": material, "thickness": thickness, "kerf": kerf, "gap": gap}

    def join(self, sides: str, kind: str) -> None:
        """Set the joint on one or more sides: "BA" is the top face's front side. Give several with spaces.

        "finger": teeth on both faces that slot together (every side starts as this).
        "butt": the first face covers the other face's edge, which is one thickness shorter: "BA" puts the top on the
        front wall, "AB" the front over the top's edge.
        """
        if kind not in JOINTS:
            raise ValueError(f"box.join(): the joint is one of {', '.join(map(repr, JOINTS))}, not {kind!r}")
        for side in sides.split():
            first, _ = _side(side)
            self._joints[frozenset(side)] = (kind, first if kind == "butt" else None)

    def hinge(self, side: str, kind: str = "bought", length: float = 25, leaf: float = 10, bolt: str = "M2",
              count: int = 2, hole: float = 2, pitch: float = 10, inset: float = 6) -> None:
        """Hinge a loose face to the face it meets at this side: box.hinge("BF") hinges the top at its back side.

        kind="bought": bought butt hinges on the outside, count of them, each length mm along the side with leaves
        leaf mm from the pin. Their bolt holes are cut in both faces (two per leaf), sized for bolt ("M2", "M2.5",
        "M3", "M4") with a nut inside; the parts list says which bolts and nuts to buy. The sizes start as a common
        small hinge's, not measured: measure yours.

        kind="thread" (the maintainer's idea, 3 Dec): a row of holes, hole mm across and pitch mm apart, along both
        sides, inset mm from the box's corner; an elastic cord laced through them round the corner holds the lid:
        pulled tight it keeps the box shut, let out it opens like a hinge. The parts list says about how much cord.

        kind="living" (a cut pattern that lets the sheet bend) is not built yet.
        """
        _side(side)
        if kind == "living":
            raise ValueError("box.hinge(): a living hinge is not built yet; use kind=\"bought\" or \"thread\"")
        if kind not in ("bought", "thread"):
            raise ValueError(f"box.hinge(): kind is \"bought\" or \"thread\" (\"living\" is not built yet), not {kind!r}")
        if kind == "thread":
            if hole <= 0 or pitch <= hole or inset <= hole / 2:
                raise ValueError("box.hinge(): a thread hinge needs hole above 0, pitch above hole and inset above "
                                 "half the hole")
            self._hinges.append({"side": side, "kind": kind, "hole": hole, "pitch": pitch, "inset": inset})
            return
        if bolt not in CLEARANCE:
            raise ValueError(f"box.hinge(): bolt is one of {', '.join(CLEARANCE)}, not {bolt!r}")
        if count < 1 or length <= 0 or leaf <= 0:
            raise ValueError("box.hinge(): count, length and leaf must be above 0")
        self._hinges.append({"side": side, "kind": kind, "length": length, "leaf": leaf, "bolt": bolt,
                             "count": count})

    # ================================================================== draw(): marking the faces
    def face(self, letter: str) -> Face:
        """The face to mark, for this frame: face = box.face("A"), then face.circle(...), face.engrave() ...

        Marks are kept for the frame and drawn by show() and save(); a new frame starts with clean faces."""
        _face_letter(letter)
        if letter in self._left_out:
            raise ValueError(f"box.face(): face {letter} ({NAMES[letter]}) is left out")
        self._ready()
        if f.frame_count != self._frame:
            self._faces, self._frame = {}, f.frame_count
        if letter not in self._faces:
            self._faces[letter] = Face(self, letter)
        return self._faces[letter]

    def show(self) -> None:
        """Draw the sheets on the screen, as large as the window allows, with every face and its marks."""
        sheets = self._sheets()
        sizes = [self._sheet_size(material) for material, _ in sheets]
        across = sum(w for w, _ in sizes) + (len(sheets) - 1) * GAP
        per_mm = min(f.width / across, f.height / max(h for _, h in sizes))
        f.background("white")
        left = 0.0
        for (material, letters), (sheet_w, sheet_h) in zip(sheets, sizes):
            with f.saved_state():
                f.translate(left * per_mm, 0)
                f.no_stroke()
                f.fill(COLOURS.get(material[0].lower(), OTHER_COLOUR))     # the material, on the screen only
                f.rect(0, 0, sheet_w * per_mm, sheet_h * per_mm)
                self._draw(f, per_mm, material, letters, on_screen=True)
            left += sheet_w + GAP

    def save(self, name: str) -> None:
        """Save each sheet at its real size as name.pdf, name.svg and name.dxf for the laser cutter (name_<material>
        when the box uses more than one material), and name_assembly.pdf, which shows which face goes where; then
        print the parts list. Red is cut, blue is engraved (the face labels among it, D-205); no background."""
        sheets = self._sheets()
        saved = []
        for material, letters in sheets:
            base = name if len(sheets) == 1 else f"{name}_{material[0]}"
            sheet_w, sheet_h = self._sheet_size(material)
            picture = f.create_graphics(round(f.mm(sheet_w)), round(f.mm(sheet_h)))
            self._draw(picture, f.mm(1), material, letters, on_screen=False)
            for kind in ("pdf", "svg", "dxf"):
                picture.save(f"{base}.{kind}")
            saved.append(base)
        assembly = self._save_assembly(name)
        print(self.report())
        print(f"Saved {', '.join(saved)} as PDF, SVG and DXF: red is cut, blue is engraved. "
              "Print the PDF at 100 % on paper and check it before anything is cut.")
        print(f"Saved {assembly}: which face goes where. Each face without engraving of its own has its letter "
              "engraved, and \"to C\" by the side that meets face C: put those letters inside.")

    # ================================================================== reading the box
    def faces(self) -> list[str]:
        """The letters of the faces the box is made of, loose ones included."""
        return [letter for letter in FACES if letter not in self._left_out]

    def size_of(self, letter: str) -> tuple[float, float]:
        """A face's width and height in mm, as its view shows it."""
        _face_letter(letter)
        self._ready()
        width, depth, height = self._outside()
        across, down = {"A": (width, height), "F": (width, height), "B": (width, depth), "E": (width, depth),
                        "C": (depth, height), "D": (depth, height)}[letter]
        loose = self._loose.get(letter)
        if loose and loose["fit"] == "on":
            return across, down
        above, right, below, left = NEIGHBOURS[letter]
        across -= self._covered(right) + self._covered(left)
        down -= self._covered(above) + self._covered(below)
        if loose:                                  # "in": between the faces round it, less the gap
            t = self._material[1]
            across -= sum(t for n in (right, left) if self._joined(n)) + 2 * loose["gap"]
            down -= sum(t for n in (above, below) if self._joined(n)) + 2 * loose["gap"]
        return across, down

    def joint(self, a: str, b: str) -> str:
        """The joint between two faces that meet: "finger", "butt", "hinge", "loose" or "none" (one left out)."""
        _side(a + b)
        if a in self._left_out or b in self._left_out:
            return "none"
        if any(frozenset(h["side"]) == frozenset(a + b) for h in self._hinges):
            return "hinge"
        if a in self._loose or b in self._loose:
            return "loose"
        return self._joints.get(frozenset(a + b), ("finger", None))[0]

    def report(self) -> str:
        """The parts list: each face, its size, material and joints; then the hinges, bolts and nuts to buy."""
        self.check()
        width, depth, height = self._outside()
        name, t, kerf = self._material
        lines = [f"Box {width:g} x {depth:g} x {height:g} mm outside, {name} {t:g} mm, kerf {kerf:g} mm"]
        for letter in self.faces():
            w, h = self.size_of(letter)
            joints = ", ".join(f"{n} {self.joint(letter, n)}" for n in NEIGHBOURS[letter] if n not in self._left_out)
            extra = ""
            if letter in self._loose:
                m = self._material_of(letter)
                extra = f"  loose, {self._loose[letter]['fit']}"
                if m != self._material:
                    extra += f", {m[0]} {m[1]:g} mm, kerf {m[2]:g} mm"
            lines.append(f"  {letter} {NAMES[letter]:<6} {w:g} x {h:g} mm  ({joints}){extra}")
        if self._left_out:
            lines.append(f"  left out: {', '.join(sorted(self._left_out))}")
        for hinge in self._hinges:
            a, b = hinge["side"]
            if hinge["kind"] == "thread":
                holes = len(self._thread_positions(hinge))
                t = max(self._material_of(a)[1], self._material_of(b)[1])
                cord = holes * (2 * t + 4 * hinge["inset"]) + 300       # round the corner at each hole, 15 cm each end
                lines.append(f"  thread hinge on {hinge['side']} ({NAMES[a]} face, {NAMES[b]} side): {holes} holes of "
                             f"{hinge['hole']:g} mm in each face, {hinge['pitch']:g} mm apart; about "
                             f"{math.ceil(cord / 100) / 10:g} m of elastic cord thinner than {hinge['hole']:g} mm")
                continue
            bolt, count = hinge["bolt"], hinge["count"]
            sheet = max(self._material_of(a)[1], self._material_of(b)[1])
            need = LEAF_PLATE + sheet + NUT[bolt][1] + 1          # through the leaf and the sheet, a nut, 1 mm over
            length = next((n for n in BOLT_LENGTHS if n >= need), BOLT_LENGTHS[-1])
            lines.append(f"  hinges on {hinge['side']} ({NAMES[a]} face, {NAMES[b]} side): {count} bought butt "
                         f"hinges, {hinge['length']:g} mm long, leaves {hinge['leaf']:g} mm from the pin")
            lines.append(f"    {4 * count} x {bolt} x {length} mm bolts and {4 * count} {bolt} nuts "
                         f"({NUT[bolt][0]:g} mm across flats); holes {CLEARANCE[bolt]:g} mm (ISO 273 medium)")
        return "\n".join(lines)

    def check(self) -> None:
        """Stop with a plain message if the box cannot be made as described."""
        self._ready()
        if len(self.faces()) < 2:
            raise ValueError("box: a box needs at least two faces")
        for a in self._loose:
            for b in self._loose:
                if a < b and b in NEIGHBOURS[a] and self._loose[a]["fit"] == self._loose[b]["fit"] == "on":
                    raise ValueError(f"box: loose faces {a} and {b} both sit \"on\" and meet: make one of them \"in\"")
        for top in "BE":
            for side in "AF":
                for end in "CD":
                    corner = [x for x in (top, side, end) if self._joined(x)]
                    owners = [x for x in corner if all(self._beats(x, y) for y in corner if y != x)]
                    if len(corner) > 1 and len(owners) != 1:
                        raise ValueError(f"box: the butt joints at the corner of {', '.join(corner)} go round in a "
                                         "circle, so no face covers that corner. Change the order of one of them")
        for hinge in self._hinges:
            a, b = hinge["side"]
            ons = [x for x in (a, b) if self._loose.get(x, {}).get("fit") == "on"]
            if len(ons) != 1 or not self._joined(b if ons == [a] else a):
                raise ValueError(f"box: the hinge on {hinge['side']} needs one face loose \"on\" (the lid) and the "
                                 "other joined to the box, e.g. box.loose(\"B\", \"on\") and box.hinge(\"BF\")")
        for letter in self.faces():
            w, h = self.size_of(letter)
            if w <= 0 or h <= 0:
                raise ValueError(f"box: face {letter} has no size left: make the box bigger or the sheet thinner")
        for material, letters in self._sheets():
            self._layout(material, letters)

    # ================================================================== the geometry
    def _ready(self) -> None:
        if self._size is None or self._material is None:
            raise RuntimeError("box: say the box's size and material in setup(): box.size(width, depth, height) and "
                               "box.material(name, thickness=..., kerf=...)")

    def _outside(self) -> tuple[float, float, float]:
        width, depth, height, inside = self._size
        grow = 2 * self._material[1] if inside else 0
        return width + grow, depth + grow, height + grow

    def _material_of(self, letter: str) -> tuple[str, float, float]:
        loose = self._loose.get(letter)
        if not loose:
            return self._material
        name, t, kerf = self._material
        return (loose["material"] or name, loose["thickness"] or t, kerf if loose["kerf"] is None else loose["kerf"])

    def _joined(self, letter: str) -> bool:
        """Whether a face is part of the joined box: not left out and not loose."""
        return letter not in self._left_out and letter not in self._loose

    def _covered(self, letter: str) -> float:
        """How much shorter a face is on the side where it meets letter: a loose face sitting on it covers it."""
        loose = self._loose.get(letter)
        return self._material_of(letter)[1] if loose and loose["fit"] == "on" else 0

    def _beats(self, mine: str, other: str) -> bool:
        """Whether this face owns the contested parts of the side it shares with other."""
        if not self._joined(other):
            return True
        kind, cover = self._joints.get(frozenset(mine + other), ("finger", None))
        if kind == "butt":
            return cover == mine
        return RANK[mine] > RANK[other]

    def _pieces(self, length: float, mine: str, other: str) -> list[tuple[float, float]]:
        """The pieces of the border band along a side that this face owns, as (start, size) in mm."""
        t = self._material[1]
        inside = length - 2 * t
        if not self._joined(other):
            return [(t, inside)]
        kind, _ = self._joints.get(frozenset(mine + other), ("finger", None))
        if kind == "butt":
            return [(t, inside)] if self._beats(mine, other) else []
        count = max(1, round(inside / FINGER))
        if count % 2 == 0:
            count += 1                   # odd, so both ends belong to the same face and the side reads the same both ways
        size = inside / count
        first = 0 if self._beats(mine, other) else 1
        return [(t + k * size, size) for k in range(first, count, 2)]

    def outline(self, letter: str):
        """The face's shape in mm, as drawn (no kerf, no holes), as a funground path."""
        w, h = self.size_of(letter)
        if letter in self._loose:
            return f.path().rect(0, 0, w, h)
        t = self._material[1]
        above, right, below, left = NEIGHBOURS[letter]
        shape = f.path().rect(t, t, w - 2 * t, h - 2 * t)
        for other, y in ((above, 0), (below, h - t)):
            for x, size in self._pieces(w, letter, other):
                shape = shape | f.path().rect(x, y, size, t)
        for other, x in ((left, 0), (right, w - t)):
            for y, size in self._pieces(h, letter, other):
                shape = shape | f.path().rect(x, y, t, size)
        for x, y, across, down in ((0, 0, left, above), (w - t, 0, right, above),
                                   (0, h - t, left, below), (w - t, h - t, right, below)):
            if self._beats(letter, across) and self._beats(letter, down):
                shape = shape | f.path().rect(x, y, t, t)
        return shape

    def _hinge_holes(self, letter: str) -> list:
        """The bolt holes the hinges need in this face, in its mm."""
        holes = []
        for hinge in self._hinges:
            if letter not in hinge["side"]:
                continue
            other = hinge["side"].replace(letter, "", 1)
            w, h = self.size_of(letter)
            side = SIDES[NEIGHBOURS[letter].index(other)]
            length = w if side in ("above", "below") else h
            # The pin lies along the box's outer corner. On the lid that is its own edge; on the wall it is the lid's
            # thickness beyond the wall's edge, because the lid sits on the wall.
            if hinge["kind"] == "thread":
                d = hinge["inset"] - self._covered(other)
                for along in self._thread_positions(hinge):
                    x, y = {"above": (along, d), "below": (along, h - d),
                            "left": (d, along), "right": (w - d, along)}[side]
                    holes.append(f.path().circle(x, y, hinge["hole"]))
                continue
            d = hinge["leaf"] * HOLE_FROM_PIN - self._covered(other)
            for k in range(hinge["count"]):
                middle = length * (2 * k + 1) / (2 * hinge["count"])
                for along in (middle - hinge["length"] / 4, middle + hinge["length"] / 4):
                    x, y = {"above": (along, d), "below": (along, h - d),
                            "left": (d, along), "right": (w - d, along)}[side]
                    holes.append(f.path().circle(x, y, CLEARANCE[hinge["bolt"]]))
        return holes

    def _thread_positions(self, hinge: dict) -> list[float]:
        """Where a thread hinge's holes go along its side, in mm, centred, one pitch apart, clear of the ends."""
        a, b = hinge["side"]
        w, h = self.size_of(a)
        length = w if SIDES[NEIGHBOURS[a].index(b)] in ("above", "below") else h
        room = length - 2 * (self._material[1] + hinge["pitch"] / 2)   # clear of the corners at both ends
        count = max(1, int(room // hinge["pitch"]) + 1)
        start = (length - (count - 1) * hinge["pitch"]) / 2
        return [start + k * hinge["pitch"] for k in range(count)]

    def _check_hole(self, letter: str, hole) -> None:
        """Stop with a plain message if a hole is off its face, or reaches into the band where another face joins."""
        w, h = self.size_of(letter)
        bounds = hole.bounds()
        if bounds is None:
            return
        x, y, across, down = bounds
        if x >= w or y >= h or x + across <= 0 or y + down <= 0:
            raise ValueError(f"box: a hole on face {letter} is off the face ({w:g} x {h:g} mm), at {x:.1f}, {y:.1f}")
        if letter in self._loose:
            return
        t = self._material[1]
        above, right, below, left = NEIGHBOURS[letter]
        for other, inside in ((above, y >= t), (right, x + across <= w - t), (below, y + down <= h - t),
                              (left, x >= t)):
            if self._joined(other) and not inside:
                raise ValueError(f"box: a hole on face {letter} reaches into the {t:g} mm along its side "
                                 f"{letter}{other}, where face {other} joins. Move it at least {t:g} mm from that side")

    def _check_added(self, letter: str, added) -> None:
        """Stop with a plain message if an added shape reaches out past a side where another face joins. A loose face
        is not joined, so its handles may reach out (through a notch the sketch cuts in the face round it)."""
        if letter in self._loose:
            return
        w, h = self.size_of(letter)
        x, y, across, down = added.bounds()
        above, right, below, left = NEIGHBOURS[letter]
        for other, outside in ((above, y < 0), (right, x + across > w), (below, y + down > h), (left, x < 0)):
            if self._joined(other) and outside:
                raise ValueError(f"box: a shape added to face {letter} reaches out past its side {letter}{other}, "
                                 f"where face {other} joins")

    def _labels(self, letter: str, face: Face | None = None, always: bool = False) -> list:
        """The face's labels as paths in its mm (D-205): its letter in the middle and "to C" by each side where another
        face of the box meets it, each placed clear of the holes. None for a face that engraves something of its own
        (its picture shows which face it is), unless always."""
        if face is not None and face.engraved and not always:
            return []
        w, h = self.size_of(letter)
        t = self._material_of(letter)[1]
        holes = [hole.bounds() for hole in self._hinge_holes(letter) + (face.holes if face else [])]
        present = self.faces()
        wanted = [(letter, LETTER_MM, None)] + [(f"to {other}", EDGE_LABEL_MM, side)
                                                for side, other in zip(SIDES, NEIGHBOURS[letter]) if other in present]
        found = []
        for message, size, side in wanted:
            label = self._place_label(message, size, side, w, h, t, holes)
            if label is not None:
                found.append(label)
        return found

    @staticmethod
    def _place_label(message: str, size: float, side: str | None, w: float, h: float, t: float, holes: list):
        """The label's path at the first spot that keeps it inside the joints' bands and off every hole, or None."""
        def clear(bounds) -> bool:
            x, y, across, down = bounds
            if x < t + 0.5 or y < t + 0.5 or x + across > w - t - 0.5 or y + down > h - t - 0.5:
                return False
            return all(x + across < hx - 1 or hx + hw < x - 1 or y + down < hy - 1 or hy + hh < y - 1
                       for hx, hy, hw, hh in holes)
        spots = [(along, 0) for along in LABEL_SPOTS] if side is None else             [(along, inset) for inset in LABEL_INSET for along in LABEL_SPOTS]
        for along, inset in spots:
            x, y, align_x, align_y = {
                None: (w / 2, h / 2 + (along - 0.5) * h, "center", "center"),
                "above": (along * w, t + inset, "center", "top"),
                "below": (along * w, h - t - inset, "center", "bottom"),
                "left": (t + inset, along * h, "left", "center"),
                "right": (w - t - inset, along * h, "right", "center")}[side]
            with f.saved_state():
                f.reset_matrix()                      # text_path keeps the canvas's moves: show() moves to each sheet
                f.text_size(size)
                f.text_align(align_x, align_y)
                path = f.text_path(message, x, y)
            if clear(path.bounds()):
                return path
        return None

    def _save_assembly(self, name: str) -> str:
        """A picture of the faces laid out flat round the front, as the box unfolds (D-205): each face's outline and
        its labels, so the reader sees which edges meet. One A4 page, landscape; not for the cutter."""
        width, depth, height = self._outside()
        # A row C A D F with B above A and E below it: every side that touches in the picture meets in the box.
        cells = {"B": (depth, 0), "C": (0, depth), "A": (depth, depth), "D": (depth + width, depth),
                 "F": (2 * depth + width, depth), "E": (depth, depth + height)}      # top-left of each, in mm
        net_w, net_h = 2 * depth + 2 * width, 2 * depth + height
        page_w, page_h, margin, title = 297, 210, 12, 14
        per_mm = min((page_w - 2 * margin) / net_w, (page_h - 2 * margin - title) / net_h)
        picture = f.create_graphics(round(f.mm(page_w)), round(f.mm(page_h)))
        unit = f.mm(1)
        picture.background("white")
        picture.fill("black")
        picture.no_stroke()
        picture.text_size(5 * unit)
        picture.text_align("left", "top")
        picture.text(f"{name}: how the faces go together. Put the engraved letters inside; a face with your own "
                     "engraving faces out.", margin * unit, margin * unit)
        left = margin + (page_w - 2 * margin - net_w * per_mm) / 2
        top = margin + title
        for letter in self.faces():
            w, h = self.size_of(letter)
            cell_x, cell_y = cells[letter]
            cell_w, cell_h = {"A": (width, height), "F": (width, height), "B": (width, depth), "E": (width, depth),
                              "C": (depth, height), "D": (depth, height)}[letter]
            x = left + (cell_x + (cell_w - w) / 2) * per_mm
            y = top + (cell_y + (cell_h - h) / 2) * per_mm
            picture.no_fill()
            picture.stroke("black")
            picture.stroke_width(1)                       # drawn at the page's scale: 1 point, as the cut lines
            picture.draw_path(self.outline(letter).scale(per_mm).translate(x, y).scale(unit))
            picture.no_stroke()
            picture.fill(ENGRAVE)
            for label in self._labels(letter, always=True):
                picture.draw_path(label.scale(per_mm).translate(x, y).scale(unit))
        picture.save(f"{name}_assembly.pdf")
        return f"{name}_assembly.pdf"

    def _sheets(self) -> list[tuple[tuple[str, float, float], list[str]]]:
        """The faces grouped by what they are cut from: one sheet for each material, the box's own first."""
        self._ready()
        groups: dict[tuple, list[str]] = {}
        for letter in self.faces():
            groups.setdefault(self._material_of(letter), []).append(letter)
        return sorted(groups.items(), key=lambda item: item[0] != self._material)

    def _extent(self, letter: str) -> tuple[float, float, float, float]:
        """The area a face takes on the sheet, in its own mm, as (left, top, right, bottom): the face, and any shape
        added to it (a handle out past its edge)."""
        w, h = self.size_of(letter)
        left, top, right, bottom = 0.0, 0.0, w, h
        face = self._faces.get(letter) if self._frame == f.frame_count else None
        for added in face.adds if face else []:
            x, y, across, down = added.bounds()
            left, top = min(left, x), min(top, y)
            right, bottom = max(right, x + across), max(bottom, y + down)
        return left, top, right, bottom

    def _layout(self, material, letters: list[str]) -> dict[str, tuple[float, float]]:
        """Where each face's (0, 0) goes on its sheet, in mm: in rows, left to right, letters in order."""
        sheet_w, sheet_h = self._sheet_size(material)
        places, x, y, row = {}, EDGE, EDGE, 0.0
        for letter in letters:
            left, top, right, bottom = self._extent(letter)
            w, h = right - left, bottom - top
            if x + w > sheet_w - EDGE and x > EDGE:
                x, y, row = EDGE, y + row + GAP, 0.0
            if x + w > sheet_w - EDGE or y + h > sheet_h - EDGE:
                raise ValueError(f"box: the faces do not fit on a {sheet_w:g} x {sheet_h:g} mm sheet (face {letter} is "
                                 "the first that does not): give box.sheet() a bigger sheet, or make the box smaller")
            places[letter] = (x - left, y - top)
            x, row = x + w + GAP, max(row, h)
        return places

    def _draw(self, canvas, per_mm: float, material, letters: list[str], on_screen: bool) -> None:
        """Draw these faces on canvas (f, or a picture), per_mm canvas units to the millimetre.

        Engraving is drawn in mm under canvas.scale(per_mm). Cuts are paths drawn last at the canvas's own scale, so
        every cut line is 1 unit wide (1 pixel on the screen, 1 point in the files): stroke_width cannot go below 1
        (contract S6), and 1 under the scale would be a millimetre."""
        self.check()
        for letter, (x, y) in self._layout(material, letters).items():
            w, h = self.size_of(letter)
            face = self._faces.get(letter) if self._frame == f.frame_count else None
            labels = self._labels(letter, face)
            canvas.push()
            canvas.scale(per_mm)
            canvas.translate(x, y)
            if on_screen and not labels:                  # under the drawing, so it never hides a line
                canvas.no_stroke()
                canvas.fill(LABEL)
                canvas.text_align("center", "center")
                canvas.text_size(min(w, h) * 0.3)
                canvas.text(letter, w / 2, h / 2)
            canvas.no_stroke()
            canvas.fill(ENGRAVE)
            for label in labels:                          # before the face's marks, which may leave the canvas moved
                canvas.draw_path(label)
            if face is not None:
                face._replay(canvas)
            canvas.pop()
            shape = self.outline(letter)
            for added in face.adds if face else []:
                self._check_added(letter, added)
                shape = shape | added
            for hole in self._hinge_holes(letter) + (face.holes if face else []):
                self._check_hole(letter, hole)
                shape = shape - hole
            kerf = self._material_of(letter)[2]
            if kerf > 0:
                shape = shape | shape.expand_stroke(kerf, join="miter")   # half the kerf bigger all round
            canvas.push()
            canvas.no_fill()
            canvas.stroke(CUT)
            canvas.stroke_width(1)
            for path in [shape] + (face.lines if face else []):
                canvas.draw_path(path.translate(x, y).scale(per_mm))
            canvas.pop()


class Face:
    """One face's marks for a frame, from box.face(letter): funground's drawing commands, in mm from the face's top-left
    corner, as the face's view shows it.

    face.width, face.height: its size in mm. face.thickness: its sheet's. face.letter, face.name.

    face.cut() (the start) makes what follows cut: a closed shape (circle, ellipse, rect, square, triangle, quad,
    polygon, text, or a closed path given to draw_path) is cut out of the face, as a hole, a port, or a notch where it
    crosses a free side; it comes out its drawn size, the kerf allowed for, and must stay a thickness away from a side
    where another face joins. A line, or an open path, is a cut line. face.add() makes a closed shape join the
    outline instead: a handle or a tab out past a free side. face.engrave() makes what follows engraved:
    filled blue, no outline, with any of funground's drawing commands; text is engraved as letter outlines, so the
    cutter needs no font.

    Transforms (face.translate, face.rotate, face.scale, face.push and face.pop, `with face.saved_state():`) work as
    they do on f, for cuts and engraving alike.
    """

    CUTTABLE = ("circle", "ellipse", "rect", "square", "triangle", "quad", "polygon")
    ENGRAVE_ONLY = frozenset({"point", "arc", "bezier", "curve", "begin_shape", "vertex", "bezier_vertex",
                              "quadratic_vertex", "curve_vertex", "begin_contour", "end_contour", "end_shape",
                              "text_box", "text_on_path", "image"})
    STYLE = frozenset({"fill", "no_fill", "stroke", "no_stroke", "stroke_width", "stroke_cap", "stroke_join",
                       "miter_limit", "stroke_dash", "no_dash", "opacity", "blend_mode", "color_mode",
                       "text_size", "text_font", "text_align", "text_style", "text_leading", "text_tracking",
                       "text_features", "font_variations", "text_fallback", "curve_tightness"})
    TEXT_STYLE = frozenset(name for name in STYLE if name.startswith(("text_", "font_")))

    def __init__(self, box: Box, letter: str) -> None:
        self.letter, self.name = letter, NAMES[letter]
        self.width, self.height = box.size_of(letter)
        self.thickness = box._material_of(letter)[1]
        self.holes: list = []                # closed cut shapes, in the face's mm
        self.lines: list = []                # open cut lines
        self.adds: list = []                 # closed shapes added to the face (a handle, a tab)
        self._ops: list[tuple] = []          # the engraving and its styles and transforms, replayed by show() and save()
        self.engraved = False                # whether it engraves anything of its own (then it gets no labels, D-205)
        self._mode = "cut"
        self._moves: list[tuple] = []        # the face's translate, rotate and scale calls, so a cut can follow them
        self._saved: list[list[tuple]] = []
        self._untracked = ""                 # a transform that cuts cannot follow

    def _replay(self, canvas) -> None:
        depth = 0
        for name, args, kwargs in self._ops:
            if name == "text":
                canvas.draw_path(canvas.text_path(*args))
                continue
            getattr(canvas, name)(*args, **kwargs)
            depth += {"push": 1, "pop": -1}.get(name, 0)
        for _ in range(depth):                        # a push() the face never popped
            canvas.pop()

    def _record(self, name: str, *args, **kwargs) -> None:
        self._ops.append((name, args, kwargs))

    def _engrave(self, name: str, *args, **kwargs) -> None:
        """Record a mark that is engraved (not a style or a transform)."""
        self.engraved = True
        self._record(name, *args, **kwargs)

    # ---- cut or engrave
    def cut(self) -> None:
        """What is drawn next is cut out of the face (a closed shape) or cut along (a line)."""
        self._mode = "cut"

    def add(self) -> None:
        """What is drawn next is added to the face: a closed shape joins its outline, e.g. a handle out past a free
        side. It may not reach past a side where another face joins."""
        self._mode = "add"

    def engrave(self) -> None:
        """What is drawn next is engraved: filled blue, no outline."""
        self._mode = "engrave"
        self._record("no_stroke")
        self._record("fill", ENGRAVE)

    def _keep(self, path) -> None:
        """Keep a cut, moved by the face's transforms (the last one given acts first, as on the canvas)."""
        if self._untracked:
            raise RuntimeError(f"a cut cannot follow face.{self._untracked}(): use translate, rotate and scale")
        for move, *values in reversed(self._moves):
            path = getattr(path, move)(*values)
        if self._mode == "add":
            if not path.is_closed:
                raise RuntimeError("only a closed shape can be added to a face: a line has no inside to add")
            self.adds.append(path)
        else:
            (self.holes if path.is_closed else self.lines).append(path)

    def draw_path(self, path) -> None:
        if self._mode != "engrave":
            self._keep(path)
        else:
            self._engrave("draw_path", path)

    def line(self, x1: float, y1: float, x2: float, y2: float) -> None:
        if self._mode != "engrave":
            self._keep(f.path().move_to(x1, y1).line_to(x2, y2))
        else:
            self._engrave("line", x1, y1, x2, y2)

    def text(self, message: object, x: float, y: float) -> None:
        """Text at (x, y) mm, as its letters' outlines, so the files need no font. Cut, each letter is cut out."""
        if self._mode != "engrave":
            with f.saved_state():                     # the face's text settings, to measure the letters
                f.reset_matrix()                      # and none of the canvas's moves: text_path would keep them
                for name, args, kwargs in self._ops:
                    if name in self.TEXT_STYLE:
                        getattr(f, name)(*args, **kwargs)
                path = f.text_path(message, x, y)
            self._keep(path)
        else:
            self._engrave("text", message, x, y)

    def __getattr__(self, name: str):
        if name in self.CUTTABLE:
            def shape(*args):
                if self._mode != "engrave":
                    self._keep(getattr(f.path(), name)(*args))
                else:
                    self._engrave(name, *args)
            return shape
        if name in self.ENGRAVE_ONLY:
            def engrave_only(*args, **kwargs):
                if self._mode != "engrave":
                    raise RuntimeError(f"face.{name}() can only be engraved for now: call face.engrave() first, "
                                       "or cut the shape with face.draw_path(f.path()...)")
                self._engrave(name, *args, **kwargs)
            return engrave_only
        if name in self.STYLE:
            return lambda *args, **kwargs: self._record(name, *args, **kwargs)
        raise AttributeError(f"a face has no {name!r}: it draws with funground's shapes, text, paths, styles and "
                             "transforms, in mm")

    # ---- transforms, mirrored so cuts follow them
    def translate(self, dx: float, dy: float) -> None:
        self._moves.append(("translate", dx, dy))
        self._record("translate", dx, dy)

    def rotate(self, degrees: float) -> None:
        self._moves.append(("rotate", degrees))
        self._record("rotate", degrees)

    def scale(self, sx: float, sy: float | None = None) -> None:
        sy = sx if sy is None else sy
        self._moves.append(("scale", sx, sy))
        self._record("scale", sx, sy)

    def push(self) -> None:
        self._saved.append(list(self._moves))
        self._record("push")

    def pop(self) -> None:
        if self._saved:
            self._moves = self._saved.pop()
            self._record("pop")

    @contextmanager
    def saved_state(self):
        self.push()
        try:
            yield
        finally:
            self.pop()

    def reset_matrix(self) -> None:
        raise RuntimeError("face.reset_matrix() would leave the face: use face.push() and face.pop() instead")

    def shear_x(self, degrees: float) -> None:
        self._untracked = "shear_x"
        self._record("shear_x", degrees)

    def shear_y(self, degrees: float) -> None:
        self._untracked = "shear_y"
        self._record("shear_y", degrees)

    def __repr__(self) -> str:
        return f"<Face {self.letter} ({self.name}) {self.width:g} x {self.height:g} mm>"


def _face_letter(letter: str) -> None:
    if not isinstance(letter, str) or len(letter) != 1 or letter not in FACES:
        raise ValueError(f"box: a face is one of the letters A to F, not {letter!r}")


def _side(side: str) -> tuple[str, str]:
    """Check a side such as "BA" (the top face's front side) and return its two letters."""
    if not isinstance(side, str) or len(side) != 2:
        raise ValueError(f"box: a side is two face letters such as \"BA\" (the top face's front side), not {side!r}")
    a, b = side
    _face_letter(a)
    _face_letter(b)
    if b not in NEIGHBOURS[a]:
        raise ValueError(f"box: faces {a} and {b} are opposite each other, so {side!r} is not a side")
    return a, b


# ====================================================================== the sketch's box
_box = Box()
_sketch: weakref.ref | None = None     # the sketch _box belongs to


def _the_box() -> Box:
    """The running sketch's box. Each sketch starts with a new one, so where sketches run one after another in the
    same Python (Play, a notebook, the tests) a box takes no lid or hinge from the sketch before it."""
    global _box, _sketch
    sketch = api.canvas_sketch()
    if _sketch is None or _sketch() is not sketch:
        _box, _sketch = Box(), weakref.ref(sketch)
    return _box


def _for_the_sketch(name: str):
    """A module function that calls the Box method of this name on the running sketch's box."""
    method = getattr(Box, name)

    @functools.wraps(method)
    def call(*args, **kwargs):
        return getattr(_the_box(), name)(*args, **kwargs)

    parameters = list(inspect.signature(method).parameters.values())[1:]      # without self
    call.__signature__ = inspect.signature(method).replace(parameters=parameters)
    return call


size, material, sheet, leave_out, loose = (_for_the_sketch(name) for name in
                                           ("size", "material", "sheet", "leave_out", "loose"))
join, hinge, face, show, save, report = (_for_the_sketch(name) for name in
                                         ("join", "hinge", "face", "show", "save", "report"))
faces, size_of, joint, outline, check = (_for_the_sketch(name) for name in
                                         ("faces", "size_of", "joint", "outline", "check"))
