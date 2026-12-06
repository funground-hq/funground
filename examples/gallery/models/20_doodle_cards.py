"""Doodle cards

A card game against a model, with three levels. The machine deals a card such as "Draw a ladder. 20 seconds." Draw it on the
white pad with the mouse. The model says what it sees as you draw, but it judges your drawing only at the end: when the time
runs out, or when you press Done (or Enter) because you have finished. A round is five cards. Win 3 of the 5 and the next
level opens. The side shows what the model sees: your drawing made 28 x 28, and how sure it is of each thing. Level 1 names
one thing. Level 2 adds how many, how big and what colour. Level 3 draws a thing from shapes, and your rules say what the
shapes make. Press C, or the Clear button, to wipe the pad. Z, or Undo, takes back your last stroke, and Y, or Redo, brings
it back. It needs the models library, which is a separate install: funground-ml.

How it works:
- The game starts at level 1, the only one open. At the end of a round, 3 points or more open the next level, and Space plays
  it. Fewer points: Space plays the same level again. Keys 1, 2 and 3 start a round of any level that is open. LEVELS lists
  the three levels: each has its name, its seconds, and small functions that deal the cards, look at your drawing, decide
  if the card is won, and show what a missed card could have looked like. Gallery 21, Three small apples, and gallery 22,
  Shapes and rules, are these levels as games on their own.
- Level 1, Fifteen things: the pad is a picture of its own (f.create_graphics). ml.doodle(pad, 15) looks at it and gives a
  Guess: guess.name is the thing it thinks you drew, from the 15 in THINGS, and guess.next holds the other 14, so the card's
  thing always has a score for the bars. guess.drawing is what the model looked at: your drawing made 28 x 28, shown with
  f.image(guess.drawing, x, y, w, h). With nothing drawn yet, or while the answer is still on its way, there is no Guess: it
  is None. You win the card when, at the end, the first guess is the card's thing.
- Level 2, How many, how big, what colour: only the noun is the network. Plain Python puts your strokes together into
  drawings (group_strokes), counts them, and measures each one: size_of says small or big, color_of says which colour has
  the most ink. Each drawing is painted again in black on a picture of its own, and ml.doodle names it. Pen colour buttons
  appear on this level only.
- Level 3, Shapes and rules: each stroke is one shape, so draw each shape in one go. ml.doodle_shape names each one: circle,
  square, triangle, line, star, diamond, zigzag, squiggle or rectangle. It knows nothing about houses. Your rules, plain Python
  functions in RULES, say what the shapes make together: a triangle above a square is a house. A rule's docstring says it in
  words, and EXAMPLES_OF_RULES holds a picture of it.
- state says what the game is doing: "play" (a card is on: you draw), "look" (the card has stopped: the time ran out or you
  pressed Done, and the model takes a last look, SETTLE long, so its answer is about your last stroke), "got" (you won it:
  "Got it!"), "time" (you missed it: "Time!", or "Not quite!" after Done, with a drawing from doodle_examples.py, or the rule,
  to show how it could look, until Space) or "over" (the round has ended). The clock, f.millis(), starts with your first
  stroke, so time spent reading the card, or waiting for the model to download, does not count. strokes is every stroke on the pad. A stroke, or Clear, puts the strokes so far on the list past,
  and Undo and Redo move the strokes between past and future. The pad is painted again from them, so even Clear can be undone.
- The models learnt from drawings that people made in Google's game Quick, Draw!. In Play the answer comes a moment after you
  draw, and the first time it asks to download the model (2 MB; 1.5 MB for the shapes). The drawing never leaves your computer.
  A series on the website, Doodle cards: how a machine names your drawing, under How machines learn, explains how it works.

Make it yours:
- Change the seconds of level 1 in LEVELS from 20 to 10. Is the game fair? Which things are hard to draw fast?
- Change NEEDED from 3 to 5. Now a level opens only when you win every card.
- Add a rule of your own for level 3: an ice cream is a circle above a triangle. Write the function and its docstring, give
  it a picture in EXAMPLES_OF_RULES, then put it in RULES.
- Change GAP from 28 to 5. Do two apples drawn close together count as two now in level 2? What goes wrong with a big GAP?
- Draw your own example for a thing in doodle_examples.py. Does the model still name it? Run a card of that thing, and miss it.
"""
import math

