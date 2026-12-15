"""A box with a lid that fits, worked out from a few numbers.

A function makes the parts from the sizes you give it, so one program makes every box you need. The lid's lip is
smaller than the box's opening by CLEARANCE, the gap a printer needs for two parts to slide together.
It saves the box and lid as one file, parametric_box.3mf, laid side by side for printing, and a picture.
Guide: docs/solid/developers.md.
"""
import funground as f
from funground import solid

CLEARANCE = 0.3       # mm on each side; try 0.2 to 0.4 on your printer


def rounded_box(width, depth, height, radius):
    """A box with rounded upright edges, its corner at (0, 0, 0)."""
    r = radius
    middle = solid.box(width - 2 * r, depth, height).move(r, 0, 0) + solid.box(width, depth - 2 * r, height).move(0, r, 0)
    for x in (r, width - r):
        for y in (r, depth - r):
            middle = middle + solid.cylinder(height, r).move(x, y, 0)
    return middle


def box_and_lid(width, depth, height, wall=2.0, radius=4.0, lip=5.0):
    """The box and its lid, as two solids side by side."""
    body = rounded_box(width, depth, height, radius)
    hollow = rounded_box(width - 2 * wall, depth - 2 * wall, height, radius - wall).move(wall, wall, wall)
    box = body - hollow
    top = rounded_box(width, depth, wall, radius)
    fit = wall + CLEARANCE                                   # the lip sits inside the wall, with the gap
    lip_outer = rounded_box(width - 2 * fit, depth - 2 * fit, lip, radius - fit).move(fit, fit, wall)
    lip_inner = rounded_box(width - 2 * (fit + wall), depth - 2 * (fit + wall), lip + 1,
                            max(radius - fit - wall, 0.5)).move(fit + wall, fit + wall, wall)
    lid = top + lip_outer - lip_inner
    return box, lid.move(width + 10, 0, 0)


box, lid = box_and_lid(70, 50, 30)
for name, part in (("box", box), ("lid", lid)):
    print(f"{name}: {[round(n, 1) for n in part.size]} mm, {part.volume / 1000:.1f} cm3, printable: {part.is_printable()}")
(box + lid).save("parametric_box.3mf")

f.size(640, 400)
picture = solid.render([box, lid], 640, 400, color=["cornflowerblue", "gold"], background="white")
picture.save("parametric_box.png")
f.image(picture, 0, 0)
f.show()
