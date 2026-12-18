"""A box with a lid that fits, worked out from a few numbers.

A function makes the parts from the sizes you give it, so one program makes every box you need. The lid's lip is
smaller than the box's opening by CLEARANCE, the gap a printer needs for two parts to slide together.
It saves the box and lid in one file, parametric_box.3mf, side by side for printing, each a separate part with its
name and colour, so a slicer can print each in its own filament; and a picture.
Guide: docs/solid/developers.md.
"""
import funground as f
from funground import solid

CLEARANCE = 0.3       # mm on each side; try 0.2 to 0.4 on your printer


def rounded_box(width, depth, height, radius):
    """A box with rounded upright edges, its corner at (0, 0, 0)."""
    r = radius
    middle = solid.box(width - 2 * r, depth, height).translate(r, 0, 0) + solid.box(width, depth - 2 * r, height).translate(0, r, 0)
    for x in (r, width - r):
        for y in (r, depth - r):
            middle = middle + solid.cylinder(height, 2 * r).translate(x, y, 0)
    return middle


def box_and_lid(width, depth, height, wall=2.0, radius=4.0, lip=5.0):
    """The box and its lid, as two solids side by side."""
    body = rounded_box(width, depth, height, radius)
    hollow = rounded_box(width - 2 * wall, depth - 2 * wall, height, radius - wall).translate(wall, wall, wall)
    box = body - hollow
    top = rounded_box(width, depth, wall, radius)
    fit = wall + CLEARANCE                                   # the lip sits inside the wall, with the gap
    lip_outer = rounded_box(width - 2 * fit, depth - 2 * fit, lip, radius - fit).translate(fit, fit, wall)
    lip_inner = rounded_box(width - 2 * (fit + wall), depth - 2 * (fit + wall), lip + 1,
                            max(radius - fit - wall, 0.5)).translate(fit + wall, fit + wall, wall)
    lid = top + lip_outer - lip_inner
    return box, lid.translate(width + 10, 0, 0)


box, lid = box_and_lid(70, 50, 30)
for name, part in (("box", box), ("lid", lid)):
    print(f"{name}: {[round(n, 1) for n in part.size]} mm, {part.volume / 1000:.1f} cm3, printable: {part.is_printable()}")
solid.save([box, lid], "parametric_box.3mf", color=["cornflowerblue", "gold"], names=["box", "lid"])

f.size(640, 400)
picture = solid.render([box, lid], 640, 400, color=["cornflowerblue", "gold"], background="white")
picture.save("parametric_box.png")
f.image(picture, 0, 0)
f.show()