import funground as f
from doodle_examples import EXAMPLES
from funground import ml

# ---- Settings

THINGS = ["apple", "baseball bat", "basketball", "clock", "compass", "cookie", "donut", "ladder", "mountain", "pizza",
          "rabbit", "soccer ball", "spider", "t-shirt", "wheel"]
PENS = {"red": (210, 50, 50), "blue": (40, 90, 200), "green": (40, 150, 70), "black": (30, 30, 30)}
COUNT_WORDS = {1: "one", 2: "two", 3: "three"}
SIZES_FOR = {1: ["", "small", "big"], 2: ["", "small"], 3: ["", "small"]}    # three big drawings would not fit on the pad
PAD = (20, 20, 560, 560)            # the drawing pad: left, top, width, height
SIDE = 610                          # where the side's text begins
CARDS = 5                           # how many cards in a round
NEEDED = 3                          # the points that open the next level
PAUSE = 1200                        # how long "Got it!" stays, in thousandths of a second
SETTLE = 600                        # how long the model takes a last look when a card stops, in thousandths of a second
PEN = 6                             # how wide the pen is
GAP = 28                            # level 2: strokes this close, in pixels, belong to the same drawing
MOST_DRAWINGS = 3                   # level 2: the most drawings a card asks for
LONG = 1.5                          # level 3: a "square" this many times longer than it is tall is a rectangle
MOST_PARTS = 5                      # level 3: the most parts the network is asked about
BOX = 120                           # the side of the box that shows how a missed card could look
SEE_ALL = 15                        # level 1: ask the model for all 15 things, so the card's thing always has a score
SEE_LIVE = 84                       # the model's view while you draw: 28 x 28 made 3 times bigger, in pixels
SEE_END = 110                       # the model's view on "Got it!"
SEE_SMALL = 56                      # the biggest of the small views, one for each drawing or part (levels 2 and 3)
BAR = (120, 150, 210)               # the colour of a score bar
NEXT = (SIDE, 520, 250, 44)         # the Next card button, where "Time!" is shown
DONE = (SIDE, 466, 250, 42)         # the Done button: you have finished your drawing
GOOD = (30, 140, 90)                # the colours of a tick and a cross
BAD = (200, 70, 60)
INK = (40, 50, 70)                  # the colours of the side's text
SOFT = (110, 120, 135)

pad = None                          # the picture you draw on
pictures = []                       # levels 2 and 3: one picture for each drawing or part, used again and again
strokes = []                        # the pen path: each stroke is {"color": name, "points": [(x, y), ...]}
past = []                           # the strokes as they were before each change, oldest first: Undo goes back to the last
future = []                         # the strokes as they were after the changes that Undo took back: Redo goes forward to the last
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
state = "play"                      # "play", "look", "got", "time" or "over"
since = None                        # when this card's clock began (None until the first stroke), or the last look or "Got it!" began, in thousandths of a second
ran_out = False                     # did the card stop because the time ran out (not because you pressed Done)?
seen_at_end = None                  # what the network and the rules saw at the end of the card, won or missed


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
    return ml.doodle(pad, SEE_ALL) if has_ink() else None


def level1_won(card, guess):
    return guess is not None and guess.name == card


def score_rows(guess, word):
    """The bars to show: the model's best 3 things, and the card's word too if it is not one of them. Each row is
    (name, score, is_the_card)."""
    everything = [guess] + list(guess.next)
    rows = [(one.name, one.score, one.name == word) for one in everything[:3]]
    if not any(row[2] for row in rows):
        rows += [(one.name, one.score, True) for one in everything[3:] if one.name == word]
    return rows


