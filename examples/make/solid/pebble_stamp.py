"""A paperweight pebble, its top ground flat, with initials standing up from the flat, a star cut through it and a
wave pressed into its sloping side: the three ways to stamp a drawing onto a solid.

The wave follows the slope, because a stamp follows the surface it lands on. Raised stamps go on the flat: on a
slope their edges come to a knife edge too thin to print, and solid.check() says so. Change INITIALS to yours.
It saves pebble_stamp.3mf and a picture of it. Guide: docs/solid/designers.md.
"""
import math

import funground as f
from funground import solid

INITIALS = "SJ"
LONG, WIDE, HIGH = 70, 48, 20          # mm: the pebble's length and width, and how high its dome would rise
FLAT = 15                              # mm: where the top is ground flat

# a squashed ball, cut flat underneath (so it sits on the bed) and on top (so the initials sit on a flat)
ball = solid.sphere(2, sides=96).scale(LONG / 2, WIDE / 2, HIGH)
pebble = ball & solid.box(LONG, WIDE, FLAT, center=True).translate(0, 0, FLAT / 2)

f.text_size(16)
f.text_style("bold")
letters = f.text_path(INITIALS, 0, 0)
star = [(math.cos(math.radians(90 + 36 * k)) * (5 if k % 2 == 0 else 2.2),
         math.sin(math.radians(90 + 36 * k)) * (5 if k % 2 == 0 else 2.2)) for k in range(10)]
wave = [(x / 2, math.sin(x / 5) * 1.5 + (1.5 if top else -1.5))      # 3 mm wide, 30 mm long
        for top in (True, False) for x in (range(-30, 31) if top else range(30, -31, -1))]

pebble = pebble.stamp(letters, 1, "raised")                          # 1 mm up from the middle of the top
pebble = pebble.stamp(star, 1, "through", at=(24, 0))                 # a hole the shape of the star
pebble = pebble.stamp(wave, 1, "pressed", at=(-2, -15))               # 1 mm into the slope, following it

pebble.save("pebble_stamp.3mf")
print("Saved pebble_stamp.3mf:", [round(n, 1) for n in pebble.size], "mm, printable:", pebble.is_printable())
print(solid.check(pebble))

f.size(800, 400)
f.background("white")
f.image(solid.render(pebble, 400, 400, tilt=90, color="slategrey"), 0, 0)      # from above
f.image(solid.render(pebble, 400, 400, tilt=35, color="slategrey"), 400, 0)    # from the front
f.save("pebble_stamp.png")
f.show()
