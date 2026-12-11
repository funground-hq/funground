"""Meaning steps: get from one word to another, one step at a time.

You start on a word and you must reach the target word. The machine shows the five words closest in meaning to the
word you stand on, each with its closeness (how alike two words are in meaning, from 0 to 1). Click one, or press 1
to 5, to stand on it. Go on until the target is one of the five, then pick it. You have the shortest route's steps
and 3 more; the header counts them. B or the Back button goes one step back (that counts as a step). At the end the
sketch says how you did and shows a shortest route. Space or N gives a new pair of words.
The word numbers are from ConceptNet Numberbatch 19.08, by Luminoso Technologies, Inc. (CC BY-SA 4.0); they are
downloaded once, then kept in data/.

How it works:
- A model made the vectors ahead of time: ConceptNet Numberbatch. Each word is a list of numbers, kept in the data
  folder. The first time you play they are downloaded once. After that the game works offline.
- This sketch does only plain Python: the dot products (the same sum as the neuron's in Lemon or orange: multiply in
  pairs and add up), the sorting and the scoring. Meanings.closest() finds the five closest words, closest first,
  and leaves out near-copies of the word, such as its plural.
- The five are worked out once for each word you stand on, and kept.
- data/bridge_pairs.json holds the pairs with their shortest route, found by trying every step from the start word.
  A route is made of the machine's own steps, so the pairs belong to this model.
- At the end the sketch shows your steps next to the shortest, and one shortest route, so you can check the machine.
  Some words are never shown as a neighbour, such as a rude second meaning, and then the sketch says "Some words are
  left out."

Make it yours:
- Change BUTTONS to 3 or 8 and see how the puzzle gets harder or easier. The routes in the file were found for 5, so
  a pair may then be unfair.
- Change SPARE_STEPS to 0 for a hard game, or to None to play with no limit.
- Change the accent colour ACCENT.
- Let the learner type a word instead of clicking.
"""
import json
import os

import funground as f
from meaning import Meanings

BUTTONS = 5                       # how many close words are offered at each step (keys 1 to 5)
SPARE_STEPS = 3                   # steps allowed beyond the shortest route; None for no limit
BACKGROUND = "#f6f3ec"            # light paper colour
INK = "#22262e"                   # dark ink for words
GREY = "#6b7079"                  # notes
ACCENT = "#d2561f"                # the one accent colour: target, route and chosen buttons
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = ("Linking two words in small steps is an old word puzzle. Here each step is one of the machine's "
          "five closest words, and you can see how close.")

# Game state, in module globals.
meanings = None        # the Meanings object (loaded once)
pairs = []             # every pair from bridge_pairs.json
pair = None            # the pair in play: start, target, shortest, route
route = []             # the words stood on so far, the start word first
steps = 0              # the steps taken (a step back counts)
won = False            # True once the target has been picked
lost = False           # True once the steps ran out first
options = []           # [(word, closeness)] for the word we stand on
kept = {}              # word -> its options, so each word is worked out once
rects = []             # the clickable rectangles: (name, x, y, w, h)


def load_pairs():
    """Read the pairs and their shortest routes from the data file."""
    with open(os.path.join(HERE, "data/bridge_pairs.json"), encoding="utf-8") as file:
        return json.load(file)["numberbatch"]


def options_for(word):
    """The five closest words to word, each with its closeness. Worked out once per word, then kept."""
    if word not in kept:
        kept[word] = [(other, meanings.closeness(word, other)) for other in meanings.closest(word, BUTTONS)]
    return kept[word]


def new_pair():
    """Pick a pair at random and stand on its start word."""
    global pair, route, steps, won, lost, options
    pair = pairs[int(f.random(len(pairs)))]
    route, steps, won, lost = [pair["start"]], 0, False, False
    options = options_for(route[-1])


def step_to(word):
    """Stand on word if it is one of the five shown. True if the step was taken, else False (nothing changes)."""
    global steps, won, options
    if won or lost or word not in [w for w, _ in options]:
        return False
    route.append(word)
    steps += 1
    if word == pair["target"]:
        won = True
    check_limit()
    options = options_for(route[-1])
    return True


def limit():
    """The most steps allowed on this pair, or None for no limit."""
    return None if SPARE_STEPS is None else pair["shortest"] + SPARE_STEPS


def check_limit():
    """The round is lost when the steps are used up and the target was not reached."""
    global lost
    if not won and limit() is not None and steps >= limit():
        lost = True


def back():
    """Go one step back. It counts as a step. On the start word (or after winning) it does nothing and returns False."""
    global steps, options
    if won or lost or len(route) < 2:
        return False
    route.pop()
    steps += 1
    check_limit()
    options = options_for(route[-1])
    return True