def level1_show(guess):
    """As you draw: what the model thinks, the 28 x 28 picture it looked at, and its scores."""
    if not has_ink():
        f.text("Draw it on the pad", SIDE, 235, SOFT)
    elif guess is None:
        f.text("Let me look...", SIDE, 235, SOFT)
    else:
        f.text("I see " + a(guess.name) + "?", SIDE, 224, INK)
        f.text_size(13)
        f.text("The model sees:", SIDE, 247, SOFT)
        draw_guess(guess, cards[number], SIDE, 266, SEE_LIVE)


def level1_saw(card, seen):
    """On "Got it!": the model's last look, and its scores."""
    f.text("The model saw:", SIDE, 232, SOFT)
    draw_guess(seen, card, SIDE, 256, SEE_END)


def level1_missed(card, seen):
    """After a miss: a drawing of the card's thing, from doodle_examples.py, beside what the model saw, and its scores."""
    f.text_size(13)
    f.text_box("It could look like this:", SIDE, 138, BOX, 36, color=SOFT)
    f.text_box("The model saw:", SIDE + BOX + 10, 138, BOX, 36, color=SOFT)
    example_box(SIDE, 176)
    draw_strokes(EXAMPLES[card], SIDE + 10, 186, BOX - 20, INK)
    if seen is None:
        draw_view(None, SIDE + BOX + 10, 176, BOX)
        f.text("It saw nothing.", SIDE, 310, SOFT)
    else:
        draw_view(seen.drawing, SIDE + BOX + 10, 176, BOX)
        draw_bars(score_rows(seen, card), SIDE, 310, 250, 24)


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


def level2_marks(card, guesses):
    """Each word of the card with True or False for what your drawing had at the end: [("three", False), ("apples", True)]."""
    def all_have(test):
        return bool(groups) and all(test(g) for g in groups)
    named = len(guesses) == len(groups) and all(guess is not None and guess.name == card["noun"] for guess in guesses)
    marks = [(COUNT_WORDS[card["count"]], len(groups) == card["count"])]
    if card["size"]:
        marks.append((card["size"], all_have(lambda g: g["size"] == card["size"])))
    if card["color"]:
        marks.append((card["color"], all_have(lambda g: g["color"] == card["color"])))
    marks.append((plural(card["noun"]) if card["count"] > 1 else card["noun"], bool(groups) and named))
    return marks


def level2_missed(card, guesses):
    """After a miss: the card's drawings as the card asks (how many, how big, what colour), then a tick or a cross for each word."""
    f.text("It could look like this:", SIDE, 140, SOFT)
    left = example_box(SIDE + (250 - BOX) / 2, 162)
    count = card["count"]
    size = min({"small": 0.3, "": 0.55, "big": 0.85}[card["size"]] * BOX, (BOX - 8 * (count - 1)) / count)
    start = left + (BOX - size * count - 8 * (count - 1)) / 2
    for i in range(count):
        draw_strokes(EXAMPLES[card["noun"]], start + i * (size + 8), 162 + (BOX - size) / 2, size,
                     PENS[card["color"]] if card["color"] else INK)
    f.text("Your drawing had:", SIDE, 292, SOFT)
    draw_marks(level2_marks(card, guesses), SIDE, 316)
    level2_saw(card, guesses, 404)


def level2_saw(card, guesses, y=232):
    """The model's last look at each drawing, and the name it gave it."""
    f.text_size(16)
    f.text("The model saw:", SIDE, y, SOFT)
    if len(groups) > MOST_DRAWINGS:
        f.text_size(14)
        f.text("Too many drawings to look at.", SIDE, y + 24, SOFT)
        return
    draw_views([(guess.drawing if guess else None, guess.name if guess else "...") for guess in guesses], y + 24)


# ---- Level 3, Shapes and rules: the network names each shape, and your rules name the whole
# The rules are plain Python. Each one looks at the parts and says True or False.
# The words a rule can use are below them: made_of, the, every, above, below, beside, inside.

def house(parts):
    """A house: a triangle above a square."""
    return made_of(parts, "triangle", "square") and above(the(parts, "triangle"), the(parts, "square"))


def tree(parts):
    """A tree: a triangle above a rectangle (the trunk)."""
    return made_of(parts, "triangle", "rectangle") and above(the(parts, "triangle"), the(parts, "rectangle"))


