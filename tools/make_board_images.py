"""Draw the pictures of the board lessons (docs/lessons/board/images/) with funground itself.

    python tools/make_board_images.py

An Arduino Uno seen from above, drawn from its real measurements (68.6 by 53.4 mm, pins 2.54 mm apart), with only
the parts a lesson talks about named. The wiring pictures put wires on that same board, so a learner can copy them
hole by hole. Nothing here is traced from a photo or from anyone's drawing.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("FUNGROUND_HEADLESS", "1")

import funground as f  # noqa: E402

OUT = ROOT / "docs" / "lessons" / "board" / "images"
K = 9                      # pixels for each millimetre of the board
PITCH = 2.54               # mm between two pins
INK = "#1b1464"            # the site's dark blue, for words and outlines
PAPER = "#fdf6e3"
BOARD = "#0f7c8c"
TOP = ["SCL", "SDA", "AREF", "GND", "13", "12", "11", "10", "9", "8", "7", "6", "5", "4", "3", "2", "1", "0"]
BOTTOM = ["", "IOREF", "RESET", "3.3V", "5V", "GND", "GND", "Vin", "A0", "A1", "A2", "A3", "A4", "A5"]
WIRES = {"red": "#e0245e", "black": "#222222", "yellow": "#f5a623", "green": "#2e9e4f"}


def pin(name: str, row: str = "") -> tuple[float, float]:
    """Where a pin's hole is on the board, in mm from the board's top-left corner. Two holes are named GND on the
    bottom row and one on the top: row="top" or "bottom" says which (the bottom one meant is the first)."""
    if name in TOP and row != "bottom" and (name != "GND" or row == "top"):
        i = TOP.index(name)
        return 18.8 + i * PITCH + (1.6 if i >= 10 else 0), 2.6
    i = BOTTOM.index(name)
    return 27.9 + i * PITCH + (2.0 if i >= 8 else 0), 50.8


def uno(x: float, y: float, named: tuple[str, ...] = (), k: float = K) -> None:
    """The board with its top-left corner at (x, y) pixels, k pixels for each mm. Holes in `named` are ringed in
    yellow ("GND-top" for the GND in the top row; "GND" alone is the first one in the bottom row)."""
    def part(colour: str, left: float, top: float, width: float, height: float, corner: float = 0.5) -> None:
        f.fill(colour)
        f.rect(x + left * k, y + top * k, width * k, height * k, corner * k)

    f.stroke(INK)
    f.stroke_width(max(1, k / 3))
    part(BOARD, 0, 0, 68.6, 53.4, 2.5)
    part("#c9ccd1", -6, 9, 16, 12)                      # the USB socket
    part("#222222", -2, 40.5, 13.5, 9)                  # the power socket
    part("#222222", 31, 36, 35, 8.5)                    # the chip that runs the board's program
    part("#c9ccd1", 12, 26, 7, 7, 0.8)                  # a small silver part
    part("#d94f3d", 3, 1.5, 6, 6)                       # the reset button
    f.fill("#f0f0f0")
    f.circle(x + 6 * k, y + 4.5 * k, 3 * k)
    part("#ffb000", 27.2, 13.7, 3.2, 1.8, 0.3)          # the L light
    f.no_stroke()
    part("#222222", 17.2, 1.2, 10 * PITCH + 0.6, 2.8, 0.3)                 # the two rows of holes
    part("#222222", 17.2 + 10 * PITCH + 1.6, 1.2, 8 * PITCH + 0.6, 2.8, 0.3)
    part("#222222", 26.3, 49.4, 8 * PITCH + 0.6, 2.8, 0.3)
    part("#222222", 26.3 + 8 * PITCH + 2.0, 49.4, 6 * PITCH + 0.6, 2.8, 0.3)
    for name in TOP:
        px, py = pin(name, "top")
        hole(x + px * k, y + py * k, k, (name in named and name != "GND") or (name == "GND" and "GND-top" in named))
    seen_ground = False
    for i, name in enumerate(BOTTOM):
        first_ground = name == "GND" and not seen_ground
        seen_ground = seen_ground or name == "GND"
        px = 27.9 + i * PITCH + (2.0 if i >= 8 else 0)
        ringed = name in named and name != "" and (name != "GND" or (first_ground and "GND-top" not in named))
        hole(x + px * k, y + 50.8 * k, k, ringed)


def hole(px: float, py: float, k: float, ringed: bool) -> None:
    if ringed:
        f.fill("#ffd400")
        f.circle(px, py, 2.6 * k)
    f.fill("#8a8f98")
    f.circle(px, py, 1.3 * k)


def at(x: float, y: float, name: str, row: str = "") -> tuple[float, float]:
    """A pin's hole in pixels, for a board drawn at (x, y)."""
    px, py = pin(name, row)
    return x + px * K, y + py * K


