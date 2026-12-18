"""The worked answers for docs/solid/shape_to_print/3_hours.md: a leaf drawn in another program becomes a coaster
with the leaf pressed in, and a lithophane of the leaf that glows when held up to a light. Both are checked, then
saved together for the slicer.

Each step prints what the page asks you to predict first. It saves leaf_set.3mf and leaf_set.png.
"""
import funground as f
from funground import solid

# 1. The drawing at its true size. leaf.svg says its size in millimetres, so it needs no width.
leaf = solid.svg_shape("leaf.svg")
x, y, width, height = leaf.bounds()                      # where it starts, and how wide and high it is
print(f"1. the leaf is {width:.1f} x {height:.1f} mm")

# 2. Pressed 1 mm into a coaster. The plastic taken away is the leaf's area times 1 mm.
coaster = solid.cylinder(4, 90)
pressed = coaster.stamp(leaf, 1, "pressed")
area = solid.extrude(leaf, 1).volume                      # a slab 1 mm thick holds 1 mm³ for each mm² of area
print(f"2. its area is {area:.1f} mm²; pressing it 1 mm deep takes away {coaster.volume - pressed.volume:.1f} mm³")

# 3. A lithophane: the leaf drawn light on a dark ground, 60 mm wide. Light parts are thin, so they glow.
f.size(240, 160)
picture = f.create_graphics(240, 144)
picture.background("black")
picture.no_stroke()
picture.fill("white")
picture.push()
picture.scale(6)                                          # the leaf, 6 pixels to the millimetre, from 2 to 38 mm
picture.draw_path(leaf)
picture.pop()
window = solid.lithophane(picture, 60)


def thickness(part, x, y):
    """How thick a part is at (x, y): cut a thin column there and measure its height."""
    return (part & solid.box(0.2, 0.2, 20).translate(x - 0.1, y - 0.1, -1)).size[2]


print(f"3. the window is {thickness(window, 30, 24):.1f} mm thick at the leaf and {thickness(window, 2, 2):.1f} mm "
      "at the corner")

# 4. The checks. A lithophane made thinner, 0.4 mm where it is white, to let more light through...
too_thin = solid.lithophane(picture, 60, thinnest=0.4)
for name, part in (("coaster", pressed), ("window", window), ("thinner window", too_thin)):
    problems = solid.check(part, "Prusa MINI+").problems
    print(f"4. {name}: {'ok' if not problems else problems[0].subject + ': PROBLEM'}")

# 5. Both in one file for the slicer, side by side, each with its own name and colour.
window = window.translate(50, -15, 0)
solid.save([pressed, window], "leaf_set.3mf", color=["forestgreen", "ivory"], names=["coaster", "window"])
print("5. saved leaf_set.3mf: the coaster and the window, apart")

f.size(800, 400)
f.image(solid.render([pressed, window], 800, 400, tilt=50, color=["forestgreen", "ivory"]), 0, 0)
f.save("leaf_set.png")
f.show()
