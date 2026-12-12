"""Odd one out

Four words sit on four cards. One does not belong with the other three. Click the card, or press 1, 2, 3 or 4, to
choose it. Then the machine plays the same puzzle and shows the numbers it used. You score a point when you and the
machine pick the same word, and a run of the same picks is your streak. Press Space or Enter, or click Next, for the
next puzzle. There are 40, and they start again, shuffled, when they run out.
The word numbers are from ConceptNet Numberbatch 19.08, by Luminoso Technologies, Inc. (CC BY-SA 4.0); they are
downloaded once, then kept in data/.

How it works:
- A model made the word vectors ahead of time. A vector is a long list of numbers that stands for one word. This
  sketch uses ConceptNet Numberbatch (word vectors built from ConceptNet, a network of everyday facts about words,
  and from GloVe and word2vec). The numbers are kept in the data folder next to the sketch, so the sketch needs no
  model while it runs. The first time you play they are downloaded once. After that the game works offline.
- The sketch does only plain Python: the dot products, the sorting and the scoring. closeness() in meaning.py
  multiplies two vectors in pairs and adds up, the same sum as the neuron's in Lemon or orange. The result is the
  closeness: how alike two words are in meaning, from 0 to 1.
- averages() gives each word its average closeness to the other three words: three dot products, added up and
  divided by 3. The word with the lowest average is the machine's pick. The bars on the screen draw exactly these
  numbers.
- The puzzles are in data/odd_rounds.json. A "clear" puzzle has one right answer. A "two-meaning" puzzle has a word
  that means two things, such as bat, so a person and the machine can fairly disagree.
- The game keeps its state in a few module variables: the four words, the picks, the score, the streak, and the
  numbers it drew (shown_averages). draw() paints that state. choose() and next_round() change it.

Make it yours:
- Add your own puzzles to data/odd_rounds.json. Use words from data/words.txt, because only those have numbers.
- Change ACCENT to another colour, such as (30, 120, 90), to change the look.
- Make the bars show closeness from 0.2 to 0.6 instead of 0 to 1: change BAR_LOW and BAR_HIGH.
- Move the Next button: change NEXT_BUTTON. Or make the cards bigger or smaller with CARD_W and CARD_H.
"""
import json
import os

import funground as f
from meaning import Meanings

W, H = 900, 600                            # the canvas
BACKGROUND = (247, 244, 236)               # light paper
INK = (38, 40, 52)                         # dark ink for text and outlines
SOFT = (120, 120, 130)                     # grey for small notes
CARD_FILL = (255, 255, 255)                # the colour of a card
ACCENT = (196, 82, 36)                     # the one accent colour: the machine's pick
BAR_LOW, BAR_HIGH = 0.0, 1.0               # a bar is empty at BAR_LOW and full at BAR_HIGH (closeness)
CARD_W, CARD_H, CARD_GAP = 190, 110, 20    # the four cards
CARD_X, CARD_Y = 40, 96                    # the top-left corner of the first card
NEXT_BUTTON = (700, 536, 160, 40)          # the Next button: x, y, width, height
SOURCE = ("Finding the odd one out is an old puzzle. Here a machine plays it too, "
          "and you can see the numbers it used.")

HERE = os.path.dirname(os.path.abspath(__file__))
meanings = None                            # the word vectors and the closeness sum (made in setup())
rounds = []                                # every puzzle, from odd_rounds.json
deck = []                                  # the puzzles in the order of this play-through
position = 0                               # which puzzle of the deck is on the table
words = []                                 # the four words on the cards
puzzle = {}                                # the whole puzzle: kind, words, and "odd" or "why"
learner_pick = None                        # the card (0 to 3) you chose, or None while you decide
machine_pick = None                        # the card (0 to 3) the machine chose, known after your pick
shown_averages = []                        # the four averages that were drawn as bars
score = 0                                  # points: your pick matched the machine's
streak = 0                                 # matches in a row
best_streak = 0                            # the longest streak so far
rounds_played = 0                          # puzzles you have answered


