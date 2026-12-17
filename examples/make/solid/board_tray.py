"""A tray for a circuit board, with standoffs to screw it to, and a check that no two parts clash by mistake.

Two helpers, written here in the sketch, that a case for any board needs (FS-S-025; the 3-week outline,
docs/solid/shape_to_print/3_weeks_outline.md):

    standoff(x, y, ...)   a post with a pilot hole, smaller than its screw on purpose, so the screw cuts a thread
    clashes(parts)        every pair of parts that overlap, and by how much

The board here is made up: 60 x 40 mm, a hole 3.5 mm in from each corner. Measure your own board with calipers and
put its numbers in. It saves board_tray.3mf and board_tray.png.
"""
import itertools
import math

import funground as f
from funground import solid

BOARD = (60, 40, 1.6)          # mm: your board's width, depth and thickness (made up here: measure yours)
HOLES = [(3.5, 3.5), (56.5, 3.5), (3.5, 36.5), (56.5, 36.5)]     # mm from the board's corner (made up)
BOARD_HOLE = 3.2               # mm across: the holes in the board, for an M3 screw (typical, not yet checked)
SCREW = 3.0                    # mm across the screw's thread: M3
PILOT = 2.5                    # mm: a self-tapping screw's pilot hole, smaller than the screw (typical, not yet checked)
WALL, FLOOR, GAP = 2, 2, 1     # mm: the tray's walls and floor, and the gap round the board
TALL = 5                       # mm: how high the standoffs hold the board above the floor


def standoff(x, y, tall=TALL, across=6, pilot=PILOT, floor=FLOOR):
    """A post standing on the floor at (x, y), with a pilot hole down its middle that stops at the floor."""
    post = solid.cylinder(tall, across).translate(x, y, floor)
    hole = solid.cylinder(tall + 1, pilot).translate(x, y, floor)
    return post - hole


def clashes(parts):
    """Every pair of parts that overlap, as (name, name, mm³), largest first. Parts that only touch do not count."""
    found = []
    for (a, one), (b, other) in itertools.combinations(parts.items(), 2):
        overlap = (one & other).volume
        if overlap > 0.001:
            found.append((a, b, overlap))
    return sorted(found, key=lambda c: (-round(c[2], 1), c[0], c[1]))


# The tray: a box with the board's size plus a gap all round, walls, and a floor.
inside = (BOARD[0] + 2 * GAP, BOARD[1] + 2 * GAP)
height = FLOOR + TALL + BOARD[2] + 6
tray = (solid.box(inside[0] + 2 * WALL, inside[1] + 2 * WALL, height)
        - solid.box(inside[0], inside[1], height).translate(WALL, WALL, FLOOR))
corner = (WALL + GAP, WALL + GAP)                       # where the board's corner sits, seen from above

parts = {"tray": tray}
for n, (hx, hy) in enumerate(HOLES):
    parts[f"standoff {n + 1}"] = standoff(corner[0] + hx, corner[1] + hy)
board = solid.box(*BOARD).translate(corner[0], corner[1], FLOOR + TALL)
for hx, hy in HOLES:
    board = board - solid.cylinder(4, BOARD_HOLE).translate(corner[0] + hx, corner[1] + hy, FLOOR + TALL - 1)
parts["board"] = board
for n, (hx, hy) in enumerate(HOLES):                    # a screw 6 mm long, its head on the board
    parts[f"screw {n + 1}"] = solid.cylinder(6, SCREW).translate(corner[0] + hx, corner[1] + hy,
                                                                 FLOOR + TALL + BOARD[2] - 6)
print(f"1. the tray is {' x '.join(f'{n:.1f}' for n in tray.size)} mm outside")

# Every pair, checked. A screw must bite into its standoff: that clash is meant. Any other is a mistake.
bite = math.pi / 4 * (SCREW ** 2 - PILOT ** 2) * (6 - BOARD[2])
print(f"2. a screw should bite {bite:.1f} mm³ into its standoff (the formula, for round holes)")
for a, b, overlap in clashes(parts):
    meant = a.startswith("standoff") and b.startswith("screw") and a[-1] == b[-1]
    print(f"2. {a} and {b}: {overlap:.1f} mm³{'' if meant else '  <- a mistake'}")

# To print: the tray and its standoffs are one part. The board and the screws are bought, not printed.
printed = tray
for n in range(len(HOLES)):
    printed = printed + parts[f"standoff {n + 1}"]
problems = solid.check(printed).problems
print(f"3. the tray with its standoffs: {'ok' if not problems else problems[0].subject}")
printed.save("board_tray.3mf", color="seagreen", name="board tray")
print("3. saved board_tray.3mf")

f.size(800, 300)
f.image(solid.render(printed, 400, 300, tilt=50, color="seagreen"), 0, 0)              # the tray, as it prints
shown = [printed, board, *(parts[f"screw {n + 1}"] for n in range(len(HOLES)))]        # with the board screwed in
f.image(solid.render(shown, 400, 300, tilt=50, color=["seagreen", "darkgreen", *["silver"] * len(HOLES)]), 400, 0)
f.save("board_tray.png")
f.show()
