"""Printed parts for a figure moved by servos, and the numbers a physics world needs from them (SOL-30).

The first step of lane B's 3-week project: a one-servo stand-in. A stiff body stands on an ankle servo, which is
held in a bracket on a foot plate. Before anything is printed, the sketch checks that no two parts clash, and it
works out each printed part's mass and centre of mass, so a physics simulation can use the printed figure's
numbers instead of guesses.

Two helpers live here in the sketch, not in the library: pocket() (a window a servo fits through, with a clearance)
and clashes() (every pair of parts that overlap, as in board_tray.py). centre_of_mass() reads a solid's triangles.
It saves servo_pockets.3mf (a fit test), servo_stand_in.3mf (the three printed parts), rocker_foot.3mf (a curved
foot to swap for the flat one, SOL-31), sg90_stand_in.3mf (physics' SG90 stand-in),
imu_mount.3mf (a mount for its MPU-6050 balance sensor) and servo_stand_in.png.
"""
import itertools
import math

import funground as f
from funground import solid

CLEARANCE = 0.3        # mm each side of a servo in its window (typical, not yet checked: print servo_pockets.3mf)
PLA = 1.24             # g/cm³ (typical for PLA, not checked against your spool)

# Each servo's sizes, in mm, with where each one comes from. "typical" means no drawing could be cited: measure yours.
# The frame: x along the servo's length, y across it, z up its height with the shaft on top, 0 under the tabs.
SERVOS = {
    "SG90": dict(
        length=23.0, width=12.2, height=29.0,
        body_source="Rapid Online's SG90 sheet, 37-1330t; a mirrored TowerPro sheet says 22.2 x 11.8, so the pocket "
                    "fits the larger",
        below=16.0, tab_span=32.2, tab_thick=2.5, hole_gap=27.5, hole=2.0,         # typical: no drawing cited
        shaft_from_end=6.0, shaft=4.8, shaft_tall=4.0, mass=9.0,                  # mass: TowerPro's "9 g" servo
        mass_source="TowerPro sells it as a 9 g micro servo"),
    "MG996R": dict(
        length=40.7, width=19.7, height=42.9,
        body_source="TowerPro's figures, as datasheet mirrors and sellers (Core Electronics, HobbyKing) give them",
        below=27.0, tab_span=54.0, tab_thick=2.5, hole_gap=49.5, hole=4.2,         # typical: no drawing cited
        shaft_from_end=10.0, shaft=6.0, shaft_tall=4.0, mass=55.0,
        mass_source="as Core Electronics and HobbyKing list it"),
}


def servo_shape(s):
    """The servo itself, as a stand-in solid: the body, the tabs, the shaft. Not printed: used to check the fit."""
    body = solid.box(s["length"], s["width"], s["height"]).translate(0, 0, -s["below"])
    tabs = solid.box(s["tab_span"], s["width"], s["tab_thick"]).translate((s["length"] - s["tab_span"]) / 2, 0, 0)
    shaft = solid.cylinder(s["shaft_tall"], s["shaft"]).translate(s["shaft_from_end"], s["width"] / 2,
                                                                  s["height"] - s["below"])
    return body + tabs + shaft


def pocket(s, clearance, thick):
    """A window, thick mm deep, that the servo's body goes through below its tabs, and two holes for the tab screws.
    In the servo's frame, so it cuts the right place in a part placed the same way."""
    c = clearance
    window = solid.box(s["length"] + 2 * c, s["width"] + 2 * c, thick + 2).translate(-c, -c, -thick - 1)
    for x in ((s["length"] - s["hole_gap"]) / 2, (s["length"] + s["hole_gap"]) / 2):
        pilot = s["hole"] * 0.8                    # smaller than the tab's hole, for a self-tapping screw (typical)
        window = window + solid.cylinder(thick + 2, pilot).translate(x, s["width"] / 2, -thick - 1)
    return window


