"""Doodle cards

A card game against a model, with three levels. The machine deals a card such as "Draw a ladder. 20 seconds." Draw it on the
white pad with the mouse. A round is five cards. Win 3 of the 5 and the next level opens. Level 1 names one thing. Level 2
adds how many, how big and what colour. Level 3 draws a thing from shapes, and your rules say what the shapes make. Press C,
or the Clear button, to wipe the pad and start the card's drawing again. It needs the models library, which is a separate
install: funground-ml.

How it works:
- The game starts at level 1, the only one open. At the end of a round, 3 points or more open the next level, and Space plays
  it. Fewer points: Space plays the same level again. Keys 1, 2 and 3 start a round of any level that is open. LEVELS lists
  the three levels: each has its name, its seconds, and small functions that deal the cards, look at your drawing, and decide
  if the card is won. Gallery 21, Three small apples, and gallery 22, Shapes and rules, are these levels as games on their own.
- Level 1, Fifteen things: the pad is a picture of its own (f.create_graphics). ml.doodle(pad) looks at it and gives a Guess:
  guess.name is the thing it thinks you drew, from the 15 in THINGS. With nothing drawn yet, or while the answer is still on
  its way, there is no Guess: it is None. You win the card when the first guess is the card's thing.
- Level 2, How many, how big, what colour: only the noun is the network. Plain Python puts your strokes together into
  drawings (group_strokes), counts them, and measures each one: size_of says small or big, color_of says which colour has
  the most ink. Each drawing is painted again in black on a picture of its own, and ml.doodle names it. Pen colour buttons
  appear on this level only.
- Level 3, Shapes and rules: each stroke is one shape, so draw each shape in one go. ml.doodle_shape names each one: circle,
  square, triangle, line, star, diamond, zigzag, squiggle or rectangle. It knows nothing about houses. Your rules, plain Python
  functions in RULES, say what the shapes make together: a triangle above a square is a house.
- state says what the game is doing: "play" (a card is on), "got" (you won it: "Got it!"), "time" (the time ran out: "Time!") or
  "over" (the round has ended). The clock, f.millis(), starts with your first stroke, so time spent reading the card, or
  waiting for the model to download, does not count.
- The models learnt from drawings that people made in Google's game Quick, Draw!. In Play the answer comes a moment after you
  draw, and the first time it asks to download the model (2 MB; 1.5 MB for the shapes). The drawing never leaves your computer.
  A series on the website, Doodle cards: how a machine names your drawing, under How machines learn, explains how it works.

Make it yours:
- Change the seconds of level 1 in LEVELS from 20 to 10. Is the game fair? Which things are hard to draw fast?
- Change NEEDED from 3 to 5. Now a level opens only when you win every card.
- Add a rule of your own for level 3: an ice cream is a circle above a triangle. Write the function, then put it in RULES.
- Change GAP from 28 to 5. Do two apples drawn close together count as two now in level 2? What goes wrong with a big GAP?
- Make a point worth more when you draw quickly: use seconds_left() when you win.
"""
import math

import funground as f
from funground import ml

# ---- Settings

THINGS = ["apple", "baseball bat", "basketball", "clock", "compass", "cookie", "donut", "ladder", "mountain", "pizza",
          "rabbit", "soccer ball", "spider", "t-shirt", "wheel"]
PENS = {"red": (210, 50, 50), "blue": (40, 90, 200), "green": (40, 150, 70), "black": (30, 30, 30)}
COUNT_WORDS = {2: "two", 3: "three"}
SIZES_FOR = {1: ["", "small", "big"], 2: ["", "small"], 3: ["", "small"]}    # three big drawings would not fit on the pad
PAD = (20, 20, 560, 560)            # the drawing pad: left, top, width, height
SIDE = 610                          # where the side's text begins
CARDS = 5                           # how many cards in a round
NEEDED = 3                          # the points that open the next level
PAUSE = 1200                        # how long "Got it!" or "Time!" stays, in thousandths of a second
PEN = 6                             # how wide the pen is
GAP = 28                            # level 2: strokes this close, in pixels, belong to the same drawing
MOST_DRAWINGS = 3                   # level 2: the most drawings a card asks for
LONG = 1.5                          # level 3: a "square" this many times longer than it is tall is a rectangle
MOST_PARTS = 5                      # level 3: the most parts the network is asked about
CLEAR = (SIDE, 520, 250, 44)        # the Clear button
INK = (40, 50, 70)                  # the colours of the side's text
SOFT = (110, 120, 135)

