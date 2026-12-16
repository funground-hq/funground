"""Design it: draw your cup's profile with the mouse (day 1 of the 3-day project, FS-S-009).

Click to place the corners of half a cup, cut down the middle: the left edge of the grid is the middle of the cup,
and the grid is in millimetres. Go round the outline once: along the bottom, up the outside, over the rim, down
the inside, back to the middle. The right half of the window shows the cup it makes, spun round the middle.
Keys: backspace takes the last corner away · c clears · s saves cup_profile.3mf and prints your PROFILE, to paste
into the physics example for day 2. It also predicts how far your cup can lean before it tips: day 2 tests that.
Lesson: docs/solid/ladder/3_days.md.
"""
import math

import funground as f
from funground import solid

SCALE = 4             # pixels for one millimetre on the grid
LEFT, FLOOR_Y = 40, 440    # where the grid's (0, 0) is on the screen
PLA = 1.24            # grams in one cubic centimetre

# a cup to start from (as in the physics example): replace it with your own clicks
PROFILE = [(0, 0), (30, 0), (32, 60), (28, 60), (26, 4), (0, 4)]


def to_mm(x, y):
    """A click on the screen as (radius, height) in mm, to the nearest half millimetre."""
    return (round((x - LEFT) / SCALE * 2) / 2, round((FLOOR_Y - y) / SCALE * 2) / 2)


def balance(profile):
    """The height of the cup's balance point (its centre of mass), in mm, from the profile alone.

    Each slice of the profile, spun round, weighs in proportion to its area times how far it is from the middle
    (a ring far out is longer). So the balance height is the average height, weighted by area x radius."""
    weight = moment = 0.0
    a = profile[0]
    for b, c in zip(profile[1:], profile[2:]):            # cut the profile into triangles from its first corner
        area = ((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2
        r = (a[0], b[0], c[0])
        z = (a[1], b[1], c[1])
        weight += area * sum(r) / 3
        moment += area * (sum(ri * zi for ri, zi in zip(r, z)) + sum(r) * sum(z)) / 12
    return moment / weight if weight else 0.0


def lean(profile):
    """How far the cup can lean, in degrees, before its balance point passes the edge of its base."""
    base = max((r for r, z in profile if z == 0), default=0.0)
    height = balance(profile)
    return math.degrees(math.atan2(base, height)) if height > 0 else 90.0


def make_cup(profile):
    return solid.revolve(profile, sides=48)


def report(profile):
    cup = make_cup(profile)
    return (f"{cup.volume / 1000 * PLA:.0f} g of PLA if printed solid · leans {lean(profile):.0f}° before it tips"
            f" · printable: {cup.is_printable()}")


# what the numbers assume: both are predictions to test on days 2 and 3, not measurements (ADR-P3)
ASSUMPTIONS = [
    f"weight (typical): PLA at {PLA} g/cm³, 100% solid; a print with infill weighs less",
    "lean (your prediction): a solid cup of one material, tipped on the edge of its base; "
    "day 2's physics world measures its own balance point from the mesh it is given",
]


profile = list(PROFILE)
cup = make_cup(profile)


def setup():
    f.size(800, 480)
    print(report(profile))
    for line in ASSUMPTIONS:
        print("·", line)


def draw():
    f.background(250)
    f.stroke(225)
    for mm in range(0, 101, 5):                           # the grid, a line every 5 mm
        f.line(LEFT + mm * SCALE, FLOOR_Y, LEFT + mm * SCALE, FLOOR_Y - 100 * SCALE)
        f.line(LEFT, FLOOR_Y - mm * SCALE, LEFT + 100 * SCALE, FLOOR_Y - mm * SCALE)
    f.stroke("darkorange")
    f.stroke_width(2)
    points = [(LEFT + r * SCALE, FLOOR_Y - z * SCALE) for r, z in profile]
    for a, b in zip(points, points[1:] + points[:1]):
        f.line(*a, *b)
    f.no_stroke()
    if len(profile) >= 3 and cup is not None:
        f.fill("darkorange")
        solid.draw(cup, 600, 240, 300, turn=f.mouse_x, tilt=25)
    f.fill(40)
    f.text_size(14)
    f.text("click: a corner · backspace: undo · c: clear · s: save", 20, 22)


def mouse_pressed():
    global cup
    if f.mouse_x < LEFT + 100 * SCALE:
        profile.append(to_mm(f.mouse_x, f.mouse_y))
        cup = _try_cup()


def key_pressed():
    global cup
    if f.key == "backspace" and profile:
        profile.pop()
    elif f.key == "c":
        profile.clear()
    elif f.key == "s" and cup is not None:
        cup.save("cup_profile.3mf")
        print("PROFILE =", profile)
        print(report(profile))
        for line in ASSUMPTIONS:
            print("·", line)
    cup = _try_cup()


def _try_cup():
    """The cup, or None while the outline has no area yet (fewer than three corners, or all in a line)."""
    try:
        return make_cup(profile) if len(profile) >= 3 else None
    except ValueError:
        return None


f.run()
