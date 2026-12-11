"""Meaning dials

A word appears, such as "kettle". Where does it sit on the chart? Left to right goes from cold to hot, bottom to top
from safe to dangerous. Move your marker and place it: with the mouse (click), the arrow keys (Space or Enter to
place), or the two knobs and the button of an Arduino Uno. Then the machine places the same word. An arrow goes from
the machine's place to yours, and the number on it is how far apart they are. Nearer is better. The words already
played stay on the chart: the machine's grey dot, your dot in your colour, and the arrow between them. A round is 10
words; your score is the total distance, so a low score is a good one.
Two players: press 2 before a round starts (or set PLAYERS = 2). Each player places the word in turn, then the
machine shows its place, and at the end of the round you compare your totals.
The word numbers are from ConceptNet Numberbatch 19.08, by Luminoso Technologies, Inc. (CC BY-SA 4.0); they are
downloaded once, then kept in data/.

How it works:
- A model made the word vectors ahead of time. A vector is a long list of numbers that stands for one word. This
  sketch uses ConceptNet Numberbatch (word vectors built from ConceptNet, a network of everyday facts about words,
  and from GloVe and word2vec). The numbers are kept in the data folder next to the sketch, so the sketch needs no
  model while it runs. The first time you play they are downloaded once. After that the game works offline.
- A scale has two ends, each a few words: cold, cool, chilly at one end, hot, warm, heat at the other. Each word's
  vector is scaled to length 1 and the vectors of each end are averaged. The scale is the direction from the cold
  end to the hot end.
- A word's place on a scale is the dot product of its vector with that direction: multiply in pairs and add up, the
  same sum as the neuron's in Lemon or orange. Then the places of all the words in the game are stretched to fill 0
  to 100. places() does this, in plain Python.
- The machine only knows how words are used in writing. Its places are its opinion, not facts about the world.
- The words come from data/dial_words.json: each scale was checked with 20 words, and only the words the machine put
  in a sensible order are dealt. A word from the danger list was never checked on the temperature scale, so its
  place there is the machine's untested guess.
- With an Arduino Uno and pyserial, the knobs on A0 and A1 move the marker and the button on pin 2 places it.
  Without them, the game plays with the mouse and the keys.

Make it yours:
- Change X_SCALE and Y_SCALE to "speed", "hardness" or "loudness".
- Add a scale of your own to SCALES, such as "slow to fast" or "quiet to loud", with end words from data/words.txt.
  A scale that was not tested has no word list in data/dial_words.json, so put words to place in EXTRA_WORDS.
- Change WORDS_A_ROUND from 10 to 5 for a short round.
- With a board: set PORT to your Uno's port (desktop) and turn the knobs on A0 and A1; the button on pin 2 places.
"""
import json
import math
import os

import funground as f
from meaning import Meanings

try:
    import serial                          # pyserial on the desktop; Web Serial in Play
except ImportError:
    serial = None

X_SCALE = "temperature"                    # the scale from left to right
Y_SCALE = "danger"                         # the scale from bottom to top
PLAYERS = 1                                # 1 or 2 (press 2 before a round to change it)
WORDS_A_ROUND = 10
EXTRA_WORDS = []                           # more words to place, from words.txt
PORT = "COM4"                              # desktop only: in Play you choose the board in the browser

# The scales: the end words at each end, and the labels drawn on the chart. Danger, speed, temperature, hardness and
# loudness were checked and work. Size and weight failed: text rarely says how big or heavy a thing is.
SCALES = {
    "danger": {"low": ["safe", "harmless", "gentle", "calm"], "high": ["dangerous", "deadly", "fierce"],
               "labels": ("safe", "dangerous")},
    "speed": {"low": ["slow", "lazy", "crawl", "steady"], "high": ["fast", "quick", "rapid", "hurry"],
              "labels": ("slow", "fast")},
    "temperature": {"low": ["cold", "cool", "chilly"], "high": ["hot", "warm", "heat"],
                    "labels": ("cold", "hot")},
    "loudness": {"low": ["quiet", "silent", "whisper"], "high": ["loud", "noisy", "roar", "shout"],
                 "labels": ("quiet", "loud")},
    "hardness": {"low": ["soft", "squishy", "fluffy", "tender"], "high": ["hard", "solid", "firm", "strong"],
                 "labels": ("soft", "hard")},
}

