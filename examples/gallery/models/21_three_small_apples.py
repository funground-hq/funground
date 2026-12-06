"""Three small apples

A card game with harder cards. The machine deals a card such as "Draw three small red apples. 30 seconds." Draw it on the
white pad with the mouse, and pick the pen colour with the buttons. You win the card when everything on it is true: how many
drawings, how big they are, what colour they are, and what they are. A round is five cards. Press C, or the Clear button, to
wipe the pad. Z, or Undo, takes back your last stroke, and Y, or Redo, brings it back. It needs the models library, which is a
separate install: funground-ml.

How it works:
- Only one part is the neural network: the noun. ml.doodle(picture) looks at ONE drawing and says which of its 15 things it is.
  It knows nothing about numbers, sizes or colours. Everything else is plain Python, with no model.
- The pen path is kept as a list of strokes. Each stroke is a dictionary: its colour, and a list of points. A stroke, or Clear,
  puts the strokes so far on the list past, and Undo and Redo move the strokes between past and future. The pad is painted
  again from them, so even Clear can be undone.
- HOW MANY: group_strokes() puts strokes together when their boxes touch, after the boxes are made a little bigger (GAP). Each
  group is one drawing, so the number of groups is how many things you drew. Three apples with gaps between them are three
  groups. Two apples touching are one group.
- HOW BIG and WHAT COLOUR: size_of() compares the group's longer side with the pad: under a quarter is "small", over a half is
  "big", and in between has no size word, so a card with no size word takes any size. color_of() adds up the length of ink of
  each colour in the group, and the colour with the most ink wins.
- The model only learnt black drawings, so each group is painted again, in black, on a picture of its own (f.create_graphics),
  and ml.doodle looks at that picture. A few pictures are made once and used again. This happens when you lift the pen, and
  again after Clear, Undo or Redo.
- In Play each answer comes a moment after you draw, and the first time it asks to download the model (2 MB). The drawing never
  leaves your computer.

Make it yours:
- Change GAP from 28 to 5. Do two apples drawn close together count as two now? What goes wrong with a big GAP?
- Change SECONDS from 30 to 15. Which cards are too hard?
- Add a pen colour: a name and an RGB number in PENS, and a place for it in the buttons.
- Add a new size word: "tiny" for a group under a tenth of the pad.
- Add a card rule of your own, such as "all the drawings must be in a row".
"""
import math

import funground as f
from funground import ml

THINGS = ["apple", "baseball bat", "basketball", "clock", "compass", "cookie", "donut", "ladder", "mountain", "pizza",
          "rabbit", "soccer ball", "spider", "t-shirt", "wheel"]
PENS = {"red": (210, 50, 50), "blue": (40, 90, 200), "green": (40, 150, 70), "black": (30, 30, 30)}
COUNT_WORDS = {2: "two", 3: "three"}
SIZES_FOR = {1: ["", "small", "big"], 2: ["", "small"], 3: ["", "small"]}    # three big drawings would not fit on the pad
PAD = (20, 20, 560, 560)            # the drawing pad: left, top, width, height
SIDE = 610                          # where the side's text begins
SECONDS = 30                        # how long each card lasts
CARDS = 5                           # how many cards in a round
PAUSE = 1200                        # how long "Got it!" or "Time!" stays, in thousandths of a second
PEN = 6                             # how wide the pen is
GAP = 28                            # strokes this close, in pixels, belong to the same drawing
MOST = 3                            # the most drawings a card asks for

pad = None                          # the picture you draw on
pictures = []                       # one picture for each drawing in the group, used again and again
strokes = []                        # the pen path: each stroke is {"color": name, "points": [(x, y), ...]}
past = []                           # the strokes as they were before each change, oldest first: Undo goes back to the last
future = []                         # the strokes as they were after the changes that Undo took back: Redo goes forward to the last
groups = []                         # the drawings: each is {"strokes", "box", "size", "color"}
pen = "black"                       # the colour the pen draws in now
drawing = False                     # is the mouse down on the pad?
cards = []                          # this round's cards
number = 0                          # which card is on, counting from 0
score = 0                           # the points so far
state = "play"                      # "play", "got", "time" or "over"
since = None                        # when this card's clock began (None until the first stroke) or this message began, in thousandths of a second


def inside(box):
    x, y, w, h = box
    return x <= f.mouse_x <= x + w and y <= f.mouse_y <= y + h


def pen_button(i):
    """The box of the i-th colour button."""
    return (SIDE + i * 64, 455, 52, 40)


# ---- The cards

def plural(noun):
    return noun + "es" if noun.endswith("s") else noun + "s"


def phrase(card):
    """The card in words: 'a big red wheel', 'two apples', 'three small baseball bats'."""
    words = [word for word in (card["size"], card["color"]) if word]
    if card["count"] == 1:
        first = words[0] if words else card["noun"]
        start = "an" if first[0] in "aeiou" else "a"
        return " ".join([start] + words + [card["noun"]])
    return " ".join([COUNT_WORDS[card["count"]]] + words + [plural(card["noun"])])