pad = None                          # the picture you draw on
pictures = []                       # levels 2 and 3: one picture for each drawing or part, used again and again
strokes = []                        # the pen path: each stroke is {"color": name, "points": [(x, y), ...]}
groups = []                         # level 2: the drawings: each is {"strokes", "box", "size", "color"}
parts = []                          # level 3: the shapes: each is {"points", "box"}, and "name" once the network has named it
pen = "black"                       # the colour the pen draws in now
drawing = False                     # is the mouse down on the pad?
level = 0                           # which level is on, counting from 0
opened = 1                          # how many levels are open: the first one to start
newly_opened = False                # did this round open a level?
cards = []                          # this round's cards
number = 0                          # which card is on, counting from 0
score = 0                           # the points so far
state = "play"                      # "play", "got", "time" or "over"
since = None                        # when this card's clock began (None until the first stroke) or this message began, in thousandths of a second


# ---- Level 1, Fifteen things: the network looks at the whole pad

def pick_things():
    """Pick the five things of a round from THINGS, taking each pick out of the list, so a thing never comes twice."""
    left = list(THINGS)
    picked = []
    for _ in range(CARDS):
        thing = f.random_choice(left)
        left.remove(thing)
        picked.append(thing)
    return picked


def level1_find():
    """Level 1 has nothing to find first: the network looks at the pad as it is."""


def level1_look():
    """Ask the network about the whole pad. The Guess is None until something is drawn and the answer arrives."""
    return ml.doodle(pad) if has_ink() else None


def level1_won(card, guess):
    return guess is not None and guess.name == card


def level1_show(guess):
    if not has_ink():
        f.text("Draw it on the pad", SIDE, 235, SOFT)
    elif guess is None:
        f.text("Let me look...", SIDE, 235, SOFT)
    else:
        f.text("I see " + a(guess.name) + "?", SIDE, 235, INK)


# ---- Level 2, How many, how big, what colour: plain Python, and the network names each drawing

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


def level2_deal():
    return [make_card(noun) for noun in pick_things()]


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


def paint_black(picture, paths):
    """Draw the paths again, all in black, on a white picture: the only thing the network sees."""
    picture.background(255)
    picture.stroke(30)
    picture.stroke_width(PEN)
    for points in paths:
        for p, q in zip(points, points[1:]):
            picture.line(p[0], p[1], q[0], q[1])


def level2_find():
    """Find the drawings again. Called when the pen is lifted or the pad is cleared."""
    global groups
    groups = group_strokes(strokes)
    for group in groups:
        group["size"] = size_of(group)
        group["color"] = color_of(group)
    for group, picture in zip(groups[:MOST_DRAWINGS], pictures):
        paint_black(picture, [stroke["points"] for stroke in group["strokes"]])


def level2_look():
    """Ask the network about each drawing, on its own picture. A guess is None until the answer arrives."""
    if len(groups) > MOST_DRAWINGS:
        return []
    return [ml.doodle(picture) for picture in pictures[:len(groups)]]


def drawing_is_right(group, guess, card):
    if guess is None or guess.name != card["noun"]:
        return False
    if card["size"] and group["size"] != card["size"]:
        return False
    return not card["color"] or group["color"] == card["color"]


def level2_won(card, guesses):
    """Every word on the card must hold: how many, then for each drawing what, how big and what colour."""
    if len(groups) != card["count"] or len(guesses) != len(groups):
        return False
    return all(drawing_is_right(g, guess, card) for g, guess in zip(groups, guesses))


def level2_show(guesses):
    """What the sketch makes of the pad: how many drawings, and for each its noun (network), size and colour (plain Python)."""
    if not groups:
        f.text("Draw it on the pad", SIDE, 235, SOFT)
        return
    f.text("I see " + str(len(groups)) + (" drawing" if len(groups) == 1 else " drawings"), SIDE, 235, INK)
    for i, guess in enumerate(guesses):
        noun = guess.name if guess is not None else "..."
        f.text(noun + ", " + (groups[i]["size"] or "medium") + ", " + groups[i]["color"], SIDE, 262 + i * 24, SOFT)