def clashes(parts):
    """Every pair of named parts that overlap, as (name, name, mm³). Parts that only touch do not count."""
    found = []
    for (a, one), (b, other) in itertools.combinations(parts.items(), 2):
        overlap = (one & other).volume
        if overlap > 0.001:
            found.append((a, b, round(overlap, 1)))
    return found


def centre_of_mass(part):
    """Where a solid of even density balances, in mm: each triangle with the origin makes a tetrahedron, and the
    tetrahedra's centres, weighed by their signed volumes, average to the solid's centre."""
    mesh = solid.mesh_resource(part)                     # metres, as a physics world measures
    points = [[c * 1000 for c in p] for p in mesh.vertices.tolist()]
    total, mx, my, mz = 0.0, 0.0, 0.0, 0.0
    for i, j, k in mesh.triangles.tolist():
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = points[i], points[j], points[k]
        v = (ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx)) / 6
        total += v
        mx += v * (ax + bx + cx) / 4
        my += v * (ay + by + cy) / 4
        mz += v * (az + bz + cz) / 4
    return (mx / total, my / total, mz / total)


def corner(part):
    """The lowest corner of the box around a part, in mm: where it is, as size says how big. (The library has no
    name for this yet; the 3-week outline lists it.)"""
    points = solid.mesh_resource(part).vertices.tolist()
    return tuple(round(min(p[axis] for p in points) * 1000, 3) for axis in range(3))


def at(part, x, y):
    """The part moved so its lowest corner is at (x, y) on the bed."""
    cx, cy, cz = corner(part)
    return part.translate(x - cx, y - cy, -cz)


for name, s in SERVOS.items():
    print(f"1. {name}: body {s['length']} x {s['width']} x {s['height']} mm ({s['body_source']}); "
          f"tabs and holes typical")

# -- A fit test: both pockets in one plate, 3 mm thick, as the bracket's wall is -----------------------------------
coupon = solid.box(110, 40, 3)
for (name, s), x in zip(SERVOS.items(), (12, 52)):
    coupon = coupon - pocket(s, CLEARANCE, 3).translate(x, 20 - s["width"] / 2, 3)
coupon.save("servo_pockets.3mf", color="orange", name="servo pockets")
print(f"2. servo_pockets.3mf: an SG90 and an MG996R window, {CLEARANCE} mm clearance each side")

# -- The stand-in: a foot plate, a bracket that holds the MG996R with its shaft level, and a stiff body -------------
s = SERVOS["MG996R"]
WALL = 4               # mm: the bracket's wall, which the servo's tabs screw to
lift = 10              # mm: the servo's lowest side above the foot plate's top
foot = solid.box(120, 80, 4)
HORN = 3               # mm: the gap the servo's horn fills between the servo and the body (typical)


def stand_in(s, body_size, base, shaft_x=None):
    """The bracket, the servo and the body for servo s, on a foot whose flat top is base mm up.

    The servo lies on its side, turned so its shaft points along -y (the ankle's axis), its length along x and its
    width up, lift mm above the foot. The bracket is a wall its tabs screw to, with a flange on the foot. The body,
    body_size = (wide, thick, tall) mm, stands beside the shaft, with a hole the shaft and the horn's hub pass through.
    shaft_x puts the shaft at that x; otherwise the servo is centred on the foot, at x = 60.
    Returns the parts, the ankle's axis (a point it goes through, in mm) and what tests the fit."""
    wide, thick, tall = body_size
    left = 60 - s["length"] / 2 if shaft_x is None else shaft_x - s["shaft_from_end"]
    corner_at = (left, 40, base + lift)
    middle = left + s["length"] / 2                           # the bracket is centred on the servo

    def placed(part):
        return part.rotate(x=90).translate(*corner_at)

    span = s["tab_span"] + 16
    frame = (solid.box(span, WALL, s["width"] + lift + 12).translate(middle - span / 2, 40, base)
             + solid.box(span, 30, 4).translate(middle - span / 2, 40, base))
    shaft_x = corner_at[0] + s["shaft_from_end"]
    shaft_z = corner_at[2] + s["width"] / 2
    front = corner_at[1] - (s["height"] - s["below"])          # the servo's top face, where the shaft comes out
    hole = solid.cylinder(thick + 4, s["shaft"] + 2 * CLEARANCE, center=True).rotate(x=90)
    body = (solid.box(wide, thick, tall).translate(shaft_x - wide / 2, front - HORN - thick, shaft_z - 15)
            - hole.translate(shaft_x, front - HORN - thick / 2, shaft_z))
    return dict(servo=placed(servo_shape(s)), bracket=frame - placed(pocket(s, CLEARANCE, WALL)), body=body,
                axis=(shaft_x, front, shaft_z), frame=frame, placed=placed)