def make_card(noun):
    count = f.random_choice([1, 2, 3])
    return {"count": count, "size": f.random_choice(SIZES_FOR[count]), "color": f.random_choice([""] + list(PENS)), "noun": noun}


def deal():
    """Make the cards of a round. The nouns are picked from THINGS and taken out, so a thing never comes twice."""
    left = list(THINGS)
    round_cards = []
    for _ in range(CARDS):
        noun = f.random_choice(left)
        left.remove(noun)
        round_cards.append(make_card(noun))
    return round_cards


# ---- Plain Python: how many, how big, what colour

def box_of(points):
    xs = [x for x, y in points]
    ys = [y for x, y in points]
    return (min(xs), min(ys), max(xs), max(ys))


def join_boxes(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


def touch(a, b):
    """Do two boxes touch? Box a is first made bigger by GAP on every side."""
    return a[0] - GAP <= b[2] and b[0] <= a[2] + GAP and a[1] - GAP <= b[3] and b[1] <= a[3] + GAP


def group_strokes(all_strokes):
    """Put the strokes into drawings. A stroke joins every group it touches, and those groups become one."""
    found = []
    for stroke in all_strokes:
        box = box_of(stroke["points"])
        joined = {"strokes": [stroke], "box": box}
        for group in list(found):
            if touch(box, group["box"]):
                joined["strokes"] += group["strokes"]
                joined["box"] = join_boxes(joined["box"], group["box"])
                found.remove(group)
        found.append(joined)
    return found


def size_of(group):
    """'small', 'big', or '' when the drawing is in between."""
    left, top, right, bottom = group["box"]
    side = max(right - left, bottom - top)
    if side < PAD[2] / 4:
        return "small"
    if side > PAD[2] / 2:
        return "big"
    return ""


def length_of(stroke):
    points = stroke["points"]
    return sum(math.dist(p, q) for p, q in zip(points, points[1:]))


def color_of(group):
    """The colour with the most ink (the most pen line) in the drawing."""
    ink = {}
    for stroke in group["strokes"]:
        ink[stroke["color"]] = ink.get(stroke["color"], 0) + length_of(stroke)
    return max(ink, key=ink.get)


# ---- The network: only the noun

def paint_group(picture, group):
    """Draw the group's strokes again, all in black, on a white picture: the only thing the model sees."""
    picture.background(255)
    picture.stroke(30)
    picture.stroke_width(PEN)
    for stroke in group["strokes"]:
        points = stroke["points"]
        for p, q in zip(points, points[1:]):
            picture.line(p[0], p[1], q[0], q[1])


def refresh():
    """Find the drawings again. Called when the pen is lifted or the pad is cleared."""
    global groups
    groups = group_strokes(strokes)
    for group in groups:
        group["size"] = size_of(group)
        group["color"] = color_of(group)
    for group, picture in zip(groups[:MOST], pictures):
        paint_group(picture, group)


def name_drawings():
    """Ask the model about each drawing, on its own picture. A guess is None until the answer arrives."""
    if len(groups) > MOST:
        return []
    return [ml.doodle(picture) for picture in pictures[:len(groups)]]


def drawing_is_right(group, guess, card):
    if guess is None or guess.name != card["noun"]:
        return False
    if card["size"] and group["size"] != card["size"]:
        return False
    return not card["color"] or group["color"] == card["color"]


def card_is_won(guesses, card):
    """Every word on the card must hold: how many, then for each drawing what, how big and what colour."""
    if len(groups) != card["count"] or len(guesses) != len(groups):
        return False
    return all(drawing_is_right(g, guess, card) for g, guess in zip(groups, guesses))


# ---- The game

def paint_pad():
    """Paint the pad again from the strokes, each in its own colour."""
    pad.background(255)
    pad.stroke_width(PEN)
    for stroke in strokes:
        pad.stroke(PENS[stroke["color"]])
        for p, q in zip(stroke["points"], stroke["points"][1:]):
            pad.line(p[0], p[1], q[0], q[1])


def show_strokes(these):
    """Make these the strokes on the pad: paint it again, and find the drawings again (so the model is asked again)."""
    global strokes
    strokes = these
    paint_pad()
    refresh()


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


def new_round():
    global cards, number, score
    cards = deal()
    number = 0
    score = 0
    show_card()


def show_card():
    """Put the card on: an empty pad, nothing to undo or redo, and a full clock."""
    global state, since
    past.clear()
    future.clear()
    show_strokes([])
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


def check(guesses):
    global score
    if card_is_won(guesses, cards[number]):
        score += 1
        end_card("got")
    elif seconds_left() == 0:
        end_card("time")


def mouse_pressed():
    global drawing, pen, since
    for i, name in enumerate(PENS):
        if inside(pen_button(i)):
            pen = name
    for i, (label, action, ready) in enumerate(BUTTONS):
        if state == "play" and ready() and inside(button_box(i)):
            action()
    if state == "play" and inside(PAD):
        drawing = True
        if since is None:
            since = f.millis()
        strokes.append({"color": pen, "points": [(f.mouse_x - PAD[0], f.mouse_y - PAD[1])]})


def mouse_dragged():
    if drawing and inside(PAD):
        x, y = f.mouse_x - PAD[0], f.mouse_y - PAD[1]
        pad.stroke(PENS[pen])
        pad.stroke_width(PEN)
        pad.line(f.pmouse_x - PAD[0], f.pmouse_y - PAD[1], x, y)
        strokes[-1]["points"].append((x, y))


def mouse_released():
    global drawing
    if drawing:
        drawing = False
        if len(strokes[-1]["points"]) > 1:
            remember(strokes[:-1])              # the strokes from before this one
            refresh()
        else:
            strokes.pop()                       # a click that did not move is not a stroke


def key_pressed():
    editing = state == "play" and not drawing
    if f.key in ("c", "C") and editing:
        clear()
    elif f.key in ("z", "Z") and editing:
        undo()
    elif f.key in ("y", "Y") and editing:
        redo()
    elif f.key == " " and state == "over":
        new_round()


# ---- The screen

def draw_button(box, label, ready=True):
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
    f.text(label, x + w / 2, y + h / 2, (40, 50, 70) if ready else (150, 155, 165))
    f.text_align("left", "top")


def draw_buttons():
    """The bottom row of Clear, Undo and Redo: grey when there is nothing for them to do."""
    for i, (label, action, ready) in enumerate(BUTTONS):
        draw_button(button_box(i), label, state == "play" and bool(ready()))


def draw_pens():
    f.text_size(16)
    f.text("Pen colour", SIDE, 425, (110, 120, 135))
    for i, name in enumerate(PENS):
        x, y, w, h = pen_button(i)
        f.stroke((40, 50, 70) if name == pen else (200, 195, 185))
        f.stroke_width(4 if name == pen else 1.5)
        f.fill(PENS[name])
        f.rect(x, y, w, h, 8)
    f.no_stroke()


def draw_clock():
    """The bar that shrinks as the time runs out."""
    f.fill(225, 228, 235)
    f.rect(SIDE, 205, 250, 12, 6)
    f.fill((200, 70, 60) if seconds_left() <= 5 else (30, 140, 90))
    f.rect(SIDE, 205, max(12, 250 * seconds_left() / SECONDS), 12, 6)


def draw_seen(guesses):
    """What the sketch makes of the pad: how many drawings, and for each its noun (model), size and colour (plain Python)."""
    soft = (110, 120, 135)
    if not groups:
        f.text("Draw it on the pad", SIDE, 235, soft)
        return
    f.text("I see " + str(len(groups)) + (" drawing" if len(groups) == 1 else " drawings"), SIDE, 235, (40, 50, 70))
    for i, guess in enumerate(guesses):
        noun = guess.name if guess is not None else "..."
        f.text(noun + ", " + (groups[i]["size"] or "medium") + ", " + groups[i]["color"], SIDE, 262 + i * 24, soft)


def draw_playing(guesses):
    f.text_size(16)
    f.text("Card " + str(number + 1) + " of " + str(CARDS) + "     Score " + str(score), SIDE, 30, (110, 120, 135))
    f.text_size(22)
    f.text_style("bold")
    f.text_box("Draw " + phrase(cards[number]) + ". " + str(SECONDS) + " seconds.", SIDE, 62, 250, 110, color=(40, 50, 70))
    f.text_style("normal")
    f.text_size(16)
    f.text(str(seconds_left()) + " seconds left", SIDE, 180, (110, 120, 135))
    draw_clock()
    draw_seen(guesses)
    f.text_size(13)
    f.text_box("The model names each drawing. Plain Python counts them and checks size and colour.", SIDE, 350, 250, 60,
               color=(110, 120, 135))
    draw_pens()


def draw_message(words, color):
    f.text_size(40)
    f.text_style("bold")
    f.text(words, SIDE, 100, color)
    f.text_style("normal")
    f.text_size(16)
    f.text_box("The card was " + phrase(cards[number]) + ".", SIDE, 170, 250, 60, color=(110, 120, 135))


def draw_over():
    f.text_size(40)
    f.text_style("bold")
    f.text("Score: " + str(score) + " of " + str(CARDS), SIDE, 100, (40, 50, 70))
    f.text_style("normal")
    f.text_size(18)
    f.text("press Space to play again", SIDE, 170, (110, 120, 135))


def draw_side(guesses):
    f.no_stroke()
    f.text_align("left", "top")
    if state == "play":
        draw_playing(guesses)
    elif state == "got":
        draw_message("Got it!", (30, 140, 90))
    elif state == "time":
        draw_message("Time!", (190, 120, 20))
    else:
        draw_over()
    draw_buttons()


def setup():
    global pad, pictures
    f.size(880, 600, title="Three small apples")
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
    guesses = []
    if state == "play":
        guesses = name_drawings()
        check(guesses)
    elif f.millis() - since > PAUSE:
        next_card()
    draw_side(guesses)


f.run()