def target_is_near():
    """True when the target is one of the five."""
    return not (won or lost) and pair["target"] in [w for w, _ in options]


def setup():
    global meanings, pairs
    f.size(900, 600)
    meanings = Meanings()
    pairs = load_pairs()
    new_pair()


def button(name, label, x, y, w, h, hot=False):
    """Draw a button and remember where it is, so a click can find it."""
    rects.append((name, x, y, w, h))
    f.stroke(ACCENT if hot else INK)
    f.stroke_width(2 if hot else 1)
    f.fill("#fbe3d6" if hot else "white")
    f.rect(x, y, w, h, 6)
    f.no_stroke()
    f.fill(INK)
    f.text_size(20)
    f.text(label, x + 14, y + (h - 20) / 2 - 2)


def route_lines(width):
    """The route so far as lines of words joined by arrows, wrapped to width. Only the last two lines are kept."""
    lines, line = [], ""
    for word in route:
        piece = word if not line else line + "  >  " + word
        if line and f.text_width(piece) > width:
            lines.append(line + "  >")
            line = word
        else:
            line = piece
    lines.append(line)
    return lines if len(lines) <= 2 else ["..."] + lines[-2:]


def draw_header():
    f.text_size(30)
    f.fill(INK)
    f.text("Meaning steps", 40, 20)
    f.text_size(20)
    x = 40
    for piece, colour in (("Get from ", INK), (pair["start"], INK), (" to ", INK), (pair["target"], ACCENT)):
        f.fill(colour)
        f.text(piece, x, 70)
        x += f.text_width(piece)
    f.fill(INK)
    counter = "Steps: " + str(steps) + ("" if limit() is None else " of " + str(limit()))
    f.text(counter, 860 - f.text_width(counter), 70)
    f.text_size(16)
    f.fill(GREY)
    f.text("Your route:", 40, 110)
    f.text_size(20)
    f.fill(ACCENT)
    y = 134
    for line in route_lines(820):
        f.text(line, 40, y)
        y += 26


def draw_choices():
    f.text_size(16)
    f.fill(GREY)
    f.text("You stand on " + route[-1] + ". Its five closest words are below, each with its", 40, 184)
    f.text("closeness (how alike two words are in meaning, from 0 to 1).", 40, 204)
    near = target_is_near()
    if near:
        f.text_size(20)
        f.fill(ACCENT)
        f.text(pair["target"] + " is one of the five: pick it!", 40, 230)
    for i, (word, close) in enumerate(options):
        label = f"{i + 1}   {word}    {close:.2f}"
        button("pick" + str(i + 1), label, 40, 268 + i * 54, 440, 46, hot=(word == pair["target"]))
    button("back", "Back (B)", 540, 268, 180, 46)
    f.text_size(13)
    f.fill(GREY)
    f.text("Back counts as a step.", 540, 322)
    f.text("N: a new pair of words.", 540, 342)
    if meanings.left_out(route[-1], BUTTONS):
        f.text("Some words are left out.", 540, 362)


def verdict():
    """How the round went, in a few words."""
    shortest = pair["shortest"]
    if lost:
        return f"Out of steps. The shortest route takes {shortest}."
    if steps == shortest:
        return f"Perfect! {steps} steps: a shortest route."
    over = steps - shortest
    return f"You made it in {steps} steps, {over} more than the shortest ({shortest})."


def draw_result():
    f.text_size(28 if won else 26)
    f.fill(ACCENT if won else INK)
    f.text(verdict(), 40, 220)
    f.text_size(16)
    f.fill(GREY)
    f.text("One shortest route, from the data:", 40, 280)
    f.text_size(22)
    f.fill(INK)
    f.text("  >  ".join(pair["route"]), 40, 310)
    button("new", "New pair (N)", 40, 460, 200, 46)


def draw():
    rects.clear()
    f.background(BACKGROUND)
    draw_header()
    if won or lost:
        draw_result()
    else:
        draw_choices()
    f.text_size(13)
    f.fill(GREY)
    f.text(SOURCE[:SOURCE.index("Here")].strip(), 40, 556)
    f.text(SOURCE[SOURCE.index("Here"):], 40, 574)


def key_pressed():
    k = f.key
    if k in ("1", "2", "3", "4", "5") and not (won or lost) and int(k) <= len(options):
        step_to(options[int(k) - 1][0])
    elif k in ("b", "B"):
        back()
    elif k in ("n", "N", " "):
        new_pair()


def mouse_clicked():
    for name, x, y, w, h in rects:
        if x <= f.mouse_x <= x + w and y <= f.mouse_y <= y + h:
            if name.startswith("pick"):
                step_to(options[int(name[4:]) - 1][0])
            elif name == "back":
                back()
            elif name == "new":
                new_pair()
            return


f.run()
