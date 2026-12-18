"""A twisted vase: a wavy outline, lifted and turned as it rises, then hollowed out.

Every number at the top changes the vase. It saves twisted_vase.3mf and twisted_vase.png.
Print it with a 1 mm wall in vase mode, or keep WALL at 2 mm for a sturdy one.
Guide: docs/solid/designers.md.
"""
import math

import funground as f
from funground import solid

HEIGHT = 120          # mm
RADIUS = 32           # mm, at the base
WAVES = 7             # bumps round the outline
DEPTH = 4             # mm, how deep the bumps are
TWIST = 90            # degrees the top turns
TOP = 0.8             # the top's size, compared with the base
WALL = 2              # mm
BASE = 3              # mm, the floor


def outline(radius, depth, points=180):
    """A circle with WAVES bumps on it, as (x, y) points in mm."""
    shape = []
    for i in range(points):
        a = 2 * math.pi * i / points
        r = radius + depth * math.cos(WAVES * a)
        shape.append((r * math.cos(a), r * math.sin(a)))
    return shape


outside = solid.extrude(outline(RADIUS, DEPTH), HEIGHT, twist=TWIST, top_scale=TOP)

# The inside starts on the floor, so it must already be turned and shrunk as much as the outside is at that
# height, and keep turning at the same rate. Otherwise its bumps slide past the outside's and the wall thins to
# half a millimetre on one side of each bump (solid.check() finds it).
start = 1 + (TOP - 1) * BASE / HEIGHT                   # the outside's size at the floor
rim = 1 + (TOP - 1) * (HEIGHT + 1) / HEIGHT             # ... and 1 mm above the rim, so the cut goes through
inside = solid.extrude(outline(RADIUS - WALL, DEPTH), HEIGHT - BASE + 1,
                       twist=TWIST * (HEIGHT - BASE + 1) / HEIGHT, top_scale=rim / start)
inside = inside.scale(start, start, 1).rotate(z=TWIST * BASE / HEIGHT).translate(0, 0, BASE)
vase = outside - inside

vase.save("twisted_vase.3mf")
print("Saved twisted_vase.3mf:", [round(n, 1) for n in vase.size], "mm, printable:", vase.is_printable())

f.size(500, 600)
picture = solid.render(vase, 500, 600, tilt=25, color="mediumseagreen", background="whitesmoke")
picture.save("twisted_vase.png")
f.image(picture, 0, 0)
f.show()
