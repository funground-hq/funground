"""Shapes and rules

Draw a thing made of simple shapes: a house is a triangle on top of a square. A network names each shape, and your rules, in
plain Python, say what the shapes make together. As a card game, the machine deals a card such as "Draw a house. 30 seconds."
and you win it when the house rule holds. In free drawing there is no card and no clock: draw anything, and read which rule
fits. Press F, or the button, to change between them. Press C, or the Clear button, to wipe the pad. Z, or Undo, takes back
your last stroke, and Y, or Redo, brings it back. It needs the models library, which is a separate install: funground-ml.

How it works:
- Only one part is the network: naming each shape. ml.doodle_shape(picture) looks at ONE shape and says which of 9 simple shapes it
  is: circle, square, triangle, line, star, diamond, zigzag, squiggle or rectangle. It knows nothing about houses or cars.
- Everything else is plain Python: where the shapes are, and which rule holds. The rules are
  near the top: each is a small function that looks at the parts and says True or False. RULES lists them, in order, and the
  first one that holds names the whole thing.
- A part is one stroke: draw each shape in one go, without lifting the pen. So a square drawn side after side is four parts,
  and no rule will fit it. A stroke, or Clear, puts the strokes so far on the list past, and Undo and Redo move the strokes
  between past and future. The pad and the parts are made again from them, so even Clear can be undone.
- Each part is drawn again on a picture of its own (f.create_graphics), and ml.doodle_shape looks at that picture. Its word is
  written on the pad beside the part, so you can see what the network said before any rule runs. One more line of plain
  Python: a "square" much longer than it is tall is called a rectangle.
- Naming the simple shapes first, and then writing rules for what they make together, is an old idea from sketch
  recognition: Tracy Hammond and Randall Davis's LADDER (2003) built an arrow out of three lines, and Kevin Ellis and others
  (2018) had a network find the shapes in a hand drawing before a program found how they fit. Here it is small enough for you
  to write the rules yourself.
- In Play each answer comes a moment after you draw, and the first time it asks to download the shape model (1.5 MB). The
  drawing never leaves your computer.

Make it yours:
- Add a rule of your own: an ice cream is a circle above a triangle. Write the function, then put it in RULES.
- Add a flag: a rectangle beside a line.
- Change the house rule so it needs the triangle BELOW the square. Does a house still win?
- Draw a thing no rule fits, and read what the parts were called.
- Draw a square side after side, in four strokes. What does each stroke get called?
"""
import math

import funground as f
from funground import ml


# ---- The rules: plain Python. Each one looks at the parts and says True or False.
# The words a rule can use are below them: made_of, the, every, above, below, beside, inside.

def house(parts):
    """A triangle above a square."""
    return made_of(parts, "triangle", "square") and above(the(parts, "triangle"), the(parts, "square"))


def tree(parts):
    """A triangle above a rectangle (the trunk)."""
    return made_of(parts, "triangle", "rectangle") and above(the(parts, "triangle"), the(parts, "rectangle"))


def snowman(parts):
    """Two or three circles, each one above the next."""
    if not (made_of(parts, "circle", "circle") or made_of(parts, "circle", "circle", "circle")):
        return False
    balls = from_the_top(parts)
    return all(above(a, b) for a, b in zip(balls, balls[1:]))


def car(parts):
    """A rectangle above two circles (the wheels)."""
    if not made_of(parts, "rectangle", "circle", "circle"):
        return False
    return all(above(the(parts, "rectangle"), wheel) for wheel in every(parts, "circle"))


def lollipop(parts):
    """A circle above a line (the stick)."""
    return made_of(parts, "circle", "line") and above(the(parts, "circle"), the(parts, "line"))


RULES = [house, tree, snowman, car, lollipop]

PAD = (20, 20, 560, 560)            # the drawing pad: left, top, width, height
SIDE = 610                          # where the side's text begins
SECONDS = 30                        # how long each card lasts
CARDS = 5                           # how many cards in a round
PAUSE = 1500                        # how long "Got it!" or "Time!" stays, in thousandths of a second
PEN = 6                             # how wide the pen is
LONG = 1.5                          # a "square" this many times longer than it is tall is a rectangle
MOST = 5                            # the most parts the network is asked about
MODE = (SIDE, 466, 250, 44)         # the button that changes between cards and free drawing