# ---- Level 3, Shapes and rules: the network names each shape, and your rules name the whole
# The rules are plain Python. Each one looks at the parts and says True or False.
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


# The words the rules use. A part is a dictionary; its "box" is (left, top, right, bottom) on the pad.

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


# Level 3's parts and cards

def list_of(words):
    """'a triangle and a square', 'a rectangle, a circle and a circle'."""
    words = [a(w) for w in words]
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def level3_deal():
    """Make the cards of a round from the rules' names, none twice while there are rules left."""
    left, round_cards = [], []
    for _ in range(CARDS):
        if not left:
            left = [rule.__name__ for rule in RULES]
        card = f.random_choice(left)
        left.remove(card)
        round_cards.append(card)
    return round_cards


def level3_find():
    """One part for each stroke, in the order they were drawn. Called when the pen is lifted or the pad is cleared."""
    global parts
    parts = [{"points": stroke["points"], "box": box_of(stroke["points"])} for stroke in strokes]
    for part, picture in zip(parts[:MOST_PARTS], pictures):
        paint_black(picture, [part["points"]])


def name_parts():
    """Ask the network about each part. A part's name is None until the answer arrives."""
    for part, picture in zip(parts[:MOST_PARTS], pictures):
        guess = ml.doodle_shape(picture)
        part["name"] = None if guess is None else guess.name
        left, top, right, bottom = part["box"]
        long_side, short_side = max(right - left, bottom - top), max(1, min(right - left, bottom - top))
        if part["name"] == "square" and long_side / short_side >= LONG:
            part["name"] = "rectangle"


def level3_look():
    """Name the parts, then ask the rules what they make together. None when no rule fits yet."""
    name_parts()
    return whole_name(parts) if len(parts) <= MOST_PARTS else None


def level3_won(card, whole):
    return whole == card


def level3_show(whole):
    """What the rules made of the parts."""
    f.text_size(18)
    if not parts:
        f.text("Draw it on the pad", SIDE, 235, SOFT)
    elif len(parts) > MOST_PARTS:
        f.text_box("That is too many parts: " + str(MOST_PARTS) + " at most.", SIDE, 235, 250, color=SOFT)
    elif any(p.get("name") is None for p in parts):
        f.text("Let me look...", SIDE, 235, SOFT)
    elif whole:
        f.text_style("bold")
        f.text("That is " + a(whole) + "!", SIDE, 235, (30, 140, 90))
        f.text_style("normal")
    else:
        f.text_box("I see " + list_of(p["name"] for p in parts) + ", but no rule fits.", SIDE, 235, 250, color=INK)


# ---- The levels: each one's name and seconds, and the jobs the game gives it
#   deal()          makes the round's cards
#   words(card)     says the card in words, after "Draw "
#   find()          finds what is on the pad again (when the pen is lifted or the pad is cleared)
#   look()          asks the network, and the rules, about the pad: "what I see"
#   won(card, seen) says if what I see wins the card
#   show(seen)      writes what I see on the side

LEVELS = [
    {"name": "Fifteen things", "seconds": 20, "pens": False, "labels": False,
     "tip": "The model looks at the whole pad and names it.",
     "deal": pick_things, "words": lambda card: a(card), "find": level1_find, "look": level1_look,
     "won": level1_won, "show": level1_show},
    {"name": "How many, how big, what colour", "seconds": 30, "pens": True, "labels": False,
     "tip": "The model names each drawing. Plain Python counts them and checks size and colour.",
     "deal": level2_deal, "words": phrase, "find": level2_find, "look": level2_look,
     "won": level2_won, "show": level2_show},
    {"name": "Shapes and rules", "seconds": 30, "pens": False, "labels": True,
     "tip": "Draw each shape in one go.",
     "deal": level3_deal, "words": lambda card: a(card), "find": level3_find, "look": level3_look,
     "won": level3_won, "show": level3_show},
]


def current():
    """The level that is on."""
    return LEVELS[level]


# ---- The game: one round, one card, one clock for every level

def mouse_in(box):
    x, y, w, h = box
    return x <= f.mouse_x <= x + w and y <= f.mouse_y <= y + h


def pen_button(i):
    """The box of the i-th colour button."""
    return (SIDE + i * 64, 455, 52, 40)


def a(word):
    """The word with a or an in front: a ladder, an apple."""
    return ("an " if word[0] in "aeiou" else "a ") + word