def load_rounds():
    """Read the puzzles from data/odd_rounds.json, next to this file."""
    with open(os.path.join(HERE, "data/odd_rounds.json"), encoding="utf-8") as file:
        return json.load(file)


def shuffled(items):
    """A shuffled copy of a list (swap each place with an earlier one), using f.random, so it has no fixed seed."""
    items = list(items)
    for i in range(len(items) - 1, 0, -1):
        j = int(f.random(i + 1))
        items[i], items[j] = items[j], items[i]
    return items


def averages(four_words):
    """For each word, its average closeness to the other three: three dot products added up, then divided by 3."""
    result = []
    for i, word in enumerate(four_words):
        others = [w for j, w in enumerate(four_words) if j != i]
        result.append(sum(meanings.closeness(word, other) for other in others) / len(others))
    return result


def lowest(numbers):
    """The place of the smallest number (the first one, if two are equal)."""
    return min(range(len(numbers)), key=lambda i: numbers[i])


def show_puzzle():
    """Put the puzzle at the current place in the deck on the table."""
    global puzzle, words, learner_pick, machine_pick, shown_averages
    puzzle = deck[position]
    words = shuffled(puzzle["words"])     # shuffled: the file lists the odd word last
    learner_pick = None
    machine_pick = None
    shown_averages = []


def next_round():
    """The next puzzle. After the last one, shuffle and start again."""
    global position, deck
    position += 1
    if position >= len(deck):
        deck = shuffled(rounds)
        position = 0
    show_puzzle()


def choose(card):
    """You pick a card. The machine then shows its averages and its own pick, and the score is worked out."""
    global learner_pick, machine_pick, shown_averages, score, streak, best_streak, rounds_played
    if learner_pick is not None:
        return
    learner_pick = card
    shown_averages = averages(words)
    machine_pick = lowest(shown_averages)
    rounds_played += 1
    if learner_pick == machine_pick:
        score += 1
        streak += 1
        best_streak = max(best_streak, streak)
    else:
        streak = 0


def card_rect(i):
    """x, y, width and height of card number i (0 to 3)."""
    return CARD_X + i * (CARD_W + CARD_GAP), CARD_Y, CARD_W, CARD_H


def inside(rect):
    """Is the mouse inside this rectangle (x, y, width, height)?"""
    x, y, w, h = rect
    return x <= f.mouse_x <= x + w and y <= f.mouse_y <= y + h


def setup():
    global meanings, rounds, deck, position
    f.size(W, H)
    meanings = Meanings()
    rounds = load_rounds()
    deck = shuffled(rounds)
    position = 0
    show_puzzle()


def key_pressed():
    key = f.key.lower() if isinstance(f.key, str) else f.key
    if learner_pick is None:
        if key in ("1", "2", "3", "4"):
            choose(int(key) - 1)
    elif key in (" ", "space", "enter"):
        next_round()


def mouse_clicked():
    if learner_pick is None:
        for i in range(4):
            if inside(card_rect(i)):
                choose(i)
    elif inside(NEXT_BUTTON):
        next_round()


def machine_line():
    """The line after a round: what the puzzle's own answer is, or why the machine may differ."""
    pick = words[machine_pick]
    if puzzle["kind"] == "two-meaning":
        word, meaning = [part.strip() for part in puzzle["why"].split(":", 1)]
        return (f"{word} has two meanings ({meaning}). "
                f"It is close to both groups, so the machine left out {pick}.")
    answer = puzzle["odd"]
    verdict = "agreed with" if pick == answer else "did not agree with"
    return f"The machine {verdict} the puzzle. The puzzle's answer is {answer}."


def result_line():
    """The line after a round: did you and the machine pick the same word?"""
    you, machine = words[learner_pick], words[machine_pick]
    if learner_pick == machine_pick:
        return f"You and the machine both picked {you}. One point for you."
    return f"You picked {you}. The machine picked {machine}. No point this time."