pad = None                          # the picture you draw on
pictures = []                       # one picture for each part, used again and again
strokes = []                        # the pen path: each stroke is a list of points (x, y) on the pad
past = []                           # the strokes as they were before each change, oldest first: Undo goes back to the last
future = []                         # the strokes as they were after the changes that Undo took back: Redo goes forward to the last
parts = []                          # the shapes: each is {"points", "box"}, and "name" once the network has named it
drawing = False                     # is the mouse down on the pad?
mode = "cards"                      # "cards" or "free"
cards = []                          # this round's cards: the names of rules
number = 0                          # which card is on, counting from 0
score = 0                           # the points so far
state = "play"                      # "play", "got", "time" or "over"
since = None                        # when this card's clock began (None until the first stroke) or this message began, in thousandths of a second


# ---- The words the rules use. A part is a dictionary; its "box" is (left, top, right, bottom) on the pad.

def made_of(parts, *names):
    """Are the parts exactly these shapes, in any order? made_of(parts, "circle", "line")"""
    return sorted(p["name"] for p in parts) == sorted(names)


def the(parts, name):
    """The first part with this name."""
    return every(parts, name)[0]


def every(parts, name):
    """All the parts with this name."""
    return [p for p in parts if p["name"] == name]


def from_the_top(parts):
    """The parts, highest first."""
    return sorted(parts, key=lambda p: middle(p)[1])


def middle(part):
    left, top, right, bottom = part["box"]
    return ((left + right) / 2, (top + bottom) / 2)


def overlap_sideways(a, b):
    return min(a["box"][2], b["box"][2]) >= max(a["box"][0], b["box"][0])


def overlap_up_and_down(a, b):
    return min(a["box"][3], b["box"][3]) >= max(a["box"][1], b["box"][1])


def above(a, b):
    """a is above b: its middle is higher, and one is not off to the side of the other."""
    return middle(a)[1] < middle(b)[1] and overlap_sideways(a, b)


def below(a, b):
    return above(b, a)


def beside(a, b):
    """a is beside b: their boxes are side by side, at about the same height."""
    return not overlap_sideways(a, b) and overlap_up_and_down(a, b)


def inside(a, b):
    """a is inside b: a's box is within b's box."""
    return b["box"][0] <= a["box"][0] and b["box"][1] <= a["box"][1] and a["box"][2] <= b["box"][2] and a["box"][3] <= b["box"][3]


def whole_name(parts):
    """The name of the first rule that holds, or None when no rule fits (or a part has no name yet)."""
    if not parts or any(p.get("name") is None for p in parts):
        return None
    for rule in RULES:
        if rule(parts):
            return rule.__name__
    return None


# ---- Plain Python: the parts

def box_of(points):
    xs = [x for x, y in points]
    ys = [y for x, y in points]
    return (min(xs), min(ys), max(xs), max(ys))


def parts_of(all_strokes):
    """One part for each stroke, in the order they were drawn."""
    return [{"points": stroke, "box": box_of(stroke)} for stroke in all_strokes]


# ---- The network: naming each part

def paint_part(picture, part):
    """Draw the part's strokes again on a white picture of its own: the only thing the network sees."""
    picture.background(255)
    picture.stroke(30)
    picture.stroke_width(PEN)
    for p, q in zip(part["points"], part["points"][1:]):
        picture.line(p[0], p[1], q[0], q[1])


def refresh():
    """Find the parts again. Called when the pen is lifted or the pad is cleared."""
    global parts
    parts = parts_of(strokes)
    for part, picture in zip(parts[:MOST], pictures):
        paint_part(picture, part)


def name_parts():
    """Ask the network about each part. A part's name is None until the answer arrives."""
    for part, picture in zip(parts[:MOST], pictures):
        guess = ml.doodle_shape(picture)
        part["name"] = None if guess is None else guess.name
        left, top, right, bottom = part["box"]
        long_side, short_side = max(right - left, bottom - top), max(1, min(right - left, bottom - top))
        if part["name"] == "square" and long_side / short_side >= LONG:
            part["name"] = "rectangle"


# ---- The game

def mouse_in(box):
    x, y, w, h = box
    return x <= f.mouse_x <= x + w and y <= f.mouse_y <= y + h


def a(word):
    """The word with a or an in front: a square, an ice cream."""
    return ("an " if word[0] in "aeiou" else "a ") + word


def list_of(words):
    """'a triangle and a square', 'a rectangle, a circle and a circle'."""
    words = [a(w) for w in words]
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def can_draw():
    """You can draw, and use Clear, Undo and Redo, in free drawing and while a card is on."""
    return mode == "free" or state == "play"


def paint_pad():
    """Paint the pad again from the strokes."""
    pad.background(255)
    pad.stroke(30)
    pad.stroke_width(PEN)
    for stroke in strokes:
        for p, q in zip(stroke, stroke[1:]):
            pad.line(p[0], p[1], q[0], q[1])