def has_ink():
    """Is anything on the pad? A click that did not move leaves no ink."""
    return any(len(stroke["points"]) > 1 for stroke in strokes)


def clear():
    global strokes, drawing
    pad.background(255)
    strokes = []
    drawing = False
    current()["find"]()


def start_round(which):
    """Start a round of level number which (counting from 0): new cards, no points."""
    global level, cards, number, score, pen
    level = which
    pen = "black"
    cards = current()["deal"]()
    number = 0
    score = 0
    show_card()


def show_card():
    """Put the card on: an empty pad and a full clock."""
    global state, since
    clear()
    state = "play"
    since = None                    # the clock starts with the first stroke


def seconds_left():
    seconds = current()["seconds"]
    if since is None:
        return seconds
    return max(0, math.ceil(seconds - (f.millis() - since) / 1000))


def end_card(new_state):
    """The card is over, won or lost: show the message for a moment."""
    global state, since
    state = new_state
    since = f.millis()


def next_level():
    """The level Space plays: the next one after a good round, the same one again after a poor round or at the last level."""
    if score >= NEEDED and level < len(LEVELS) - 1:
        return level + 1
    return level


def next_card():
    global number, state, opened, newly_opened
    number += 1
    if number < len(cards):
        show_card()
        return
    state = "over"
    newly_opened = score >= NEEDED and next_level() + 1 > opened
    if newly_opened:
        opened = next_level() + 1


def check(seen):
    """Win the card when what I see wins it; lose it when the time is up."""
    global score
    if current()["won"](cards[number], seen):
        score += 1
        end_card("got")
    elif seconds_left() == 0:
        end_card("time")


# ---- The mouse and the keys

def mouse_pressed():
    global drawing, pen, since
    if current()["pens"]:
        for i, name in enumerate(PENS):
            if mouse_in(pen_button(i)):
                pen = name
    if mouse_in(CLEAR):
        clear()
    elif state == "play" and mouse_in(PAD):
        drawing = True
        if since is None:
            since = f.millis()
        strokes.append({"color": pen, "points": [(f.mouse_x - PAD[0], f.mouse_y - PAD[1])]})


def mouse_dragged():
    if drawing and state == "play" and mouse_in(PAD):
        x, y = f.mouse_x - PAD[0], f.mouse_y - PAD[1]
        pad.stroke(PENS[pen])
        pad.stroke_width(PEN)
        pad.line(f.pmouse_x - PAD[0], f.pmouse_y - PAD[1], x, y)
        strokes[-1]["points"].append((x, y))


def mouse_released():
    global drawing, strokes
    if drawing:
        drawing = False
        strokes = [s for s in strokes if len(s["points"]) > 1]        # a click that did not move is not a stroke
        current()["find"]()


def key_pressed():
    if f.key in ("c", "C"):
        clear()
    elif f.key in ("1", "2", "3"):
        if int(f.key) <= opened:                    # a level that is not open yet does nothing
            start_round(int(f.key) - 1)
    elif f.key == " " and state == "over":
        start_round(next_level())


# ---- The screen

def draw_button():
    x, y, w, h = CLEAR
    f.stroke(190, 185, 170)
    f.stroke_width(1.5)
    f.fill(255)
    f.rect(x, y, w, h, 8)
    f.no_stroke()
    f.text_align("center", "center")
    f.text_size(16)
    f.text("Clear  (C)", x + w / 2, y + h / 2, INK)
    f.text_align("left", "top")


def draw_pens():
    f.text_size(16)
    f.text("Pen colour", SIDE, 425, SOFT)
    for i, name in enumerate(PENS):
        x, y, w, h = pen_button(i)
        f.stroke(INK if name == pen else (200, 195, 185))
        f.stroke_width(4 if name == pen else 1.5)
        f.fill(PENS[name])
        f.rect(x, y, w, h, 8)
    f.no_stroke()


def draw_levels():
    """A marker for each level: green when it is open, grey when it is not. The one that is on has a ring."""
    f.text_size(14)
    f.text("Levels", SIDE, 574, SOFT)
    f.text_align("center", "center")
    for i in range(len(LEVELS)):
        x, y = SIDE + 90 + i * 36, 583
        if i == level:
            f.stroke(INK)
            f.stroke_width(3)
        else:
            f.no_stroke()
        f.fill((30, 140, 90) if i < opened else (225, 228, 235))
        f.circle(x, y, 24)
        f.no_stroke()
        f.text(str(i + 1), x, y, 255 if i < opened else SOFT)
    f.text_align("left", "top")