built = stand_in(s, (50, 6, 90), 4)                         # the MG996R, and a stiff plate 90 mm tall
servo, bracket, body = built["servo"], built["bracket"], built["body"]
shaft_x, front, shaft_z = built["axis"]

parts = {"foot": foot, "bracket": bracket, "servo": servo, "body": body}
found = clashes(parts)
print(f"3. clashes with {CLEARANCE} mm clearance: {found if found else 'none'}")
tight = dict(parts, bracket=built["frame"] - built["placed"](pocket(s, -0.3, WALL)))
print(f"3. with -0.3 mm (a window smaller than the servo): {clashes(tight)}")

# -- What the physics world needs: each part's mass and where it balances ------------------------------------------
print(f"4. printed at 100% infill, PLA at {PLA} g/cm³ (typical); at less infill the mass is lower and the centre moves "
      "towards the walls: use the slicer's weight")
for name, part in (("foot", foot), ("bracket", bracket), ("body", body)):
    grams = part.volume / 1000 * PLA
    cx, cy, cz = centre_of_mass(part)
    print(f"4. {name}: {grams:.1f} g, centre of mass ({cx / 1000:.4f}, {cy / 1000:.4f}, {cz / 1000:.4f}) m")
print(f"4. servo: {s['mass']:.0f} g ({s['mass_source']}); its centre taken as its body's middle (typical)")
print(f"4. the ankle turns about the shaft: through ({shaft_x / 1000:.4f}, {front / 1000:.4f}, {shaft_z / 1000:.4f}) m, "
      "along y")

for name, part in (("foot", foot), ("bracket", bracket.lay_flat()), ("body", body.lay_flat())):
    problems = solid.check(part).problems
    print(f"5. {name}, as it prints: {'ok' if not problems else problems[0].subject}")
laid = [at(foot, 0, 0), at(bracket.lay_flat(), 0, 90), at(body.lay_flat(), 80, 90)]
solid.save(laid, "servo_stand_in.3mf", color=["gray", "orange", "steelblue"], names=["foot", "bracket", "body"])
print("5. saved servo_stand_in.3mf: the foot, the bracket and the body")

# -- A rocker foot (SOL-31): a curved underside, so the figure must be balanced, as physics asked -----------------
# Its underside is part of a circle 100 mm in radius, across the foot's length: the axis of the circle runs along y,
# like the ankle's. Its top is flat, 24 mm up, where the flat foot's top was 4 mm up: the bracket and everything on
# it sit the same, 20 mm higher. At the foot's ends the circle is 100 - sqrt(100² - 60²) = 20 mm up, so 4 mm is left.
ROCKER = 100           # mm: the radius physics found balances (funground-physics #38; 40 mm could not be balanced)
TOP = 24               # mm: the rocker foot's flat top
raise_by = TOP - 4
circle = solid.cylinder(80, 2 * ROCKER, sides=256).rotate(x=90).translate(60, 80, ROCKER)    # its middle 100 mm above the bed
rocker = solid.box(120, 80, TOP) & circle
parts_on_top = {"bracket": bracket, "servo": servo, "body": body}
lifted = {name: part.translate(0, 0, raise_by) for name, part in parts_on_top.items()}
found = clashes(dict(lifted, rocker=rocker))
print(f"6. the rocker foot: {[round(n, 1) for n in rocker.size]} mm, clashes: {found if found else 'none'}")
grams = rocker.volume / 1000 * PLA
cx, cy, cz = centre_of_mass(rocker)
print(f"6. rocker foot: {grams:.1f} g, centre of mass ({cx / 1000:.4f}, {cy / 1000:.4f}, {cz / 1000:.4f}) m "
      "(100% infill, as above)")