def show_strokes(these):
    """Make these the strokes on the pad: paint it again, and find the parts again (so the network is asked again)."""
    global strokes
    strokes = these
    paint_pad()
    refresh()


def empty_pad():
    """An empty pad, with nothing to undo or redo."""
    past.clear()
    future.clear()
    show_strokes([])


def remember(before):
    """A change is coming: keep the strokes as they are now, for Undo. Redo has nothing to bring back after a new change."""
    past.append(before)
    future.clear()


def clear():
    """Wipe the pad. Clear is a change like a stroke, so Undo brings the drawing back."""
    if strokes:
        remember(strokes)
        show_strokes([])


def undo():
    """Go back one change: the strokes now go to the future, and the last of the past comes back."""
    if past:
        future.append(strokes)
        show_strokes(past.pop())


def redo():
    """Go forward one change: the strokes now go to the past, and the last of the future comes back."""
    if future:
        past.append(strokes)
        show_strokes(future.pop())


# Each button: its words, what it does, and the list that must have something in it for it to work
BUTTONS = [("Clear (C)", clear, lambda: strokes), ("Undo (Z)", undo, lambda: past), ("Redo (Y)", redo, lambda: future)]


def button_box(i):
    """The box of the i-th button of the bottom row."""
    return (SIDE + i * 86, 520, 78, 44)


def deal():
    """Make the cards of a round from the rules' names, none twice while there are rules left."""
    left, round_cards = [], []
    for _ in range(CARDS):
        if not left:
            left = [rule.__name__ for rule in RULES]
        card = f.random_choice(left)
        left.remove(card)
        round_cards.append(card)
    return round_cards


def new_round():
    global cards, number, score
    cards = deal()
    number = 0
    score = 0
    show_card()


def show_card():
    global state, since
    empty_pad()
    state = "play"
    since = None                    # the clock starts with the first stroke


def seconds_left():
    if since is None:
        return SECONDS
    return max(0, math.ceil(SECONDS - (f.millis() - since) / 1000))


def end_card(new_state):
    global state, since
    state = new_state
    since = f.millis()


def next_card():
    global number, state
    number += 1
    if number >= len(cards):
        state = "over"
    else:
        show_card()


def check(whole):
    global score
    if whole == cards[number]:
        score += 1
        end_card("got")
    elif seconds_left() == 0:
        end_card("time")


def change_mode():
    global mode
    mode = "free" if mode == "cards" else "cards"
    if mode == "cards":
        new_round()
    else:
        empty_pad()


def mouse_pressed():
    global drawing, since
    for i, (label, action, ready) in enumerate(BUTTONS):
        if can_draw() and ready() and mouse_in(button_box(i)):
            action()
    if mouse_in(MODE):
        change_mode()
    elif mouse_in(PAD) and can_draw():
        drawing = True
        if since is None:
            since = f.millis()
        strokes.append([(f.mouse_x - PAD[0], f.mouse_y - PAD[1])])


def mouse_dragged():
    if drawing and mouse_in(PAD):
        x, y = f.mouse_x - PAD[0], f.mouse_y - PAD[1]
        pad.stroke(30)
        pad.stroke_width(PEN)
        pad.line(f.pmouse_x - PAD[0], f.pmouse_y - PAD[1], x, y)
        strokes[-1].append((x, y))


def mouse_released():
    global drawing
    if drawing:
        drawing = False
        if len(strokes[-1]) > 1:
            remember(strokes[:-1])              # the strokes from before this one
            refresh()
        else:
            strokes.pop()                       # a click that did not move is not a stroke


def key_pressed():
    editing = can_draw() and not drawing
    if f.key in ("c", "C") and editing:
        clear()
    elif f.key in ("z", "Z") and editing:
        undo()
    elif f.key in ("y", "Y") and editing:
        redo()
    elif f.key in ("f", "F"):
        change_mode()
    elif f.key == " " and mode == "cards" and state == "over":
        new_round()


# ---- The screen

def draw_labels():
    """Each part's box, and the network's word for it, on the pad."""
    f.text_size(15)
    f.text_align("left", "bottom")
    for part in parts[:MOST]:
        left, top, right, bottom = part["box"]
        x, y = PAD[0] + left - 6, PAD[1] + top - 6
        f.no_fill()
        f.stroke(120, 150, 210)
        f.stroke_width(1.5)
        f.stroke_dash([6, 4])
        f.rect(x, y, right - left + 12, bottom - top + 12, 6)
        f.no_dash()
        word = part.get("name") or "..."
        f.no_stroke()
        f.fill(120, 150, 210)
        f.rect(x, y - 22, f.text_width(word) + 12, 22, 5)
        f.text(word, x + 6, y - 3, 255)
    f.text_align("left", "top")