def draw_header():
    f.fill(INK)
    f.text_align("left", "top")
    f.text_size(30)
    f.text("Odd one out", 40, 18)
    f.text_size(16)
    f.text_align("right", "top")
    f.text(f"Score {score}    Streak {streak}    Best streak {best_streak}", W - 40, 20)
    f.fill(SOFT)
    f.text_size(13)
    f.text(f"Puzzle {position + 1} of {len(deck)}", W - 40, 44)
    f.fill(INK)
    f.text_align("left", "top")
    f.text_size(18)
    if learner_pick is None:
        f.text("Which word does not belong with the other three? Click a card, or press 1 to 4.", 40, 62)
    else:
        f.text("The machine has played too. Its numbers are below.", 40, 62)


def card_tag(i):
    """The words written on a card once the machine has played: whose pick it is."""
    tags = []
    if i == learner_pick:
        tags.append("your pick")
    if i == machine_pick:
        tags.append("machine's pick")
    return "both picks" if len(tags) == 2 else " ".join(tags)


def draw_cards():
    for i, word in enumerate(words):
        x, y, w, h = card_rect(i)
        marked = i in (learner_pick, machine_pick)
        hover = learner_pick is None and inside((x, y, w, h))
        f.fill(CARD_FILL)
        f.stroke(ACCENT if i == machine_pick else INK)
        f.stroke_width(4 if marked else (3 if hover else 1))
        f.rect(x, y, w, h, 10)
        f.no_stroke()
        f.fill(SOFT)
        f.text_size(13)
        f.text_align("left", "top")
        f.text(str(i + 1), x + 10, y + 8)
        f.fill(INK)
        f.text_size(32)
        f.text_align("center", "center")
        f.text(word, x + w / 2, y + h / 2 - 4)
        if marked:
            f.fill(ACCENT if i == machine_pick else INK)
            f.text_size(13)
            f.text_align("center", "bottom")
            f.text(card_tag(i), x + w / 2, y + h - 8)


def bar_width(value, full):
    """How long a bar of this closeness is, from BAR_LOW (empty) to BAR_HIGH (full)."""
    return full * f.constrain((value - BAR_LOW) / (BAR_HIGH - BAR_LOW), 0, 1)


def draw_bars():
    f.fill(INK)
    f.text_size(14)
    f.text_align("left", "top")
    f.text_box("Closeness (how alike two words are in meaning, from 0 to 1). Each bar is one word's average "
               "closeness to the other three words. The shortest bar is the word that fits worst.",
               40, 232, 820, 40)
    for i, word in enumerate(words):
        y = 286 + i * 38
        f.fill(INK)
        f.text_size(18)
        f.text_align("left", "center")
        f.text(f"{i + 1}  {word}", 40, y + 14)
        f.fill(230, 226, 216)
        f.no_stroke()
        f.rect(190, y, 320, 28, 4)
        f.fill(ACCENT if i == machine_pick else INK)
        f.rect(190, y, bar_width(shown_averages[i], 320) + 0.001, 28, 4)
        f.fill(INK)
        f.text(f"{shown_averages[i]:.2f}", 522, y + 14)
        f.text_size(16)
        f.fill(ACCENT if i == machine_pick else INK)
        f.text(card_tag(i), 600, y + 14)


def draw_result():
    f.fill(INK)
    f.text_size(18)
    f.text_align("left", "top")
    f.text(result_line(), 40, 448)
    f.text_size(16)
    f.text_box(machine_line(), 40, 478, 640, 50)


def draw_footer():
    if learner_pick is not None:
        x, y, w, h = NEXT_BUTTON
        f.fill(ACCENT if inside(NEXT_BUTTON) else INK)
        f.no_stroke()
        f.rect(x, y, w, h, 8)
        f.fill(255)
        f.text_size(18)
        f.text_align("center", "center")
        f.text("Next", x + w / 2, y + h / 2)
        f.fill(SOFT)
        f.text_size(13)
        f.text_align("right", "center")
        f.text("or press Space or Enter", x - 10, y + h / 2)
    f.fill(SOFT)
    f.text_size(13)
    f.text_align("left", "bottom")
    f.text(SOURCE, 40, H - 10)


def draw():
    f.background(BACKGROUND)
    f.no_stroke()
    draw_header()
    draw_cards()
    if learner_pick is not None:
        draw_bars()
        draw_result()
    draw_footer()


f.run()
