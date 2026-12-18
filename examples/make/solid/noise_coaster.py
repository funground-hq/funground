"""A coaster with a pattern of holes, sized by noise: no two seeds make the same one.

Change SEED for another pattern. It saves noise_coaster.3mf and a picture of it in clay and in lines, side by side.
Guide: docs/solid/designers.md.
"""
import math

import funground as f
from funground import solid

SEED = 7
SIZE = 100            # mm across
THICK = 4             # mm
GAP = 9               # mm between hole centres
RIM = 7               # mm of solid edge

f.noise_seed(SEED)
disc = solid.cylinder(THICK, SIZE, sides=128)
holes = []
rows = int(SIZE / GAP)
for row in range(-rows, rows + 1):
    for col in range(-rows, rows + 1):
        x = (col + 0.5 * (row % 2)) * GAP              # every other row shifted: a honeycomb
        y = row * GAP * math.sqrt(3) / 2
        if math.hypot(x, y) > SIZE / 2 - RIM:
            continue
        r = 1 + 3 * f.noise(x * 0.03, y * 0.03)        # 1 to 4 mm, changing smoothly across the coaster
        holes.append(solid.cylinder(THICK + 2, 2 * r, sides=6).translate(x, y, -1))
coaster = disc - sum(holes[1:], holes[0])               # one cut with every hole: faster than one at a time

coaster.save("noise_coaster.3mf")
print("Saved noise_coaster.3mf with", len(holes), "holes, printable:", coaster.is_printable())

f.size(800, 400)
f.background("white")
f.image(solid.render(coaster, 400, 400, tilt=55, style="clay"), 0, 0)
f.image(solid.render(coaster, 400, 400, tilt=90, style="lines"), 400, 0)
f.save("noise_coaster.png")
f.show()