# Will it rest on its curve? A rocker stands when the centre of mass of all it carries is below the circle's middle:
# tipped, it rolls back. This takes the servo as holding the body still, so all of it moves as one. The servo
# counts at its body's middle; the printed parts at their own centres.
masses = [(rocker.volume / 1000 * PLA, (cx, cy, cz))]
for name in ("bracket", "body"):
    masses.append((lifted[name].volume / 1000 * PLA, centre_of_mass(lifted[name])))
masses.append((s["mass"], centre_of_mass(lifted["servo"])))          # the servo, taken as even all through (typical)
total = sum(m for m, _c in masses)
gx, gz = (sum(m * c[axis] for m, c in masses) / total for axis in (0, 2))
print(f"6. all of it: {total:.0f} g, centre of mass {gz:.1f} mm up; the circle's middle is {ROCKER} mm up: "
      f"{'stable, it rolls back when tipped' if gz < ROCKER else 'UNSTABLE, it rolls over'}")
print("6. so this one is a self-righting toy: held still, it never falls, and a controller has nothing to learn")
lean = math.degrees(math.atan2(gx - 60, ROCKER - gz))
print(f"6. its centre is {gx - 60:+.1f} mm from the foot's middle along x, so it settles tipped {lean:+.1f}° "
      "(it rolls until the centre is under the circle's middle)")

flipped = rocker.lay_flat()                     # flat top down on the bed: the curve faces up, needing no support
problems = solid.check(flipped).problems
print(f"6. rocker foot, as it prints (upside down): {'ok' if not problems else problems[0].subject}")
at(flipped, 0, 0).save("rocker_foot.3mf", color="gray", name="rocker foot")
print("6. saved rocker_foot.3mf")

# -- Physics' stand-in (funground-physics DD-017): an SG90 and a body block, its ankle at the rocker's middle -------
# For a controller to have something to learn, the figure must fall when the servo is held still: its centre of mass
# above the circle's middle. So the ankle is raised to the circle's middle, 100 mm above the rocker's lowest point,
# and the foot is made light: two thin rocker runners and a deck, with a hollow tower up to the bracket.
# The body block is read as 30 mm wide, 220 mm tall and 20 mm thick. FILL is physics' model of a usual print: walls
# and about 15% infill, taken as 30% of the solid's mass, spread evenly, so each centre of mass stays where it is.
# A real print's walls weigh more than its inside, so its centre sits a little nearer the outside than this.
FILL = 0.30
RUNNER, DECK, TUBE = 5, 3, 3          # mm: each runner's thickness, the deck's, and the tower's walls
sg90 = SERVOS["SG90"]
base = ROCKER - lift - sg90["width"] / 2                       # the bracket's flange, so the shaft is 100 mm up
small = stand_in(sg90, (30, 20, 220), base, shaft_x=60)
runners = [solid.box(120, RUNNER, TOP).translate(0, y, 0) & circle for y in (5, 75 - RUNNER)]
deck = solid.box(60, 70, DECK).translate(30, 5, TOP)
span = sg90["tab_span"] + 16
outside = solid.box(span, 30, base - TOP - DECK).translate(60 - span / 2, 40, TOP + DECK)
tower = outside - solid.box(span - 2 * TUBE, 30 - 2 * TUBE, base).translate(60 - span / 2 + TUBE, 40 + TUBE, 0)
figure = {"runner 1": runners[0], "runner 2": runners[1], "deck": deck, "tower": tower,
          "bracket": small["bracket"], "body": small["body"]}
