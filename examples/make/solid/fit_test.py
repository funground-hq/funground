"""A fit test for day 3 of docs/solid/shape_to_print/3_days.md: which gap does your printer need?

A plate with four slots, each a little bigger than the phone stand's tab, and a key with that tab on its end. Print
both, push the key into each slot, from the cut corner's end, and note which slides in firmly. That gap is your CLEARANCE: put it in
phone_stand.py before you print the stand. It saves fit_test.3mf and fit_test.png.
"""
import funground as f
from funground import solid

TAB = (6, 4)                       # mm: the phone stand's tab, width and thickness
GAPS = [0.1, 0.2, 0.3, 0.4]        # mm on each side; 0.2 is typical for a 0.4 mm nozzle, not yet checked on yours

# The plate, with its front left corner cut off: that end has the tightest slot.
plate = solid.extrude([(6, 0), (64, 0), (64, 18), (0, 18), (0, 6)], 4)
for n, gap in enumerate(GAPS):
    w, h = TAB[0] + 2 * gap, TAB[1] + 2 * gap
    x = 11 + 14 * n
    plate = plate - solid.box(w, h, 6).translate(x - w / 2, 9 - h / 2, -1)
    print(f"slot {n + 1}: {w:.1f} x {h:.1f} mm, a gap of {gap} mm each side")

key = solid.box(20, 10, 6) + solid.box(16, TAB[0], TAB[1]).translate(20, 2, 0)     # a handle, and the tab, flush below
for name, part in (("plate", plate), ("key", key)):
    problems = solid.check(part).problems
    print(f"{name}: {'ok' if not problems else problems[0].subject}")

solid.save([plate, key.translate(0, 30, 0)], "fit_test.3mf", color=["coral", "slateblue"], names=["plate", "key"])
print("saved fit_test.3mf")

f.size(400, 300)
f.image(solid.render([plate, key.translate(0, 30, 0)], 400, 300, tilt=50, color=["coral", "slateblue"]), 0, 0)
f.save("fit_test.png")
f.show()
