"""A bag hook: one rounded bar carried along a path, the way icing is piped, with a loop to hang it by.

solid.sweep(shape, path) moves a flat shape along a list of points and joins up every copy. Here the shape is the
hook's cross-section, a bar with rounded sides, and the path is drawn flat on the bed, so the hook prints lying
down with no supports. Every number at the top changes the hook. It saves bag_hook.3mf and bag_hook.png.
Guide: docs/solid/designers.md.
"""
import math

import funground as f
from funground import solid

BAR = 7               # mm, how wide the bar is, seen from above
THICK = 5             # mm, how thick it prints
SHAFT = 60            # mm, the straight part
CURL = 14             # mm, the radius of the hook's curl
TIP = 10              # mm, the straight tip after the curl
LOOP = 12             # mm, the radius of the loop at the top, to the middle of the bar
STEP = 6              # degrees between the path's points round a curve: smaller is smoother


def bar(width, thick, points=24):
    """The cross-section: a rectangle with round ends, centred on (0, 0), as (x, y) points in mm."""
    r = thick / 2
    straight = width / 2 - r
    shape = []
    for i in range(points):
        a = 2 * math.pi * i / points
        side = straight if math.cos(a) >= 0 else -straight
        shape.append((side + r * math.cos(a), r * math.sin(a)))
    return shape


def arc(cx, cy, radius, start, end):
    """Points round a circle from *start* to *end* degrees, STEP degrees apart, on the bed."""
    count = max(2, round(abs(end - start) / STEP))
    return [(cx + radius * math.cos(math.radians(start + (end - start) * i / count)),
             cy + radius * math.sin(math.radians(start + (end - start) * i / count))) for i in range(count + 1)]


# The hook: down the shaft, round the curl, and up again a little for the tip.
# The curl is half a circle whose left end is the bottom of the shaft.
path = [(0, 0)] + arc(CURL, -SHAFT, CURL, 180, 360) + [(2 * CURL, -SHAFT + TIP)]
hook = solid.sweep(bar(BAR, THICK), path)

# The loop: a closed hoop whose bottom sits on the top of the shaft.
loop = solid.sweep(bar(BAR, THICK), arc(0, LOOP, LOOP, -90, 270)[:-1], closed=True)

part = (hook + loop).move(0, 0, THICK / 2)             # the bar's middle was on the bed: lift it onto it
part.save("bag_hook.3mf")
print("Saved bag_hook.3mf:", [round(n, 1) for n in part.size], "mm,", round(part.volume / 1000, 1),
      "cm³, printable:", part.is_printable())

f.size(500, 500)
picture = solid.render(part, 500, 500, turn=-20, tilt=50, color="darkorange", background="whitesmoke")
picture.save("bag_hook.png")
f.image(picture, 0, 0)
f.show()
