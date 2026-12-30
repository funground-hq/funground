"""A tea set in three parts, to put together here or in Blender.

Each part is made round (0, 0, 0) first and placed last, so its last line says where it is. In Blender, G, R and S
(grab, rotate, scale) change the same three things: translate(), rotate() and scale().
It saves tea_set.glb, which Blender opens at its true size with each part's name and colour, and tea_set.3mf for a
slicer. To bring a part back from Blender: solid.load("tea_set.glb")["cup"].
"""
import funground as f
from funground import solid

HEIGHT = 80           # mm, how tall the cup is
RADIUS = 32           # mm, the outside at the bottom
FLARE = 3             # mm, how much wider the top is than the bottom
WALL = 3              # mm, how thick the side is


def make_cup():
    """Half of the cup's outline, as (radius, height) points, spun round."""
    top = RADIUS + FLARE
    return solid.revolve([(0, 0), (RADIUS, 0), (top, HEIGHT), (top - WALL, HEIGHT), (RADIUS - WALL, 4), (0, 4)])


def make_saucer():
    """A shallow plate, with a flat middle 5 mm up for the cup to stand on."""
    return solid.revolve([(0, 0), (30, 0), (46, 11), (45, 13), (35, 5), (0, 5)])


def make_handle():
    """Half a ring, lying flat on the bed: the way it prints best."""
    ring = solid.cylinder(10, 44, center=True) - solid.cylinder(12, 30, center=True)
    return ring & solid.box(30, 60, 20).translate(0, -30, -10)


saucer = make_saucer()
cup = make_cup().translate(-90, 0, 0)
handle = make_handle().translate(82, 0, 5)

parts = [saucer, cup, handle]
names = ["saucer", "cup", "handle"]
colors = ["goldenrod", "steelblue", "tomato"]
solid.save(parts, "tea_set.glb", names=names, color=colors)
solid.save(parts, "tea_set.3mf", names=names, color=colors)

f.size(640, 400)
f.image(solid.render(parts, 640, 400, color=colors, background="white"), 0, 0)
f.save("tea_set.png")
f.show()