W, H = 900, 640                            # the canvas
BACKGROUND = (247, 244, 236)               # light paper
INK = (38, 40, 52)                         # dark ink for text and outlines
SOFT = (120, 120, 130)                     # grey for small notes
ACCENT = (196, 82, 36)                     # the machine's marker
ARROW = (150, 150, 158)                    # grey arrows, from the machine's place to a player's
OLD_ARROW = (196, 194, 190)                # the lighter grey of the words already played
PLAYER_COLOURS = [(40, 110, 170), (120, 60, 150)]
CHART_X, CHART_Y, CHART_SIZE = 90, 112, 440    # the square chart: left, top, side in pixels
NEXT_BUTTON = (600, 540, 160, 40)          # x, y, width, height
NUDGE = 1.0                                # how far an arrow key moves the marker each frame (chart units)
EASE = 0.2                                 # knobs: how far the marker moves towards the knob each frame
LIFTED = 10                                # knobs: a reading below this is a slider no one is touching
SOURCE = ("Dial games are an old party idea. Placing words on a line between two ends comes from research on word "
          "vectors (Grand and others, 2022).")

HERE = os.path.dirname(os.path.abspath(__file__))
meanings = None
pool = []                                  # the words that can be dealt
place_x, place_y = {}, {}                  # the machine's place of every pool word on each scale, 0 to 100
deck = []                                  # this round's words
turn = 0                                   # which word of the round is on the table
word = ""
phase = "place"                            # "place" (players move and place), "shown" (the machine's too), "done"
player = 0                                 # whose go it is (0 or 1)
marker = [50.0, 50.0]                      # the marker being moved, in chart units (0 to 100 each way)
placed = []                                # [(x, y)] for each player who has placed this word
answers = {}                               # this round's words already placed: word -> each player's (x, y)
totals = []                                # each player's total distance this round
first_word = True                          # the line about the machine's opinion is shown with the first word only

link = None                                # the board, if one is connected
heard = b""
started = 0
ready = False
waiting = False
asked_at = 0
pin_turn = 0
knobs = {"A0": 512, "A1": 512}
button_down = False


def unit_vector(w):
    """The word's vector scaled to length 1, as floats."""
    length = meanings.lengths[w]
    return [n / length for n in meanings.vectors[w]]


def mean(vectors):
    return [sum(column) / len(vectors) for column in zip(*vectors)]


def places(scale, words):
    """Each word's place on the scale: the dot product with the direction from the low end to the high end,
    stretched so the words fill 0 to 100."""
    low = mean([unit_vector(w) for w in SCALES[scale]["low"]])
    high = mean([unit_vector(w) for w in SCALES[scale]["high"]])
    direction = [h - l for h, l in zip(high, low)]
    raw = {w: sum(a * b for a, b in zip(unit_vector(w), direction)) for w in words}
    lo, hi = min(raw.values()), max(raw.values())
    return {w: 100 * (r - lo) / (hi - lo) for w, r in raw.items()}


def load_pool():
    """The words checked on the two scales (dial_words.json), and EXTRA_WORDS, each once."""
    with open(os.path.join(HERE, "data/dial_words.json"), encoding="utf-8") as file:
        checked = json.load(file)["numberbatch"]
    words = checked.get(X_SCALE, []) + checked.get(Y_SCALE, []) + EXTRA_WORDS
    return [w for i, w in enumerate(words) if w not in words[:i] and meanings.knows(w)]


def shuffled(items):
    items = list(items)
    for i in range(len(items) - 1, 0, -1):
        j = int(f.random(i + 1))
        items[i], items[j] = items[j], items[i]
    return items


