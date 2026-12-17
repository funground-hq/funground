"""A planter whose square foot turns into a round rim, with a flower's waist on the way up.

solid.blend(shapes, heights) lays each outline flat at its height and joins them with straight sides, matching
the outlines point for point as they go round. The square's corners meet the circle at 45 degrees, so the turn
from one to the other looks even. The inside is a blend too, of smaller outlines, taken away from the outside.
Every number at the top changes the planter. It saves square_to_round_planter.3mf and square_to_round_planter.png.
Guide: docs/solid/designers.md.
"""
import math

import funground as f
from funground import solid

FOOT = 70             # mm, the square foot's side
WAIST = 30            # mm, the flower's radius at its waist, to the middle of a petal's edge
PETALS = 6
RIM = 44              # mm, the round rim's radius
HEIGHT = 90           # mm
WAIST_AT = 35         # mm up from the bed
WALL = 2.4            # mm, six lines of a 0.4 mm nozzle
PLINTH = 4            # mm of straight square foot, and the floor: a foot leaning in from the bed ends in a knife edge
HOLE = 4              # mm, the radius of the drain hole


def square(side):
    h = side / 2
    return [(-h, -h), (h, -h), (h, h), (-h, h)]


def flower(radius, depth=4, points=144):
    """A circle with PETALS soft bumps round it."""
    shape = []
    for i in range(points):
        a = 2 * math.pi * i / points
        r = radius + depth * math.cos(PETALS * a)
        shape.append((r * math.cos(a), r * math.sin(a)))
    return shape


def circle(radius, points=144):
    return [(radius * math.cos(2 * math.pi * i / points), radius * math.sin(2 * math.pi * i / points))
            for i in range(points)]


outside = solid.blend([square(FOOT), square(FOOT), flower(WAIST), circle(RIM)], [0, PLINTH, WAIST_AT, HEIGHT])
inside = solid.blend([square(FOOT - 2 * WALL), flower(WAIST - WALL), circle(RIM - WALL)],
                     [PLINTH, WAIST_AT, HEIGHT + 1])    # 1 mm above the rim, so the cut goes through
drain = solid.cylinder(PLINTH + 2, HOLE).move(0, 0, -1)
planter = outside - inside - drain

planter.save("square_to_round_planter.3mf")
print("Saved square_to_round_planter.3mf:", [round(n, 1) for n in planter.size], "mm,",
      round(planter.volume / 1000, 1), "cm³, printable:", planter.is_printable())

f.size(500, 560)
picture = solid.render(planter, 500, 560, tilt=25, color="cadetblue", background="whitesmoke")
picture.save("square_to_round_planter.png")
f.image(picture, 0, 0)
f.show()
