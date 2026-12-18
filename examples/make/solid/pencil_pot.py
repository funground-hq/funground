"""Hollow: a twisted pencil pot, a shell open at the top, and how much plastic the hollow saves.

hollow(wall, open="top") takes a solid's inside away, leaving walls at least wall mm thick and the top open.
It saves pencil_pot.3mf and pencil_pot.png. Change WALL, SIDES or TWIST and run it again.
"""
import math

import funground as f
from funground import solid

WALL = 1.6             # mm: four lines of a 0.4 mm nozzle
SIDES = 6
TWIST = 40             # degrees the pot turns from its foot to its rim
PLA = 1.24             # g/cm³, typical for PLA

outline = [(32 * math.cos(math.radians(a)), 32 * math.sin(math.radians(a))) for a in range(0, 360, 360 // SIDES)]
block = solid.extrude(outline, 90, twist=TWIST)
pot = block.hollow(WALL, open="top")
full, shell = block.volume / 1000 * PLA, pot.volume / 1000 * PLA
print(f"solid, it would weigh {full:.0f} g; hollow with {WALL} mm walls, {shell:.0f} g: "
      f"{100 * (1 - shell / full):.0f}% less plastic (at 100% infill, typical PLA)")
print(f"printable: {pot.is_printable()}")
pot.save("pencil_pot.3mf", color="seagreen", name="pencil pot")

f.size(600, 400)
f.image(solid.render(pot, 300, 400, tilt=30, color="seagreen"), 0, 0)
f.image(solid.render(pot, 300, 400, tilt=75, color="seagreen"), 300, 0)     # from above: the wall and the floor
f.save("pencil_pot.png")
f.show()