found = clashes(dict(figure, servo=small["servo"]))
ax, ay, az = small["axis"]
print(f"7. the ankle is at ({ax:.1f}, {ay:.1f}, {az:.1f}) mm: over the rocker's lowest point, at its circle's middle; "
      f"clashes: {found if found else 'none'}")
centres = {name: centre_of_mass(part) for name, part in figure.items()}
centres["servo"] = centre_of_mass(small["servo"])
heights = {}
for fill, label in ((1.0, "100% infill"), (FILL, "FILL, 30%")):
    weights = {name: part.volume / 1000 * PLA * fill for name, part in figure.items()}
    weights["servo"] = sg90["mass"]                         # bought, not printed: the same at any infill
    for name in figure:
        cx, cy, cz = centres[name]
        print(f"7. {label}: {name}: {weights[name]:.1f} g, centre of mass "
              f"({cx / 1000:.4f}, {cy / 1000:.4f}, {cz / 1000:.4f}) m")
    total = sum(weights.values())
    gx, gy, gz7 = (sum(weights[n] * centres[n][axis] for n in weights) / total for axis in range(3))
    heights[label] = gz7
    verdict = ("UNSTABLE: held still, it falls, so the servo must roll the foot under it" if gz7 > ROCKER
               else "stable: it rights itself, with nothing to learn")
    print(f"7. {label}: all of it, with the servo's {sg90['mass']:.0f} g: {total:.1f} g, centre of mass "
          f"({gx / 1000:.4f}, {gy / 1000:.4f}, {gz7 / 1000:.4f}) m, {gz7:.1f} mm up against the circle's middle "
          f"at {ROCKER} mm: {verdict}")
print(f"7. the ankle turns about ({ax / 1000:.4f}, {ay / 1000:.4f}, {az / 1000:.4f}) m, along y")

# Each part as it prints: the runners on their sides, the deck flat, the tower standing, the bracket and body flat.
as_printed = {"runner 1": runners[0].rotate(x=90), "runner 2": runners[1].rotate(x=90), "deck": deck, "tower": tower,
              "bracket": small["bracket"].lay_flat(), "body": small["body"].lay_flat()}
for name, part in as_printed.items():
    problems = solid.check(part).problems
    print(f"7. {name}, as it prints: {'ok' if not problems else problems[0].subject}")
spots = {"body": (0, 0), "runner 1": (40, 0), "runner 2": (40, 35), "deck": (40, 70), "tower": (110, 70),
         "bracket": (40, 150)}
solid.save([at(as_printed[name], *spots[name]) for name in spots], "sg90_stand_in.3mf",
           color=["steelblue", "gray", "gray", "gray", "darkgray", "orange"], names=list(spots))
print("7. saved sg90_stand_in.3mf: the six printed parts, apart (glue or screw the runners, deck and tower)")