def words(message: str, x: float, y: float, size: float = 24, align: str = "left", bold: bool = False,
          colour: str = INK) -> None:
    f.no_stroke()
    f.fill(colour)
    f.text_size(size)
    f.text_align(align, "center")
    f.text(message, x, y)
    if bold:                                            # a second pass one pixel over: bold without another font
        f.text(message, x + 1, y)


def pointer(x1: float, y1: float, x2: float, y2: float) -> None:
    """A thin line from some words to the part they name, ending in a dot."""
    f.stroke(INK)
    f.stroke_width(2.5)
    f.line(x1, y1, x2, y2)
    f.no_stroke()
    f.fill(INK)
    f.circle(x2, y2, 9)


def wire(colour: str, start: tuple[float, float], end: tuple[float, float], bend: float = 120,
         leave: str = "up", arrive: str = "up") -> None:
    """A jumper wire as a soft curve between two points, with a metal tip at each end."""
    push = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}
    (ax, ay), (bx, by) = push[leave], push[arrive]
    f.no_fill()
    f.stroke_cap("round")
    for width, shade in ((11, INK), (7, WIRES[colour])):
        f.stroke(shade)
        f.stroke_width(width)
        f.bezier(*start, start[0] + ax * bend, start[1] + ay * bend, end[0] + bx * bend, end[1] + by * bend, *end)
    f.no_stroke()
    f.fill("#c9ccd1")
    for px, py in (start, end):
        f.circle(px, py, 9)


def route(colour: str, *points: tuple[float, float]) -> None:
    """A wire that runs in straight pieces with round corners, as in a wiring plan."""
    f.no_fill()
    f.stroke_cap("round")
    f.stroke_join("round")
    for width, shade in ((11, INK), (7, WIRES[colour])):
        f.stroke(shade)
        f.stroke_width(width)
        line = f.path().move_to(*points[0])
        for point in points[1:]:
            line.line_to(*point)
        f.draw_path(line)
    f.no_stroke()
    f.fill("#c9ccd1")
    for px, py in (points[0], points[-1]):
        f.circle(px, py, 9)


def sheet(width: int, height: int) -> None:
    f.size(width, height)
    f.background(PAPER)
    f.text_font(None)


