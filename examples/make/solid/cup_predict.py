"""Predict, then measure: how much does the cup hold? (the 3-hour exploration, FS-S-008)

First work out on paper how much the cup holds, with the formula for a cone with its top cut off (a frustum).
Then run this. The computer measures the real cup, and its answer is a little smaller. Why? The cup is not
perfectly round: a computer makes a circle out of flat sides, like a coin with many edges. This sketch makes the
same cup with 8, 16, 64 and 256 sides, prints the prediction, the measurement and the difference, and in the last
column works the difference out from the flat sides alone. Cover that column first and try to explain it yourself.
Lesson: docs/solid/ladder/3_hours.md.
"""
import math

import funground as f
from funground import solid

HEIGHT = 80           # mm, as in cup_spark.py
RADIUS = 30           # mm, the outside at the bottom
FLARE = 6             # mm
WALL = 2.5            # mm
FLOOR = 4             # mm
SIDES = [8, 16, 64, 256]

bottom = RADIUS - WALL                 # the inside radius at the floor
top = RADIUS + FLARE - WALL            # the inside radius at the rim
deep = HEIGHT - FLOOR                  # how deep the inside is


def predicted():
    """The frustum formula: pi x depth x (r1² + r1 x r2 + r2²) / 3, in millilitres."""
    return math.pi * deep * (bottom ** 2 + bottom * top + top ** 2) / 3 / 1000


def measured(sides):
    """The inside of the cup made by the computer with *sides* flat sides, in millilitres."""
    space = solid.revolve([(0, 0), (bottom, 0), (top, deep), (0, deep)], sides=sides)
    return space.volume / 1000


def cut_off(sides):
    """How much the flat sides cut off. A shape with n flat sides, its corners on a circle, covers
    n x sin(360° / n) / (2 x pi) of the circle; every slice of the cup loses the same share."""
    share = sides * math.sin(2 * math.pi / sides) / (2 * math.pi)
    return predicted() * (1 - share)


rows = [(n, predicted(), measured(n)) for n in SIDES]


def setup():
    f.size(640, 360)
    print(f"{'sides':>5}  {'predicted':>10}  {'measured':>10}  {'difference':>10}  {'flat sides cut off':>18}")
    for n, p, m in rows:
        print(f"{n:>5}  {p:>8.2f} ml  {m:>8.2f} ml  {p - m:>7.3f} ml  {cut_off(n):>15.3f} ml")
    space = solid.revolve([(0, 0), (bottom, 0), (top, deep), (0, deep)], sides=8)
    print("the computer says:", *solid.mesh_resource(space).approximations)


def draw():
    f.background(245)
    f.text_size(14)
    for i, (n, p, m) in enumerate(rows):
        x = 80 + i * 160
        f.fill("steelblue")
        solid.draw(solid.revolve([(0, 0), (bottom, 0), (top, deep), (0, deep)], sides=n), x, 150, 130, tilt=60)
        f.fill(40)
        f.text(f"{n} sides", x - 30, 260)
        f.text(f"{m:.1f} ml", x - 30, 282)
    f.text(f"predicted with the formula: {predicted():.1f} ml", 20, 330)


f.run()
