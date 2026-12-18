"""A phone stand in three parts that slot together: two cheeks and two bars. The worked answers for
docs/solid/shape_to_print/3_days.md.

Day 1 designs a cheek from the phone's numbers. Day 2 makes the parts fit, with a gap between each tab and its slot.
Day 3 lays every part flat, checks it and saves them all in one file for the slicer. Each step prints what the page
asks you to predict first. It saves phone_stand.3mf and phone_stand.png. Change PHONE, LEAN or CLEARANCE and run it.
"""
import math

import funground as f
from funground import solid

PHONE = 9              # mm: how thick your phone is, in its case
LEAN = 65              # degrees from the table: how far back the phone leans
CLEARANCE = 0.2        # mm of gap on each side of a tab in its slot (typical, not yet checked: day 3 tests yours)
THICK = 4              # mm: how thick each cheek is
WIDTH = 60             # mm between the cheeks
TAB = (6, 4)           # mm: a tab's width and thickness; a bar is wider and thicker, so it stops at the cheek
BAR = (10, 6)

# -- Day 1: a cheek, drawn from the phone's numbers ------------------------------------------------------------------
# The cheek is drawn as points, y counting up. The phone stands on a ledge, its back against a back that leans at
# LEAN. Leaning, the phone's bottom edge tilts up, so it covers PHONE * sin(LEAN) of the ledge, a little less than
# it is thick. Two more millimetres let it in easily.
lean = math.radians(LEAN)
ledge = PHONE * math.sin(lean) + 2
start = (5 + ledge, 10)                                   # where the leaning back starts, behind the ledge
top = (start[0] + 70 * math.cos(lean), start[1] + 70 * math.sin(lean))
outline = [(0, 0), (70, 0), top, start, (5, 10), (5, 18), (0, 18)]
print(f"1. the ledge is {ledge:.2f} mm wide; the back's top is {top[1]:.1f} mm up")

SLOTS = [(28, 4), (55, 15)]                               # the middle of each tab, in the cheek's drawing


def hole(x, y, w, h, depth):
    """A box w by h, centred on (x, y), going right through a part depth thick."""
    return solid.box(w, h, depth + 2).translate(x - w / 2, y - h / 2, -1)


def cheek(clearance):
    """One cheek, lying flat as it prints, with a slot for each bar's tab."""
    part = solid.extrude(outline, THICK)
    for x, y in SLOTS:
        part = part - hole(x, y, TAB[0] + 2 * clearance, TAB[1] + 2 * clearance, THICK)
    return part


def bar():
    """A bar lying flat as it prints, along x: a tab at each end and a wider middle between them. The tabs' top is
    flush with the middle's, so the bar prints on that face, upside down, with nothing in the air."""
    middle = solid.box(WIDTH, BAR[0], BAR[1]).translate(THICK, 0, 0)
    tabs = solid.box(WIDTH + 2 * THICK, TAB[0], TAB[1]).translate(0, (BAR[0] - TAB[0]) / 2, 0)
    return middle + tabs


def across_the_stand(part, x, y):
    """The bar turned to go across the stand, from cheek to cheek, its tabs' middle at (x, y) in the drawing."""
    return part.rotate(y=-90).rotate(z=90).translate(x + BAR[0] / 2, y + TAB[1] / 2, 0)


# Does the phone fit? Its side, seen from the end: PHONE thick and 150 mm tall, its back on the leaning back and its
# bottom edge on the ledge. It is 75 mm wide, so it rests on both cheeks. It must not go into either.
across, up = (-math.sin(lean), math.cos(lean)), (math.cos(lean), math.sin(lean))
corners = [start, (start[0] + PHONE * across[0], start[1] + PHONE * across[1])]
corners += [(cx + 150 * up[0], cy + 150 * up[1]) for cx, cy in reversed(corners)]
phone = solid.extrude(corners, 75).translate(0, 0, THICK + WIDTH / 2 - 37.5)
near, far = cheek(CLEARANCE), cheek(CLEARANCE).translate(0, 0, THICK + WIDTH)
print(f"1. the phone goes {(phone & (near + far)).volume:.1f} mm³ into the stand")

# -- Day 2: the parts fit together --------------------------------------------------------------------------------
bars = [across_the_stand(bar(), x, y) for x, y in SLOTS]
stand = near + far
for one in bars:
    stand = stand + one
clash = sum((one & (near + far)).volume for one in bars)
print(f"2. with {CLEARANCE} mm clearance the tabs and slots overlap by {clash:.1f} mm³")
tight = sum((one & (cheek(-0.2) + cheek(-0.2).translate(0, 0, THICK + WIDTH))).volume for one in bars)
print(f"2. with -0.2 mm (slots smaller than tabs) they overlap by {tight:.2f} mm³")

# -- Day 3: every part flat, checked, and saved together -------------------------------------------------------------
parts = {"cheek 1": near, "cheek 2": cheek(CLEARANCE), "bar 1": bar(), "bar 2": bar()}
for name, part in parts.items():
    problems = solid.check(part).problems
    print(f"3. {name}: {[round(n, 1) for n in part.size]} mm, {'ok' if not problems else problems[0].subject}")
grams = sum(p.volume for p in parts.values()) / 1000 * 1.24
print(f"3. all four: {grams:.0f} g of PLA if printed solid (1.24 g/cm³, typical)")

laid = [near, parts["cheek 2"].translate(75, 0, 0), parts["bar 1"].translate(0, 80, 0), parts["bar 2"].translate(0, 95, 0)]
solid.save(laid, "phone_stand.3mf", color=["coral", "coral", "slateblue", "slateblue"], names=list(parts))
print("3. saved phone_stand.3mf: four parts, apart, flat on the bed")

f.size(800, 400)
standing = [part.rotate(x=90) for part in (near, far, *bars, phone)]          # stood up, with the phone in it
f.image(solid.render(standing, 400, 400, tilt=20, turn=-35,
                     color=["coral", "coral", "slateblue", "slateblue", "lightgray"]), 0, 0)
f.image(solid.render(laid, 400, 400, tilt=55, color=["coral", "coral", "slateblue", "slateblue"]), 400, 0)
f.save("phone_stand.png")
f.show()
