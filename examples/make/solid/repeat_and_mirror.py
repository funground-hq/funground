"""Repeat and mirror: a gear blank, a plate with a grid of holes, and a bracket the same on both sides.

ring() turns copies round the up axis, row() lines them up (a row of rows is a grid), and mirror() reflects a part.
Each part below is under ten lines. It saves gear_blank.3mf, peg_plate.3mf, bracket.3mf and repeat_and_mirror.png.
Change TEETH, the grid's counts, or the bracket's half outline and run it again.
"""
import funground as f
from funground import solid

TEETH = 24

# -- A gear blank: a disc, teeth round its edge, an axle hole and six lightening holes -----------------------------
disc = solid.cylinder(6, 44)
tooth = solid.box(3, 5, 6).translate(-1.5, 21, 0)                  # one tooth, standing out from the disc's edge
spoke_hole = solid.cylinder(8, 8).translate(0, 13, -1)              # one hole, 13 mm out from the middle
gear = disc + tooth.ring(TEETH) - spoke_hole.ring(6) - solid.cylinder(8, 5).translate(0, 0, -1)
print(f"gear blank: {TEETH} teeth, {gear.size[0]:.0f} mm across, {gear.volume / 1000:.2f} cm³, "
      f"printable: {gear.is_printable()}")
gear.save("gear_blank.3mf", color="teal", name="gear blank")

# -- A peg plate: a grid of holes, 6 across and 4 deep, 10 mm apart -------------------------------------------------
hole = solid.cylinder(5, 4).translate(10, 10, -1)
plate = solid.box(70, 50, 3) - hole.row(6, x=10).row(4, y=10)
print(f"peg plate: {6 * 4} holes, {plate.volume / 1000:.2f} cm³, printable: {plate.is_printable()}")
plate.save("peg_plate.3mf", color="goldenrod", name="peg plate")

# -- A bracket: draw half, mirror it, join the two halves at x = 0 ------------------------------------------------
half = solid.extrude([(0, 0), (30, 0), (30, 6), (8, 6), (8, 40), (0, 40)], 10)
screw = solid.cylinder(12, 4).rotate(x=90).translate(20, 11, 5)    # a hole through the foot, on one side
bracket = (half + half.mirror("x")) - screw - screw.mirror("x")
print(f"bracket: {bracket.size[0]:.0f} mm wide, the same both sides; printable: {bracket.is_printable()}")
bracket.save("bracket.3mf", color="slateblue", name="bracket")

f.size(900, 300)
f.image(solid.render(gear, 300, 300, tilt=50, color="teal"), 0, 0)
f.image(solid.render(plate, 300, 300, tilt=50, color="goldenrod"), 300, 0)
f.image(solid.render(bracket, 300, 300, tilt=20, turn=30, color="slateblue"), 600, 0)
f.save("repeat_and_mirror.png")
f.show()