def snowman(parts):
    """A snowman: two or three circles, each one above the next."""
    if not (made_of(parts, "circle", "circle") or made_of(parts, "circle", "circle", "circle")):
        return False
    balls = from_the_top(parts)
    return all(above(a, b) for a, b in zip(balls, balls[1:]))


def car(parts):
    """A car: a rectangle above two circles (the wheels)."""
    if not made_of(parts, "rectangle", "circle", "circle"):
        return False
    return all(above(the(parts, "rectangle"), wheel) for wheel in every(parts, "circle"))


def lollipop(parts):
    """A lollipop: a circle above a line (the stick)."""
    return made_of(parts, "circle", "line") and above(the(parts, "circle"), the(parts, "line"))


RULES = [house, tree, snowman, car, lollipop]

# A picture of each rule: the shapes it is made of, each as (name, left, top, right, bottom) in a box from 0 to 100.
# A rule with no picture here is shown without one.
EXAMPLES_OF_RULES = {
    "house": [("triangle", 18, 8, 82, 46), ("square", 24, 46, 76, 94)],
    "tree": [("triangle", 20, 6, 80, 62), ("rectangle", 42, 62, 58, 94)],
    "snowman": [("circle", 36, 6, 64, 34), ("circle", 28, 34, 72, 78), ("circle", 20, 78, 80, 98)],
    "car": [("rectangle", 10, 28, 90, 62), ("circle", 18, 62, 40, 84), ("circle", 60, 62, 82, 84)],
    "lollipop": [("circle", 28, 6, 72, 50), ("line", 50, 50, 50, 96)],
}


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
        part["drawing"] = None if guess is None else guess.drawing      # what the network looked at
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


def rule_named(name):
    """The rule with this name, or None."""
    return next((rule for rule in RULES if rule.__name__ == name), None)


def level3_missed(card, whole):
    """After a miss: the rule's own docstring, the names of the parts you drew, and a picture made from the rule's shapes."""
    rule = rule_named(card)
    f.text("The rule was:", SIDE, 140, SOFT)
    f.text_style("bold")
    f.text_box(rule.__doc__ or "The rule " + card + ".", SIDE, 162, 250, 60, color=INK)
    f.text_style("normal")
    if len(parts) > MOST_PARTS:
        saw = "too many parts"
    else:
        saw = list_of(p.get("name") or "shape" for p in parts) if parts else "nothing"
    f.text_box("I saw: " + saw, SIDE, 226, 250, 40, color=SOFT)
    if card in EXAMPLES_OF_RULES:
        left = example_box(SIDE + (250 - BOX) / 2, 272)
        for name, shape_left, top, right, bottom in EXAMPLES_OF_RULES[card]:
            draw_shape(name, left + 10 + shape_left * (BOX - 20) / 100, 282 + top * (BOX - 20) / 100,
                       left + 10 + right * (BOX - 20) / 100, 282 + bottom * (BOX - 20) / 100)
    level3_saw(card, whole, 402)


def level3_saw(card, whole, y=232):
    """The model's last look at each part, and the name it gave it. The parts keep their pictures from the last look."""
    f.text_size(16)
    f.text("The model saw:", SIDE, y, SOFT)
    draw_views([(part.get("drawing"), part.get("name") or "...") for part in parts[:MOST_PARTS]], y + 24)


# ---- The levels: each one's name and seconds, and the jobs the game gives it
#   deal()          makes the round's cards
#   words(card)     says the card in words, after "Draw "
#   find()          finds what is on the pad again (when the pen is lifted, the pad is cleared or a stroke is undone)
#   look()          asks the network, and the rules, about the pad: "what I see"
#   won(card, seen) says if what I see at the end wins the card
#   show(seen)      writes what I see on the side, as you draw
#   saw(card, seen) on "Got it!": shows what the model looked at
#   missed(card, seen)  after a miss: shows how the card could look, what the model looked at, and what was missing