def save(name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    f.save(str(OUT / name))
    print(f"{name}")


# ---------------------------------------------------------------------------------------------- the pictures
def meet_the_uno() -> None:
    """The board with its parts named: what lesson 1 walks through."""
    sheet(1000, 760)
    x, y = 250, 140
    uno(x, y, named=("2", "5V", "GND", "A0"))
    words("An Arduino Uno, seen from above", 500, 40, 30, "center", bold=True)
    words("USB socket", 20, 190)
    words("the cable to", 20, 220, 20)
    words("your computer", 20, 244, 20)
    pointer(150, 215, x - 20, y + 15 * K)
    words("L light", 335, 330, 24, bold=True)
    pointer(420, 322, x + 28.8 * K, y + 14.6 * K)
    words("pin 2", 760, 92)
    pointer(790, 106, *at(x, y, "2"))
    words("the numbered pins, 0 to 13", 430, 100, 20)
    words("reset button", 250, 100, 20, "center")
    pointer(280, 114, x + 6 * K, y + 4.5 * K)
    words("the chip: it runs", x + 48.5 * K, y + 39 * K, 20, "center", colour="white")
    words("the board's program", x + 48.5 * K, y + 41.8 * K, 20, "center", colour="white")
    words("5V", 560, 690)
    pointer(575, 672, *at(x, y, "5V"))
    words("GND", 640, 720)
    pointer(650, 702, *at(x, y, "GND", "bottom"))
    words("A0", 760, 690)
    pointer(772, 672, *at(x, y, "A0"))
    words("the power pins", 430, 660, 20, "center")
    words("the measuring pins, A0 to A5", 820, 650, 20, "center")
    save("uno.png")


def sketch_and_board() -> None:
    """A sketch and a board send each other lines of text along the USB cable."""
    sheet(1000, 420)
    f.stroke(INK)                                       # the computer: a screen with a small sketch on it
    f.stroke_width(4)
    f.fill("white")
    f.rect(60, 90, 300, 200, 12)
    f.fill("#c9ccd1")
    f.rect(30, 290, 360, 22, 8)
    f.no_stroke()
    f.fill("#ffd400")
    f.circle(210, 190, 90)
    words("your sketch", 210, 340, 24, "center", bold=True)
    uno(700, 110, k=3.2)                                # the board, small
    words("the board", 810, 340, 24, "center", bold=True)
    f.stroke(INK)                                       # the cable
    f.stroke_width(8)
    f.no_fill()
    f.bezier(390, 300, 520, 380, 560, 180, 682, 160)
    for message, top, colour, tip in (("LED 1", 70, "#e0245e", 1), ("WIRE 1", 150, "#2e9e4f", -1)):
        f.stroke(INK)
        f.stroke_width(3)
        f.fill("white")
        f.rect(440, top, 170, 54, 27)
        words(message, 525, top + 27, 26, "center", bold=True, colour=colour)
        f.fill(colour)                                  # an arrow: which way the line of text goes
        f.no_stroke()
        ax = 630 if tip == 1 else 420
        f.triangle(ax, top + 12, ax, top + 42, ax + 26 * tip, top + 27)
    words("The sketch tells the board what to do.", 525, 30, 20, "center")
    words("The board tells the sketch what happened.", 525, 392, 20, "center")
    save("sketch_and_board.png")


def two_wires() -> None:
    """Lesson 3: a wire in pin 2 and a wire in GND; touch the free ends."""
    sheet(1100, 800)
    x, y = 70, 170
    uno(x, y, named=("2", "GND"))
    two, ground = at(x, y, "2"), at(x, y, "GND", "bottom")
    wire("yellow", two, (900, 370), 200, "up", "right")
    wire("black", ground, (900, 450), 200, "down", "right")
    words("pin 2", two[0], two[1] + 50, 22, "center", bold=True, colour="white")
    words("GND", ground[0], ground[1] - 45, 22, "center", bold=True, colour="white")
    words("Touch these two", 876, 396, 22, "right", bold=True)
    words("ends together", 876, 424, 22, "right", bold=True)
    words("Touch the ends: the wires work as a switch", 550, 40, 30, "center", bold=True)
    save("two_wires.png")


def breadboard(x: float, y: float, columns: int = 12) -> tuple[float, float, float]:
    """A small piece of breadboard at (x, y); returns the hole spacing and the two rows beside the middle gap."""
    step = 26
    f.stroke(INK)
    f.stroke_width(3)
    f.fill("white")
    f.rect(x, y, (columns + 1) * step, 12.6 * step, 10)
    f.no_stroke()
    f.fill("#e6e6e6")
    f.rect(x + 6, y + 6 * step, (columns + 1) * step - 12, 0.6 * step)       # the middle gap
    for column in range(columns):
        for row in range(10):
            f.fill("#8a8f98")
            f.rect(x + (column + 1) * step - 4, y + (row + 1) * step + (0.6 * step if row >= 5 else 0) - 4, 8, 8, 2)
    return step, y + 5 * step, y + 6.6 * step


def push_button() -> None:
    """Lesson 3: the button sits across the middle gap; pin 2 to one corner, GND to the opposite corner."""
    sheet(1200, 860)
    x, y = 70, 150
    uno(x, y, named=("2", "GND"))
    bx, by = 800, 230
    step, above, below = breadboard(bx, by)
    left, right = bx + 5 * step, bx + 8 * step
    f.stroke(INK)                                        # the button: four legs, a square body, a round top
    f.stroke_width(3)
    f.fill("#c9ccd1")
    for lx, ly in ((left, above), (right, above), (left, below), (right, below)):
        f.rect(lx - 8, ly - 8, 16, 16, 2)
    f.fill("#333333")
    f.rect(left + 6, above - 12, right - left - 12, below - above + 24, 8)
    f.fill("#e0245e")
    f.circle((left + right) / 2, (above + below) / 2, 40)
    two, ground = at(x, y, "2"), at(x, y, "GND", "bottom")
    wire("yellow", two, (left, by + step), 190, "up", "up")
    wire("black", ground, (right, by + 10.6 * step), 110, "down", "down")
    words("pin 2", two[0], two[1] + 50, 22, "center", bold=True, colour="white")
    words("GND", ground[0], ground[1] - 45, 22, "center", bold=True, colour="white")
    words("A push button on a breadboard", 600, 40, 30, "center", bold=True)
    words("button", right + 30, above - 40, 22, bold=True)
    pointer(right + 28, above - 30, right - 14, above - 2)
    words("the gap", bx - 14, (above + below) / 2, 20, "right")
    words("The five holes of one column, on one side of the gap, are joined inside the breadboard.", 600, 780, 20, "center")
    words("So the yellow wire reaches the button's top left leg, and the black wire its bottom right leg.", 600, 810, 20,
          "center")
    save("push_button.png")


def pencil_knob() -> None:
    """Lesson 4: 5V through a resistor to one end of a pencil strip, GND to the other, A0 slides between."""
    sheet(1100, 940)
    x, y = 250, 130
    uno(x, y, named=("5V", "GND-top", "A0"))
    f.stroke(INK)                                        # the paper and the pencil strip on it
    f.stroke_width(3)
    f.fill("white")
    f.rect(170, 730, 800, 150, 6)
    f.no_stroke()
    f.fill("#4a4a4a")
    f.rect(220, 780, 700, 50, 4)
    five, ground, a0 = at(x, y, "5V"), at(x, y, "GND", "top"), at(x, y, "A0")
    route("red", five, (five[0], 670), (100, 670), (100, 700))
    route("red", (100, 780), (100, 805), (240, 805))
    f.stroke(INK)                                        # the resistor, between the two red wires
    f.stroke_width(3)
    f.fill("#e8c99a")
    f.rect(82, 700, 36, 80, 12)
    f.no_stroke()
    for band, shade in ((716, "#6b3e1d"), (732, "#222222"), (748, "#e0245e")):
        f.fill(shade)
        f.rect(84, band, 32, 8)
    route("black", ground, (ground[0], 70), (1030, 70), (1030, 805), (900, 805))
    wire("yellow", a0, (600, 800), 90, "down", "up")
    words("A pencil line as a knob", 550, 30, 30, "center", bold=True)
    words("1 kΩ", 20, 730, 20)
    words("resistor", 4, 754, 20)
    words("5V", five[0] - 16, five[1] + 40, 22, "right", bold=True)
    words("GND", ground[0], ground[1] + 45, 22, "center", bold=True, colour="white")
    words("A0", a0[0] + 22, a0[1] + 40, 22, bold=True)
    words("a strip shaded with a soft pencil, on paper", 570, 905, 22, "center", bold=True)
    f.fill(INK)                                          # slide this way and that
    f.no_stroke()
    f.triangle(440, 755, 470, 740, 470, 770)
    f.triangle(760, 755, 730, 740, 730, 770)
    f.rect(470, 751, 50, 8)
    f.rect(680, 751, 50, 8)
    words("slide", 650, 754, 22, "center", bold=True)
    save("pencil_knob.png")


if __name__ == "__main__":
    for picture in (meet_the_uno, sketch_and_board, two_wires, push_button, pencil_knob):
        picture()
