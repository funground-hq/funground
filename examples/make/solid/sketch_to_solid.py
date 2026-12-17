"""A sketch's own drawing becomes a solid: a flower button, and a spinning top drawn as half an outline.

Draw with funground's usual commands, as the gallery's sketches do, and solid.sketch_shape() takes what was drawn:
dark adds, white cuts, and background() is the paper. Draw with f.mm() and the sizes are true millimetres.
It saves flower_button.3mf, spinning_top.3mf and sketch_to_solid.png. Change PETALS or the top's points and run it again.
"""
import funground as f
from funground import solid

PETALS = 6
HOLE = 3               # mm across: the two holes for thread

# 1. A flower, drawn as any sketch would draw it, on a 60 mm square page.
f.size(round(f.mm(60)), round(f.mm(60)))
f.background("linen")                          # the paper: never part of the shape, whatever its colour
f.no_stroke()
f.fill("goldenrod")
f.push()
f.translate(f.mm(30), f.mm(30))
for petal in range(PETALS):
    f.rotate(360 / PETALS)
    f.ellipse(0, f.mm(-13), f.mm(16), f.mm(26))
f.pop()
f.fill("white")                                # white cuts, as paper would show through
f.circle(f.mm(26), f.mm(30), f.mm(HOLE))
f.circle(f.mm(34), f.mm(30), f.mm(HOLE))
flower = solid.sketch_shape()
x, y, width, height = flower.bounds()
print(f"1. the flower is {width:.1f} x {height:.1f} mm")

# 2. Lift it 3 mm. Its volume is its area times 3, less the two holes.
button = solid.extrude(flower, 3).on_bed()
print(f"2. the button is {button.volume / 1000:.2f} cm³, printable: {button.is_printable()}")
button.save("flower_button.3mf", color="goldenrod", name="flower button")

# 3. Half a spinning top, drawn on a picture. Its left edge is the axis: x is the distance out, and up is up.
#    end_shape(close=True) closes it, so it is filled: an open shape is only a line (funground's rule F3).
half = f.create_graphics(round(f.mm(30)), round(f.mm(45)))
half.no_stroke()
half.fill("black")
half.begin_shape()
for x_mm, y_mm in [(0, 0), (3, 0), (3, 12), (14, 16), (22, 24), (12, 36), (0, 44)]:
    half.vertex(f.mm(x_mm), f.mm(y_mm))
half.end_shape(close=True)
top = solid.revolve(solid.sketch_shape(half)).on_bed()
print(f"3. the top is {top.size[2]:.0f} mm tall and {top.size[0]:.0f} mm across, printable: {top.is_printable()}")
top.save("spinning_top.3mf", color="teal", name="spinning top")

# 4. A picture of both: what was drawn, and what it made.
f.size(800, 400)
f.background("white")
f.image(solid.render(button, 400, 400, tilt=50, color="goldenrod"), 0, 0)
f.image(solid.render(top, 400, 400, tilt=20, color="teal"), 400, 0)
f.save("sketch_to_solid.png")
f.show()