LEVELS = [
    {"name": "Fifteen things", "seconds": 20, "pens": False, "labels": False,
     "tip": "The model looks at the whole pad and names it.",
     "deal": pick_things, "words": lambda card: a(card), "find": level1_find, "look": level1_look,
     "won": level1_won, "show": level1_show, "saw": level1_saw, "missed": level1_missed, "tip_y": 358},
    {"name": "How many, how big, what colour", "seconds": 30, "pens": True, "labels": False,
     "tip": "The model names each drawing. Plain Python counts and measures.",
     "deal": level2_deal, "words": phrase, "find": level2_find, "look": level2_look,
     "won": level2_won, "show": level2_show, "saw": level2_saw, "missed": level2_missed, "tip_y": 342},
    {"name": "Shapes and rules", "seconds": 30, "pens": False, "labels": True,
     "tip": "Draw each shape in one go.",
     "deal": level3_deal, "words": lambda card: a(card), "find": level3_find, "look": level3_look,
     "won": level3_won, "show": level3_show, "saw": level3_saw, "missed": level3_missed, "tip_y": 342},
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
    return (SIDE + i * 64, 412, 52, 40)


def a(word):
    """The word with a or an in front: a ladder, an apple."""
    return ("an " if word[0] in "aeiou" else "a ") + word


def has_ink():
    """Is anything on the pad? A click that did not move leaves no ink."""
    return any(len(stroke["points"]) > 1 for stroke in strokes)


def paint_pad():
    """Paint the pad again from the strokes, each in its own colour."""
    pad.background(255)
    pad.stroke_width(PEN)
    for stroke in strokes:
        pad.stroke(PENS[stroke["color"]])
        for p, q in zip(stroke["points"], stroke["points"][1:]):
            pad.line(p[0], p[1], q[0], q[1])


def show_strokes(these):
    """Make these the strokes on the pad: paint it again, and find what is on it again (so the network is asked again)."""
    global strokes
    strokes = these
    paint_pad()
    current()["find"]()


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
    """Put the card on: an empty pad, nothing to undo or redo, and a full clock."""
    global state, since, drawing
    past.clear()
    future.clear()
    drawing = False
    show_strokes([])
    state = "play"
    since = None                    # the clock starts with the first stroke


def seconds_left():
    seconds = current()["seconds"]
    if since is None:
        return seconds
    return max(0, math.ceil(seconds - (f.millis() - since) / 1000))


def end_card(new_state):
    """The card is over, won or lost: "Got it!" shows for a moment, "Time!" until you go on."""
    global state, since
    state = new_state
    since = f.millis()


def next_level():
    """The level Space plays: the next one after a good round, the same one again after a poor round or at the last level."""
    if score >= NEEDED and level < len(LEVELS) - 1:
        return level + 1
    return level


def next_card():
    """Go on to the next card, or end the round after the last one."""
    global number, state, opened, newly_opened
    number += 1
    if number < len(cards):
        show_card()
        return
    state = "over"
    newly_opened = score >= NEEDED and next_level() + 1 > opened
    if newly_opened:
        opened = next_level() + 1


def stop(time_is_up):
    """The card stops, when the time runs out or you press Done. A stroke still being drawn is finished first. Then the
    model takes a last look, SETTLE long: in Play its answer comes a moment after you draw, and the last stroke counts too."""
    global state, since, ran_out
    if drawing:
        mouse_released()
    ran_out = time_is_up
    state = "look"
    since = f.millis()


def judge(seen):
    """After the last look: keep what I saw, then win the card when it wins it, or miss it."""
    global score, seen_at_end
    seen_at_end = seen
    if current()["won"](cards[number], seen):
        score += 1
        end_card("got")
    else:
        end_card("time")


def can_finish():
    """Done works while a card is on and something is drawn."""
    return state == "play" and has_ink()


# ---- The mouse and the keys

def mouse_pressed():
    global drawing, pen, since
    if state == "time":
        if mouse_in(NEXT):
            next_card()
        return
    if current()["pens"]:
        for i, name in enumerate(PENS):
            if mouse_in(pen_button(i)):
                pen = name
    for i, (label, action, ready) in enumerate(BUTTONS):
        if state == "play" and ready() and mouse_in(button_box(i)):
            action()
    if can_finish() and mouse_in(DONE):
        stop(False)
    if state == "play" and mouse_in(PAD):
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
    global drawing
    if drawing:
        drawing = False
        if len(strokes[-1]["points"]) > 1:
            remember(strokes[:-1])              # the strokes from before this one
            current()["find"]()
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
    elif f.key == "enter" and editing and can_finish():
        stop(False)
    elif f.key in ("1", "2", "3"):
        if int(f.key) <= opened:                    # a level that is not open yet does nothing
            start_round(int(f.key) - 1)
    elif f.key == " " and state == "time":
        next_card()
    elif f.key == " " and state == "over":
        start_round(next_level())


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
    f.text(label, x + w / 2, y + h / 2, INK if ready else (150, 155, 165))
    f.text_align("left", "top")


def draw_buttons():
    """Done, and the bottom row of Clear, Undo and Redo, while a card is on; Next card after a miss."""
    if state == "time":
        draw_button(NEXT, "Next card  (Space)")
        return
    if state in ("play", "look"):
        draw_button(DONE, "Done  (Enter)", can_finish())
    for i, (label, action, ready) in enumerate(BUTTONS):
        draw_button(button_box(i), label, state == "play" and bool(ready()))


def draw_pens():
    f.text_size(16)
    f.text("Pen colour", SIDE, 390, SOFT)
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
    if state == "look":
        f.text("Let me look at your drawing...", SIDE, 180, INK)
        return
    f.text(str(seconds_left()) + " seconds left", SIDE, 180, SOFT)
    draw_clock()
    current()["show"](seen)
    f.text_size(14)
    f.text_box(current()["tip"], SIDE, current()["tip_y"], 250, 40, color=SOFT)
    if current()["pens"]:
        draw_pens()


def draw_got():
    f.text_size(40)
    f.text_style("bold")
    f.text("Got it!", SIDE, 100, GOOD)
    f.text_style("normal")
    f.text_size(16)
    f.text_box("The card was " + current()["words"](cards[number]) + ".", SIDE, 164, 250, 60, color=SOFT)
    current()["saw"](cards[number], seen_at_end)


def example_box(left, y):
    """Draw the white box that shows an example, BOX pixels each way, with its top left corner at left, y. Gives its left side."""
    f.stroke(190)
    f.stroke_width(2)
    f.fill(255)
    f.rect(left, y, BOX, BOX, 10)
    f.no_stroke()
    return left


def draw_strokes(drawing_of, x, y, size, color):
    """Draw strokes (points from 0 to 100) with their top left corner at x, y, size pixels wide."""
    f.stroke(color)
    f.stroke_width(3)
    for points in drawing_of:
        for p, q in zip(points, points[1:]):
            f.line(x + p[0] * size / 100, y + p[1] * size / 100, x + q[0] * size / 100, y + q[1] * size / 100)
    f.no_stroke()


def draw_shape(name, left, top, right, bottom):
    """Draw a shape of level 3 by its name, in the box with these sides."""
    f.stroke(INK)
    f.stroke_width(3)
    f.no_fill()
    if name == "circle":
        f.ellipse((left + right) / 2, (top + bottom) / 2, right - left, bottom - top)
    elif name == "triangle":
        f.triangle((left + right) / 2, top, left, bottom, right, bottom)
    elif name == "line":
        f.line(left, top, right, bottom)
    else:
        f.rect(left, top, right - left, bottom - top)
    f.no_stroke()


def draw_view(drawing_of, x, y, size):
    """The 28 x 28 picture the model looked at (guess.drawing), size pixels wide, with a thin frame. Each of its pixels is a
    square: no_smooth() stops the big picture from going soft. None draws an empty frame."""
    if drawing_of is not None:
        f.no_smooth()
        f.image(drawing_of, x, y, size, size)
        f.smooth()
    f.no_fill()
    f.stroke(190)
    f.stroke_width(1)
    f.rect(x, y, size, size)
    f.no_stroke()


def draw_bars(rows, x, y, width, step):
    """One score bar for each row of score_rows: the name, how sure the model is as a percent, and a bar as long as
    that. The card's word is bold and green, with a small arrow."""
    f.text_size(13)
    for i, (name, sure, is_the_card) in enumerate(rows):
        top = y + i * step
        f.text_style("bold" if is_the_card else "normal")
        f.text(name, x + 11, top, GOOD if is_the_card else INK)
        f.text_align("right", "top")
        f.text(str(round(sure * 100)) + "%", x + width, top, GOOD if is_the_card else SOFT)
        f.text_align("left", "top")
        f.text_style("normal")
        f.fill(225, 228, 235)
        f.rect(x + 11, top + 16, width - 11, 4, 2)
        f.fill(GOOD if is_the_card else BAR)
        f.rect(x + 11, top + 16, max(2, (width - 11) * sure), 4, 2)
        if is_the_card:
            f.triangle(x, top + 2, x, top + 12, x + 7, top + 7)
    f.no_fill()


def draw_guess(guess, word, x, y, size):
    """The model's view, size pixels wide, with its scores to the right of it."""
    draw_view(guess.drawing, x, y, size)
    draw_bars(score_rows(guess, word), x + size + 14, y, 250 - size - 14, size / 4)


def draw_views(pairs, y):
    """A row of small views, one for each (picture, name), with the name under it, in the middle of the side."""
    if not pairs:
        f.text_size(14)
        f.text("Nothing was drawn.", SIDE, y, SOFT)
        return
    size = min(SEE_SMALL, (250 - 8 * (len(pairs) - 1)) / len(pairs))
    x = SIDE + (250 - size * len(pairs) - 8 * (len(pairs) - 1)) / 2
    for drawing_of, name in pairs:
        draw_view(drawing_of, x, y, size)
        f.text_size(12)
        f.text_align("center", "top")
        f.text(name, x + size / 2, y + size + 3, INK)
        f.text_align("left", "top")
        x += size + 8


def draw_mark(ok, x, y):
    """A green tick or a red cross, about 14 pixels wide, with its middle at x, y."""
    f.stroke_width(3)
    if ok:
        f.stroke(GOOD)
        f.line(x - 7, y, x - 2, y + 5)
        f.line(x - 2, y + 5, x + 7, y - 6)
    else:
        f.stroke(BAD)
        f.line(x - 6, y - 6, x + 6, y + 6)
        f.line(x - 6, y + 6, x + 6, y - 6)
    f.no_stroke()


def draw_marks(marks, x, y):
    """Each word with its mark after it, side by side, going on to the next line when the side is full."""
    f.text_size(18)
    start = x
    for word, ok in marks:
        width = f.text_width(word) + 30
        if x + width > SIDE + 250:
            x, y = start, y + 30
        f.text(word, x, y, INK)
        draw_mark(ok, x + f.text_width(word) + 14, y + 11)
        x += width + 10


def draw_time():
    """The side after a miss: how the card could have looked, and what your drawing was missing. It stays until Space or Next card."""
    f.text_size(34)
    f.text_style("bold")
    f.text("Time!" if ran_out else "Not quite!", SIDE, 52, (190, 120, 20))
    f.text_style("normal")
    f.text_size(15)
    f.text_box("The card was " + current()["words"](cards[number]) + ".", SIDE, 96, 250, 40, color=SOFT)
    f.text_size(16)
    current()["missed"](cards[number], seen_at_end)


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
    if state in ("play", "look"):
        draw_playing(seen)
    elif state == "got":
        draw_got()
    elif state == "time":
        draw_time()
    else:
        draw_over()
    draw_buttons()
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
    if state in ("play", "look"):
        seen = current()["look"]()            # the model's answer shows as you draw, but it is judged only at the end
    if state == "play" and seconds_left() == 0:
        stop(True)
    elif state == "look" and f.millis() - since > SETTLE:
        judge(seen)
    elif state == "got" and f.millis() - since > PAUSE:
        next_card()
    if current()["labels"]:
        draw_labels()
    draw_side(seen)


f.run()
