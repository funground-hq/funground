"""A cup that is yours: change one number and watch it change (the 30-minute spark, FS-S-007).

The cup is a profile, a few (radius, height) points in millimetres, spun round like clay on a potter's wheel.
Change one number at the top, run it again, and see what happens to the picture and to the two numbers under it:
how much the cup holds, and how much plastic it takes. Move the mouse left and right to turn the cup.
It saves cup_spark.3mf for a slicer. Lesson: docs/solid/ladder/30_minutes.md.
"""
import funground as f
from funground import solid

HEIGHT = 80           # mm, how tall the cup is
RADIUS = 30           # mm, the outside at the bottom
FLARE = 6             # mm, how much wider the top is than the bottom
WALL = 2.5            # mm, how thick the side is
FLOOR = 4             # mm, how thick the bottom is
PLA = 1.24            # grams in one cubic centimetre of PLA, the usual printing plastic


def outside():
    """The cup's outline, as (radius, height) points: up the outside, over the rim, down the inside."""
    top = RADIUS + FLARE
    return [(0, 0), (RADIUS, 0), (top, HEIGHT), (top - WALL, HEIGHT), (RADIUS - WALL, FLOOR), (0, FLOOR)]


def inside():
    """The space the cup holds: from the floor up to the rim, inside the wall."""
    return [(0, FLOOR), (RADIUS - WALL, FLOOR), (RADIUS + FLARE - WALL, HEIGHT), (0, HEIGHT)]


cup = solid.revolve(outside())
holds = solid.revolve(inside()).volume / 1000          # mm³ to millilitres (cm³)
grams = cup.volume / 1000 * PLA                        # if printed solid, with no air inside
readout = f"holds {holds:.0f} ml · {grams:.0f} g of PLA if printed solid · printable: {cup.is_printable()}"
# what the two numbers assume: the weight is typical, not measured (ADR-P3); the capacity is a model of the inside
assumptions = [
    f"weight (typical): PLA at {PLA} g/cm³, 100% solid; a print with infill weighs less",
    "holds: filled to the brim, inside the flat-sided wall the computer makes (see 3_hours.md)",
]


def setup():
    f.size(500, 500)
    cup.save("cup_spark.3mf")
    print(readout)
    for line in assumptions:
        print("·", line)


def draw():
    f.background(245)
    f.fill("darkorange")
    solid.draw(cup, f.width / 2, f.height / 2 - 20, 360, turn=f.mouse_x, tilt=25)
    f.fill(40)
    f.text_size(16)
    f.text(readout, 20, f.height - 44)
    f.text_size(12)
    f.text(assumptions[0], 20, f.height - 22)


f.run()