def distance(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def machine_spot():
    return place_x[word], place_y[word]


def new_round():
    global deck, turn, totals, phase
    deck = shuffled(pool)[:WORDS_A_ROUND]
    answers.clear()
    turn = 0
    totals = [0.0] * PLAYERS
    phase = "place"
    show_word()


def show_word():
    global word, player, placed, phase
    word = deck[turn]
    player = 0
    placed = []
    marker[:] = [50.0, 50.0]
    phase = "place"


def place():
    """The player whose go it is places the marker. When every player has placed, the machine shows its place."""
    global player, phase
    if phase != "place":
        return
    placed.append((marker[0], marker[1]))
    if len(placed) < PLAYERS:
        player += 1
        marker[:] = [50.0, 50.0]           # the next player starts in the middle, not on the last player's spot
        return
    for p, spot in enumerate(placed):
        totals[p] += distance(spot, machine_spot())
    answers[word] = list(placed)
    phase = "shown"


def next_word():
    global turn, phase, first_word
    first_word = False
    if phase == "done":
        new_round()
    elif turn + 1 < len(deck):
        turn += 1
        show_word()
    else:
        phase = "done"


def go_on():
    """Space, Enter, a click on Next or the board's button: place, then the next word."""
    if phase == "place":
        place()
    else:
        next_word()


# ---------------------------------------------------------------- the board (as play/lemon_knobs)

def listen():
    """Take every whole line the Uno has sent since the last frame."""
    global heard, ready, waiting, button_down
    heard += link.read(link.in_waiting)
    *lines, heard = heard.split(b"\n")
    for line in lines:
        words = line.decode(errors="replace").split()
        if words[:1] == ["READY"]:
            ready = True
        elif len(words) == 2 and words[0] in knobs:
            reading = int(words[1])
            if reading >= LIFTED:
                knobs[words[0]] = reading
            waiting = False
        elif len(words) == 2 and words[0] == "WIRE":
            if words[1] == "1" and not button_down:
                go_on()                    # once for each press, when it goes down
            button_down = words[1] == "1"
    if f.millis() - started > 3000:        # a board that does not restart never says READY
        ready = True


def ask():
    """One question at a time, the two knobs in turn."""
    global waiting, asked_at, pin_turn
    if ready and (not waiting or f.millis() - asked_at > 500):
        link.write(b"READ " + ("A0", "A1")[pin_turn].encode() + b"\n")
        pin_turn = 1 - pin_turn
        waiting = True
        asked_at = f.millis()


def open_board():
    if serial is None:
        return None
    try:
        return serial.Serial(PORT, 115200, timeout=0)
    except Exception:                      # no board on PORT, or no permission: play with the mouse and keys
        return None


# ---------------------------------------------------------------- setup and input

def setup():
    global meanings, pool, place_x, place_y, link, started
    f.size(W, H)
    meanings = Meanings()
    pool = load_pool()
    place_x = places(X_SCALE, pool)
    place_y = places(Y_SCALE, pool)
    link = open_board()
    started = f.millis()
    new_round()


def chart_x(value):
    return CHART_X + value / 100 * CHART_SIZE


def chart_y(value):
    return CHART_Y + CHART_SIZE - value / 100 * CHART_SIZE


def on_chart():
    return (CHART_X <= f.mouse_x <= CHART_X + CHART_SIZE and CHART_Y <= f.mouse_y <= CHART_Y + CHART_SIZE)


def key_pressed():
    global PLAYERS, totals
    key = f.key.lower() if isinstance(f.key, str) else f.key
    if key in (" ", "space", "enter"):
        go_on()
    elif key in ("1", "2") and turn == 0 and phase == "place" and not placed:
        PLAYERS = int(key)
        totals = [0.0] * PLAYERS


def mouse_clicked():
    x, y, w, h = NEXT_BUTTON
    if phase == "place" and on_chart() and link is None:
        place()
    elif phase != "place" and x <= f.mouse_x <= x + w and y <= f.mouse_y <= y + h:
        next_word()


def move_marker():
    """The knobs, the arrow keys, or the mouse over the chart move the marker."""
    if link:
        listen()
        ask()
        for i, pin in enumerate(("A0", "A1")):
            target = knobs[pin] / 1023 * 100
            marker[i] += (target - marker[i]) * EASE
        return
    if f.key_down("left"):
        marker[0] -= NUDGE
    if f.key_down("right"):
        marker[0] += NUDGE
    if f.key_down("down"):
        marker[1] -= NUDGE
    if f.key_down("up"):
        marker[1] += NUDGE
    if on_chart() and (f.mouse_x != f.pmouse_x or f.mouse_y != f.pmouse_y):
        marker[0] = (f.mouse_x - CHART_X) / CHART_SIZE * 100
        marker[1] = (CHART_Y + CHART_SIZE - f.mouse_y) / CHART_SIZE * 100
    marker[0] = f.constrain(marker[0], 0, 100)
    marker[1] = f.constrain(marker[1], 0, 100)


# ---------------------------------------------------------------- drawing

def draw_chart():
    f.stroke(INK)
    f.stroke_width(1)
    f.fill(255)
    f.rect(CHART_X, CHART_Y, CHART_SIZE, CHART_SIZE)
    f.stroke(225, 220, 208)
    for k in range(1, 4):
        f.line(chart_x(k * 25), CHART_Y, chart_x(k * 25), CHART_Y + CHART_SIZE)
        f.line(CHART_X, chart_y(k * 25), CHART_X + CHART_SIZE, chart_y(k * 25))
    f.no_stroke()
    f.fill(INK)
    f.text_size(15)
    low, high = SCALES[X_SCALE]["labels"]
    f.text_align("left", "top")
    f.text(low, CHART_X, CHART_Y + CHART_SIZE + 8)
    f.text_align("right", "top")
    f.text(high + " →", CHART_X + CHART_SIZE, CHART_Y + CHART_SIZE + 8)
    low, high = SCALES[Y_SCALE]["labels"]
    f.text_align("right", "bottom")
    f.text(low, CHART_X - 8, CHART_Y + CHART_SIZE)
    f.text_align("right", "top")
    f.text("↑ " + high, CHART_X - 8, CHART_Y)


def draw_arrow(start, end, colour, weight, gap):
    """An arrow in chart units from start to end, its head stopping gap pixels short of end (outside a marker there)."""
    x1, y1, x2, y2 = chart_x(start[0]), chart_y(start[1]), chart_x(end[0]), chart_y(end[1])
    length = math.hypot(x2 - x1, y2 - y1)
    if length <= gap + 4:                  # the two places almost meet: no room for an arrow
        return
    angle = math.atan2(y2 - y1, x2 - x1)
    tip_x, tip_y = x2 - gap * math.cos(angle), y2 - gap * math.sin(angle)
    head = 4 + 2 * weight
    f.stroke(colour)
    f.stroke_width(weight)
    f.line(x1, y1, tip_x, tip_y)
    for side in (-0.45, 0.45):             # the two strokes of the head, about 25 degrees either side
        f.line(tip_x, tip_y, tip_x - head * math.cos(angle + side), tip_y - head * math.sin(angle + side))


def draw_earlier_words():
    """This round's earlier words, to place the next one against: the machine's place, small and grey, with the word;
    each player's place as a dot in their colour, ringed in white; a light grey arrow from the machine's place to
    each player's, so the arrow never hides whose dot it is."""
    for w in deck[:turn]:
        spot = (place_x[w], place_y[w])
        for p, mine in enumerate(answers.get(w, [])):
            draw_arrow(spot, mine, OLD_ARROW, 1.5, 6)
            f.stroke(255)
            f.stroke_width(2)
            f.fill(PLAYER_COLOURS[p])
            f.circle(chart_x(mine[0]), chart_y(mine[1]), 11)
        x, y = chart_x(spot[0]), chart_y(spot[1])
        f.no_stroke()
        f.fill(SOFT)
        f.circle(x, y, 6)
        f.text_size(12)
        f.text_align("center", "bottom")
        f.text(w, x, y - 5)


def draw_marker(spot, colour, size):
    f.stroke(colour)
    f.stroke_width(3)
    f.no_fill()
    f.circle(chart_x(spot[0]), chart_y(spot[1]), size)
    f.line(chart_x(spot[0]) - size / 2 - 4, chart_y(spot[1]), chart_x(spot[0]) + size / 2 + 4, chart_y(spot[1]))
    f.line(chart_x(spot[0]), chart_y(spot[1]) - size / 2 - 4, chart_x(spot[0]), chart_y(spot[1]) + size / 2 + 4)


def draw_markers():
    if phase == "place":
        draw_marker(marker, PLAYER_COLOURS[player], 18)
        return
    spot = machine_spot()
    for p, mine in enumerate(placed):
        draw_arrow(spot, mine, ARROW, 2, 13)    # grey, from the machine's place to the player's marker
        f.no_stroke()
        f.fill(PLAYER_COLOURS[p])
        f.text_size(14)
        f.text_align("center", "center")
        f.text(f"{distance(mine, spot):.0f}", (chart_x(mine[0]) + chart_x(spot[0])) / 2 + 12,
               (chart_y(mine[1]) + chart_y(spot[1])) / 2 - 10)
        draw_marker(mine, PLAYER_COLOURS[p], 18)
    f.no_stroke()
    f.fill(ACCENT)
    f.circle(chart_x(spot[0]), chart_y(spot[1]), 16)


def who(p):
    return "You" if PLAYERS == 1 else f"Player {p + 1}"


def draw_panel():
    x = 590
    f.no_stroke()
    f.fill(INK)
    f.text_align("left", "top")
    f.text_size(14)
    f.fill(SOFT)
    f.text(f"Word {turn + 1} of {len(deck)}", x, 100)
    f.fill(INK)
    f.text_size(40)
    f.text(word, x, 122)
    f.text_size(16)
    if phase == "place":
        f.fill(PLAYER_COLOURS[player])
        f.text(f"{who(player)}: where does it go?", x, 182)
        f.fill(INK)
        how = ("Turn the knobs, press the button." if link else
               "Click on the chart, or use the arrow keys and press Space.")
        f.text_box(how, x, 208, 280, 50)
        if turn == 0 and not placed:
            f.fill(SOFT)
            f.text_size(13)
            f.text(f"Players: {PLAYERS} (press 1 or 2 to change)", x, 262)
        return
    spot = machine_spot()
    f.fill(ACCENT)
    f.text(f"The machine: {SCALES[X_SCALE]['labels'][1]} {spot[0]:.0f}, {SCALES[Y_SCALE]['labels'][1]} {spot[1]:.0f}",
           x, 182)
    for p, mine in enumerate(placed):
        f.fill(PLAYER_COLOURS[p])
        f.text(f"{who(p)}: {mine[0]:.0f}, {mine[1]:.0f}. Distance {distance(mine, spot):.0f}", x, 208 + p * 24)
    f.fill(INK)
    f.text_size(15)
    f.text_box("Total distance this round (lower is better):", x, 270, 290, 40)
    for p in range(PLAYERS):
        f.fill(PLAYER_COLOURS[p])
        f.text(f"{who(p)}: {totals[p]:.0f}", x, 314 + p * 22)
    if phase == "done":
        f.fill(INK)
        f.text_size(17)
        f.text_box(end_line(), x, 370, 290, 90)


def end_line():
    """What the round's end says."""
    average = [t / len(deck) for t in totals]
    if PLAYERS == 1:
        return f"Round over. On average you were {average[0]:.0f} from the machine. Press Space for a new round."
    if round(totals[0]) == round(totals[1]):
        return "Round over. A draw! Press Space for a new round."
    nearer = 0 if totals[0] < totals[1] else 1
    return f"Round over. Player {nearer + 1} was nearer to the machine. Press Space for a new round."


def draw_footer():
    if phase != "place":
        x, y, w, h = NEXT_BUTTON
        f.no_stroke()
        f.fill(INK)
        f.rect(x, y, w, h, 8)
        f.fill(255)
        f.text_size(18)
        f.text_align("center", "center")
        f.text("New round" if phase == "done" else "Next", x + w / 2, y + h / 2)
    f.fill(SOFT)
    f.text_size(13)
    f.text_align("left", "top")
    f.text_box(SOURCE, 40, H - 40, 820, 36)


def draw():
    move_marker()
    f.background(BACKGROUND)
    f.no_stroke()
    f.fill(INK)
    f.text_align("left", "top")
    f.text_size(30)
    f.text("Meaning dials", 40, 18)
    f.text_size(15)
    if first_word:
        f.text_box("The machine's places are its opinion, learnt from how words are used in writing. "
                   "They are not facts about the world.", 40, 56, 820, 40)
    elif link is None:
        f.fill(SOFT)
        f.text("No board: the mouse or the arrow keys move your marker.", 40, 60)
    elif not ready:
        f.text("Waiting for the Uno...", 40, 60)
    draw_chart()
    draw_earlier_words()
    draw_markers()
    draw_panel()
    draw_footer()


f.run(fps=30)
