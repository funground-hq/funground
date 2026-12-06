"""Guess my doodle

Draw with the mouse on the white pad, and a model names your drawing while you draw: its three best guesses, with how sure
it is of each. It knows 15 things, listed at the side. It starts with a clock already drawn; press C, or the Clear button,
to draw your own. It needs the models library, which is a separate install: funground-ml.

How it works:
- The pad is a picture of its own (f.create_graphics). Each time the mouse is dragged, a short line is drawn on it from where
  the mouse was to where it is.
- ml.doodle(pad, k=3) looks at the picture and gives a Guess: guess.name is the likeliest thing, guess.score how likely
  (0 to 1), and guess.next the next two.
- The model learnt from 52,500 drawings that people made in Google's game Quick, Draw!. It has seen nobody's drawings but
  those, and it knows only its 15 things: draw anything else and it gives the nearest of them.
- Before it looks, the drawing is fitted to a tiny picture, 28 pixels wide and 28 tall. So where you draw on the pad, and how
  big, does not matter.
- SURE is how big the best score must be before the sketch says "It is a ...". Under it, it says "Maybe a ...".
- In Play the guess comes a moment after you draw, and the first time it asks to download the model (2 MB). On a computer
  it downloads the model once into a models folder beside the sketch. The drawing never leaves your computer.

Make it yours:
- Change SURE from 0.6 to 0.9. The sketch says "Maybe" more often. Is it wrong less often when it does not?
- Draw a thing that is not on the list. What does it call it, and how sure is it?
- Change PEN to 20. Does the model still know your drawing?
- Turn it into a game: show one of THINGS at random, and give a point when the first guess is that thing.
"""
import funground as f
from funground import ml

THINGS = ["apple", "baseball bat", "basketball", "clock", "compass", "cookie", "donut", "ladder", "mountain", "pizza",
          "rabbit", "soccer ball", "spider", "t-shirt", "wheel"]
PAD = (20, 20, 560, 560)            # the drawing pad: left, top, width, height
SIDE = 610                          # where the side's text begins
SURE = 0.6                          # the best score must be this big for "It is a ..."
PEN = 6                             # how wide the pen is
CLEAR = (SIDE, 520, 250, 44)        # the Clear button

pad = None                          # the picture you draw on
drawn = False                       # is anything on the pad?


def inside(box):
    x, y, w, h = box
    return x <= f.mouse_x <= x + w and y <= f.mouse_y <= y + h


def clear():
    global drawn
    pad.background(255)
    drawn = False


def draw_a_clock():
    """The drawing the sketch starts with: a round face and two hands."""
    global drawn
    pad.stroke(30)
    pad.stroke_width(PEN)
    pad.no_fill()
    pad.circle(280, 280, 300)
    pad.line(280, 280, 280, 170)
    pad.line(280, 280, 360, 300)
    drawn = True


def mouse_pressed():
    if inside(CLEAR):
        clear()


def mouse_dragged():
    global drawn
    if inside(PAD):
        x, y = PAD[0], PAD[1]
        pad.stroke(30)
        pad.stroke_width(PEN)
        pad.line(f.pmouse_x - x, f.pmouse_y - y, f.mouse_x - x, f.mouse_y - y)
        drawn = True


def key_pressed():
    if f.key in ("c", "C"):
        clear()


def draw_side(guess):
    ink, soft = (40, 50, 70), (110, 120, 135)
    f.no_stroke()
    f.text_align("left", "top")
    f.text_size(26)
    f.text_style("bold")
    if not drawn:
        f.text("Draw something", SIDE, 30, ink)
    elif guess is None:
        f.text("Let me look...", SIDE, 30, soft)
    elif guess.score >= SURE:
        f.text("It is a " + guess.name + "!", SIDE, 30, (30, 140, 90))
    else:
        f.text("Maybe a " + guess.name + "?", SIDE, 30, (190, 120, 20))
    f.text_style("normal")
    f.text_size(16)
    if drawn and guess is not None:
        for i, each in enumerate([guess] + list(guess.next)):
            y = 90 + i * 46
            f.text(each.name, SIDE, y, ink)
            f.text_align("right", "top")
            f.text(str(round(each.score * 100)) + "%", SIDE + 250, y, soft)
            f.text_align("left", "top")
            f.fill(225, 228, 235)
            f.rect(SIDE, y + 24, 250, 8, 4)
            f.fill((30, 140, 90) if i == 0 else (150, 160, 180))
            f.rect(SIDE, y + 24, max(8, 250 * each.score), 8, 4)
    f.text_size(13)
    f.text_box("It knows: " + ", ".join(THINGS), SIDE, 260, 250, color=soft)
    x, y, w, h = CLEAR
    f.stroke(190, 185, 170)
    f.stroke_width(1.5)
    f.fill(255)
    f.rect(x, y, w, h, 8)
    f.no_stroke()
    f.text_align("center", "center")
    f.text_size(16)
    f.text("Clear  (C)", x + w / 2, y + h / 2, ink)


def setup():
    global pad
    f.size(880, 600, title="Guess my doodle")
    pad = f.create_graphics(PAD[2], PAD[3])
    clear()
    draw_a_clock()


def draw():
    f.background(245, 243, 236)
    x, y, w, h = PAD
    f.image(pad, x, y)
    f.no_fill()
    f.stroke(190)
    f.stroke_width(2)
    f.rect(x, y, w, h, 10)
    draw_side(ml.doodle(pad, k=3) if drawn else None)


f.run()