def draw_header():
    f.text_size(15)
    f.text_style("bold")
    f.text_box("Level " + str(level + 1) + ": " + current()["name"], SIDE, 8, 250, 40, color=INK)
    f.text_style("normal")


def draw_clock():
    """The bar that shrinks as the time runs out."""
    f.fill(225, 228, 235)
    f.rect(SIDE, 205, 250, 12, 6)
    f.fill((200, 70, 60) if seconds_left() <= 5 else (30, 140, 90))
    f.rect(SIDE, 205, max(12, 250 * seconds_left() / current()["seconds"]), 12, 6)


def draw_labels():
    """Level 3: each part's box, and the network's word for it, on the pad."""
    f.text_size(15)
    f.text_align("left", "bottom")
    for part in parts[:MOST_PARTS]:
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


def draw_playing(seen):
    f.text_size(15)
    f.text("Card " + str(number + 1) + " of " + str(CARDS) + "     Score " + str(score), SIDE, 52, SOFT)
    f.text_size(22)
    f.text_style("bold")
    f.text_box("Draw " + current()["words"](cards[number]) + ". " + str(current()["seconds"]) + " seconds.", SIDE, 80, 250, 95,
               color=INK)
    f.text_style("normal")
    f.text_size(16)
    f.text(str(seconds_left()) + " seconds left", SIDE, 180, SOFT)
    draw_clock()
    current()["show"](seen)
    f.text_size(14)
    f.text_box(current()["tip"], SIDE, 350, 250, 60, color=SOFT)
    if current()["pens"]:
        draw_pens()


def draw_message(words, color):
    f.text_size(40)
    f.text_style("bold")
    f.text(words, SIDE, 100, color)
    f.text_style("normal")
    f.text_size(16)
    f.text_box("The card was " + current()["words"](cards[number]) + ".", SIDE, 170, 250, 60, color=SOFT)


def over_words():
    """What the side says when the round has ended: a headline, and what Space does."""
    if score < NEEDED:
        return "You need " + str(NEEDED) + " to go on.", "Press Space to try level " + str(level + 1) + " again."
    if level == len(LEVELS) - 1:
        return "You beat the game!", "Press Space to play level " + str(level + 1) + " again."
    if newly_opened:
        return "Level " + str(level + 2) + " is open!", "Press Space to play it."
    return "Well done!", "Press Space to play level " + str(level + 2) + "."


def draw_over():
    headline, instruction = over_words()
    f.text_size(34)
    f.text_style("bold")
    f.text("Score: " + str(score) + " of " + str(CARDS), SIDE, 100, INK)
    f.text_size(22)
    f.text_box(headline, SIDE, 160, 250, 60, color=(30, 140, 90) if score >= NEEDED else INK)
    f.text_style("normal")
    f.text_size(18)
    f.text_box(instruction, SIDE, 215, 250, 60, color=SOFT)


def draw_side(seen):
    f.no_stroke()
    f.text_align("left", "top")
    draw_header()
    if state == "play":
        draw_playing(seen)
    elif state == "got":
        draw_message("Got it!", (30, 140, 90))
    elif state == "time":
        draw_message("Time!", (190, 120, 20))
    else:
        draw_over()
    draw_button()
    draw_levels()


def setup():
    global pad, pictures
    f.size(880, 600, title="Doodle cards")
    pad = f.create_graphics(PAD[2], PAD[3])
    pictures = [f.create_graphics(PAD[2], PAD[3]) for _ in range(max(MOST_DRAWINGS, MOST_PARTS))]
    start_round(0)


def draw():
    f.background(245, 243, 236)
    x, y, w, h = PAD
    f.image(pad, x, y)
    f.no_fill()
    f.stroke(190)
    f.stroke_width(2)
    f.rect(x, y, w, h, 10)
    seen = None
    if state == "play":
        seen = current()["look"]()
        check(seen)
    elif state != "over" and f.millis() - since > PAUSE:
        next_card()
    if current()["labels"]:
        draw_labels()
    draw_side(seen)


f.run()