# -- A mount for the balance sensor: an MPU-6050 on a GY-521 breakout, at the body block's centre ------------------
# Lane B's controller reads tilt from an MPU-6050. Its board screws to two posts on a plate glued to the body's outer
# face (the side away from the servo), level with the body block's centre of mass. The board's long edge runs along
# the body's x and its short edge up the body, its face parallel to the body's, so the chip's axes are the body's.
# Below the plate a trough takes the four wires (VCC, GND, SCL, SDA) down to the ankle, ending above the shaft's hole
# so the horn's screw stays reachable. It prints lying on its back: posts and rails stand up, nothing overhangs.
BOARD = (21.2, 16.4)   # mm: the GY-521's size. Typical, not yet checked: sellers list 20.5 x 15.5 to 21 x 16; no drawing
HOLE_SPAN = 16.0       # mm between its two holes' centres, along the long edge (typical, not yet checked: measure yours)
HOLE_IN = 2.6          # mm from the long edge to each hole's centre (typical, not yet checked)
PILOT = 2.5            # mm across: a hole an M3 screw cuts its own thread into, in PLA (typical)
POST, PLATE = 5, 2     # mm: how far the board stands off the plate, and the plate's thickness
WIRES = 11             # mm: the trough's inside width, for four jumper wires side by side (2.54 mm each)
RAIL = 1.6             # mm: each rail's thickness; they stand 3 mm up
IMU_MASS = 2.0         # g: a GY-521 with its header (typical, not yet checked: weigh yours)
body7 = small["body"]
bx, by, bz = centre_of_mass(body7)
face_y = corner(body7)[1]                                      # the body's outer face, away from the servo
wide, tall = BOARD[0] + 6, BOARD[1] + 4                        # the plate: 3 mm round the board's sides, 2 mm above and below
reach = (bz - tall / 2) - (az + 8)                             # the trough: from the plate down to 8 mm above the ankle
plate = solid.box(wide, tall, PLATE).translate(-wide / 2, 0, 0)
top_row = tall / 2 + BOARD[1] / 2 - HOLE_IN                    # the holes, along the board's top long edge
posts = [solid.cylinder(PLATE + POST, 6).translate(side * HOLE_SPAN / 2, top_row, 0) for side in (-1, 1)]
trough = solid.box(WIRES + 2 * RAIL, reach, PLATE).translate(-(WIRES + 2 * RAIL) / 2, -reach, 0)
for side in (-1, 1):
    trough = trough + solid.box(RAIL, reach + tall / 2 - BOARD[1] / 2 - 1, PLATE + 3).translate(
        side * (WIRES + RAIL) / 2 - RAIL / 2, -reach, 0)
holes = [solid.cylinder(3 * (PLATE + POST), PILOT, center=True).translate(side * HOLE_SPAN / 2, top_row, 0)
         for side in (-1, 1)]
mount_flat = plate + posts[0] + posts[1] + trough - holes[0] - holes[1]    # as it prints: its back, which meets the body, down
# On the figure: its back against the body's outer face, its up the body's up, the board's middle at the body's centre.
mount = mount_flat.rotate(x=90).translate(bx, face_y, bz - tall / 2)   # x stays, the back goes to -y, up to z
found = clashes(dict(figure, servo=small["servo"], mount=mount))
mx, my, mz = centre_of_mass(mount)
print(f"8. the sensor mount: the board's middle at ({bx:.1f}, {face_y - PLATE - POST:.1f}, {bz:.1f}) mm, "
      f"{bz - az:.1f} mm above the ankle; trough {reach:.1f} mm long; clashes: {found if found else 'none'}")
for fill, label in ((1.0, "100% infill"), (FILL, "FILL, 30%")):
    grams = mount.volume / 1000 * PLA * fill
    print(f"8. {label}: sensor mount: {grams:.2f} g, centre of mass ({mx / 1000:.4f}, {my / 1000:.4f}, "
          f"{mz / 1000:.4f}) m; with the board's {IMU_MASS:.0f} g (typical) the figure's centre rises "
          f"from {heights[label]:.1f} mm", end="")
    weights = {name: part.volume / 1000 * PLA * fill for name, part in figure.items()}
    weights["servo"], weights["mount"] = sg90["mass"], grams
    centres["mount"] = (mx, my, mz)
    total = sum(weights.values()) + IMU_MASS
    gz8 = (sum(weights[n] * centres[n][2] for n in weights) + IMU_MASS * bz) / total
    print(f" to {gz8:.1f} mm ({total:.1f} g in all)")
problems = solid.check(mount_flat).problems
print(f"8. sensor mount, as it prints (on its back): {'ok' if not problems else problems[0].subject}")
at(mount_flat, 0, 0).save("imu_mount.3mf", color="darkorange", name="MPU-6050 mount")
print("8. saved imu_mount.3mf: check the X and Y arrows printed on your board point along the body's x and up")

f.size(800, 400)
shown = [foot, bracket, servo, body]
f.image(solid.render(shown, 400, 400, tilt=25, turn=-30, color=["gray", "orange", "black", "steelblue"]), 0, 0)
f.image(solid.render(coupon, 400, 400, tilt=50, color="orange"), 400, 0)
f.save("servo_stand_in.png")
f.show()