def draw_button(box, words, ready=True):
    """A button: dull and grey when it cannot do anything now."""
    x, y, w, h = box
    f.stroke_width(1.5)
    if ready:
        f.stroke(190, 185, 170)
        f.fill(255)
    else:
        f.stroke(225, 222, 215)
        f.fill(238, 236, 230)
    f.rect(x, y, w, h, 8)
    f.no_stroke()
    f.text_align("center", "center")
    f.text_size(15)
    f.text(words, x + w / 2, y + h / 2, (40, 50, 70) if ready else (150, 155, 165))
    f.text_align("left", "top")


def draw_clock():
    f.fill(225, 228, 235)
    f.rect(SIDE, 190, 250, 12, 6)
    f.fill((200, 70, 60) if seconds_left() <= 5 else (30, 140, 90))
    f.rect(SIDE, 190, max(12, 250 * seconds_left() / SECONDS), 12, 6)


def draw_verdict(whole, y):
    """What the rules made of the parts."""
    ink, soft = (40, 50, 70), (110, 120, 135)
    f.text_size(18)
    if not parts:
        f.text("Draw it on the pad", SIDE, y, soft)
    elif len(parts) > MOST:
        f.text_box("That is too many parts: " + str(MOST) + " at most.", SIDE, y, 250, color=soft)
    elif any(p.get("name") is None for p in parts[:MOST]):
        f.text("Let me look...", SIDE, y, soft)
    elif whole:
        f.text_style("bold")
        f.text("That is " + a(whole) + "!", SIDE, y, (30, 140, 90))
        f.text_style("normal")
    else:
        f.text_box("I see " + list_of(p["name"] for p in parts) + ", but no rule fits.", SIDE, y, 250, color=ink)


def draw_tip():
    f.text_size(14)
    f.text_box("Draw each shape in one go.", SIDE, 440, 250, color=(110, 120, 135))


def draw_side(whole):
    ink, soft = (40, 50, 70), (110, 120, 135)
    f.no_stroke()
    f.text_align("left", "top")
    if mode == "free":
        f.text_size(16)
        f.text("Free drawing", SIDE, 30, soft)
        f.text_size(26)
        f.text_style("bold")
        f.text_box("What will your rules see?", SIDE, 70, 250, color=ink)
        f.text_style("normal")
        draw_verdict(whole, 160)
    elif state == "play":
        f.text_size(16)
        f.text("Card " + str(number + 1) + " of " + str(CARDS) + "     Score " + str(score), SIDE, 30, soft)
        f.text_size(26)
        f.text_style("bold")
        f.text_box("Draw " + a(cards[number]) + ". " + str(SECONDS) + " seconds.", SIDE, 70, 250, color=ink)
        f.text_style("normal")
        f.text_size(16)
        f.text(str(seconds_left()) + " seconds left", SIDE, 160, soft)
        draw_clock()
        draw_verdict(whole, 230)
    elif state in ("got", "time"):
        f.text_size(40)
        f.text_style("bold")
        f.text("Got it!" if state == "got" else "Time!", SIDE, 100, (30, 140, 90) if state == "got" else (190, 120, 20))
        f.text_style("normal")
        f.text_size(16)
        f.text("The card was " + a(cards[number]) + ".", SIDE, 170, soft)
    else:
        f.text_size(40)
        f.text_style("bold")
        f.text("Score: " + str(score) + " of " + str(CARDS), SIDE, 100, ink)
        f.text_style("normal")
        f.text_size(18)
        f.text("press Space to play again", SIDE, 170, soft)
    draw_tip()
    for i, (label, action, ready) in enumerate(BUTTONS):
        draw_button(button_box(i), label, can_draw() and bool(ready()))
    draw_button(MODE, "Cards  (F)" if mode == "free" else "Free  (F)")


def setup():
    global pad, pictures
    f.size(880, 600, title="Shapes and rules")
    pad = f.create_graphics(PAD[2], PAD[3])
    pictures = [f.create_graphics(PAD[2], PAD[3]) for _ in range(MOST)]
    new_round()


def draw():
    f.background(245, 243, 236)
    x, y, w, h = PAD
    f.image(pad, x, y)
    f.no_fill()
    f.stroke(190)
    f.stroke_width(2)
    f.rect(x, y, w, h, 10)
    whole = None
    if mode == "free" or state == "play":
        name_parts()
        whole = whole_name(parts) if len(parts) <= MOST else None
        if mode == "cards":
            check(whole)
    elif f.millis() - since > PAUSE:
        next_card()
    draw_labels()
    draw_side(whole)


f.run()
