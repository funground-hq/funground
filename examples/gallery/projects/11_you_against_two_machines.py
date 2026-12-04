"""Lemon or orange? You against two machines

A mystery fruit appears as a plain round blob. You see its size and its colour, and nothing else. Is it a
lemon or an orange? You answer, and two machines answer at the same moment. Then the fruit is shown, and all
three get a point or not. There are three sets of ten fruits. Both machines start by tossing a coin, because
they know nothing. Watch their scores from set 1 to set 3.

Keys: L or the left arrow for lemon, O or the right arrow for orange, the space bar for the next fruit. The
buttons on the screen do the same with a click or a tap.

How it works:
- You and the machines get the same two numbers: the size in centimetres, and a colour score from 0 (pure yellow) to
  10 (deep orange). Nobody sees the shape or the skin. That keeps the game fair. new_fruit() makes each fruit. It
  picks one of the twenty fruits of BASKET and moves its size and its colour a little, by JITTER. So some lemons are
  big and some oranges are pale, and nobody can get every fruit right.
- The memory machine keeps every fruit it has been shown, in the list stored. memory_says() finds the NEAREST (3)
  stored fruits closest to the mystery fruit and takes a vote. There is no training. The chart in the middle is its
  memory, and it fills up as you play.
- The neuron machine keeps no fruit. It keeps three numbers, the knobs: a weight for size, a weight for colour and a
  cutoff. confidence() multiplies, adds, and squeezes the result into a number from 0 to 1: how sure the neuron is
  that the fruit is an orange. Above a half it says orange. On the chart on the right, the three knobs make one
  straight line, with orange on one side and lemon on the other. The neuron measures size and colour from the middle
  of the chart (MIDDLE is 5), so a fruit can count as "smaller than the middle" or "paler than the middle". Change
  MIDDLE to 0 to see why: the neuron then gets stuck, and stays at about half right. The faded fruits on the
  neuron's chart are for your eyes only. The neuron does not keep them.
- neuron_learns() runs after every fruit. The miss is the confidence minus the right answer, and the error is the
  miss times itself. The function finds the slope of the error for each knob, by nudging the knob by TINY, and moves
  each knob by STEP_SIZE times its slope, downhill. A big miss turns the knobs a lot. A small miss hardly turns
  them.
- The game moves in steps after your answer. since() gives the milliseconds since you answered: the fruit is shown
  at once, the memory machine's answer after SHOW_MEMORY, and the neuron's after SHOW_NEURON. bank() adds each point
  to the score at that moment. choose() and go_on() are the only two things a player can do. The keys and the
  buttons call them. A push button on a board could call them too.
- WIDE chooses the layout. True (the start) is wide, for a computer. False is tall and narrow, for a phone held
  upright: try it on a computer to see the same game in a narrow window. Every position is in the two blocks under
  WIDE, so the drawing code is the same for both.

Make it yours:
- Change JITTER from 1.1 to 0.5 for an easy game, or to 1.8 for a hard one. Watch what a hard game does to
  each machine.
- Change NEAREST from 3 to 1, then to 7. Which memory machine scores best in set 1? In set 3?
- Change STEP_SIZE from 0.5 to 0.05, then to 5. Too small and the neuron learns slowly. Too big and its line
  jumps about.
- Change PER_SET from 10 to 5 to see the first few fruits more closely. That is when the machines learn most.
- Add a fourth player: a machine that always says "orange". What does it score? It is the score to beat.
"""
import math

import funground as f

WIDE = True                                # True: a wide layout for a computer; False: a tall one for a phone
SETS = 3                                   # a game is this many sets
PER_SET = 10                               # and each set is this many fruits
JITTER = 1.1                               # how far a new fruit strays from a basket fruit
NEAREST = 3                                # the memory machine asks this many stored fruits
STEP_SIZE = 0.5                            # how far the neuron's knobs move on each step downhill
TINY = 0.0001                              # the small nudge that finds a slope
MIDDLE = 5                                 # the neuron measures size and colour from here
SHOW_MEMORY = 600                          # milliseconds after your answer: the memory machine's answer
SHOW_NEURON = 1200                         # then the neuron's answer, and its line starts to move
SHOW_DONE = 1900                           # the line has stopped: the next fruit can come

# The basket of the "Lemon or orange?" lessons. Each fruit is (size in cm, colour score, answer).
# Answer 0 means lemon, answer 1 means orange.
BASKET = [
    (2.5, 2.0, 0), (3.0, 3.5, 0), (3.5, 1.5, 0), (4.0, 3.0, 0), (4.5, 2.5, 0),
    (5.0, 4.0, 0), (6.0, 1.5, 0), (6.5, 3.0, 0), (3.0, 5.5, 0), (7.0, 2.0, 0),
    (6.0, 7.0, 1), (7.0, 8.0, 1), (7.5, 6.5, 1), (8.0, 7.5, 1), (8.5, 9.0, 1),
    (6.5, 8.5, 1), (9.0, 6.0, 1), (5.0, 8.5, 1), (8.5, 4.5, 1), (7.0, 6.0, 1),
]
NAMES = ["lemon", "orange"]
PLAYERS = ["you", "memory", "neuron"]
LABELS = {"you": "You", "memory": "Memory machine", "neuron": "Neuron machine"}

LEMON, LEMON_EDGE = (235, 203, 59), (140, 116, 16)
ORANGE, ORANGE_EDGE = (224, 123, 42), (138, 67, 16)
INK = (40, 50, 70)
SOFT = (110, 120, 135)
PAPER = (250, 247, 238)
CARD = (255, 255, 255)
TEAL = (20, 130, 130)
RIGHT, WRONG = (30, 130, 80), (190, 60, 50)

if WIDE:                                   # the fruit and the scores on the left, the two machines beside them
    W, H = 1000, 640
    FRUIT_BOX = (24, 64, 280, 316)         # x, y, width, height
    BLOB = (164, 168)                      # the middle of the mystery fruit
    NUMBERS = (40, 246, 288)               # its size from the left x, its colour up to the right x, at y
    PROMPT_Y, MESSAGE_Y = 284, 276         # "Lemon or orange?", then "It was a lemon." and your verdict under it
    BUTTON_LEMON = (40, 322, 120, 44)
    BUTTON_ORANGE = (168, 322, 120, 44)
    BUTTON_NEXT = (40, 322, 248, 44)
    SCORE_BOX = (24, 396, 280, 224)
    SCORE_ROW = 48                         # the gap between the rows of the score table
    MEMORY_X, NEURON_X = 328, 664          # the left edge of each machine's column
    COLUMN_W = 312
    TITLE_Y, ABOUT_Y = 64, 91              # a machine's name, and what it keeps
    PLOT = 264                             # each chart is a square this wide
    PLOT_LEFT, PLOT_TOP = 40, 118          # where the square sits in its column
    FOOTER_Y = H - 34                      # stored fruits, and the knobs
    SHADE = (316, 56, 664, 572)            # what the game-over card covers
    OVER_BOX = (368, 150, 560, 330)
    OVER_INSET = 90
else:                                      # the fruit on top, the two machines side by side, the scores at the foot
    W, H = 440, 858
    FRUIT_BOX = (12, 50, 416, 214)
    BLOB = (88, 164)
    NUMBERS = (168, 92, 412)
    PROMPT_Y, MESSAGE_Y = 130, 122
    BUTTON_LEMON = (168, 196, 118, 52)
    BUTTON_ORANGE = (294, 196, 118, 52)
    BUTTON_NEXT = (168, 196, 244, 52)
    SCORE_BOX = (12, 706, 416, 140)
    SCORE_ROW = 32
    MEMORY_X, NEURON_X = 12, 232
    COLUMN_W = 196
    TITLE_Y, ABOUT_Y = 278, 302
    PLOT = 162
    PLOT_LEFT, PLOT_TOP = 32, 346
    FOOTER_Y = 662
    SHADE = (0, 270, W, 428)
    OVER_BOX = (24, 296, 392, 340)
    OVER_INSET = 32

stored = []                                # the memory machine: every fruit it has been shown
knobs = [0.0, 0.0, 0.0]                    # the neuron machine: weight for size, weight for colour, cutoff
old_knobs = [0.0, 0.0, 0.0]                # the knobs before the last fruit, to draw the line moving
scores = {}                                # for each player, the points in each set
fruit = None                               # the mystery fruit: (size, colour, answer)
said = {}                                  # what each player says about this fruit: 0 or 1
neighbours = []                            # the stored fruits the memory machine asked
reasons = {}                               # a sentence from each machine about its answer
banked = set()                             # the players whose point for this fruit is already counted
answered_at = None                         # when you answered, in milliseconds, or None before you do
count = 0                                  # how many fruits are finished
state = "play"                             # play or over


# ---- the fruit


def new_fruit():
    """A fruit near one of the basket fruits: the same kind, with the size and colour moved a little."""
    size, colour, answer = f.random_choice(BASKET)
    size = f.constrain(f.random_gaussian(size, JITTER), 1, 9.8)
    colour = f.constrain(f.random_gaussian(colour, JITTER), 0.2, 9.8)
    return (round(size, 1), round(colour, 1), answer)


# ---- the memory machine


def memory_says(size, colour):
    """Ask the nearest stored fruits and take a vote. Gives the answer, the fruits asked, and the reason."""
    if not stored:
        return f.random_choice([0, 1]), [], "It has stored no fruit yet, so it tossed a coin."
    by_distance = sorted(stored, key=lambda other: math.dist((size, colour), other[:2]))
    if len(stored) < NEAREST:
        nearest = by_distance[:1]
        return nearest[0][2], nearest, "It has stored too few fruits for a vote, so it copied the nearest one."
    nearest = by_distance[:NEAREST]
    oranges = sum(other[2] for other in nearest)
    lemons = NEAREST - oranges
    answer = 1 if oranges > lemons else 0
    return answer, nearest, f"Its {NEAREST} nearest stored fruits: {lemons} lemon, {oranges} orange."


# ---- the neuron machine


def confidence(size, colour, w_size, w_colour, cutoff):
    """How sure the neuron is that this fruit is an orange: a number from 0 to 1."""
    score = w_size * (size - MIDDLE) + w_colour * (colour - MIDDLE)
    return 1 / (1 + math.exp(f.constrain(cutoff - score, -30, 30)))


def error(w_size, w_colour, cutoff):
    """How wrong the neuron is about the mystery fruit: the miss, times itself."""
    size, colour, answer = fruit
    miss = confidence(size, colour, w_size, w_colour, cutoff) - answer
    return miss * miss


def neuron_says(size, colour):
    """Above a half means orange. Gives the answer and the reason."""
    sure = confidence(size, colour, *knobs)
    if sure == 0.5:
        return f.random_choice([0, 1]), "It was exactly half sure, so it tossed a coin."
    answer = 1 if sure > 0.5 else 0
    percent = round((sure if answer == 1 else 1 - sure) * 100)
    return answer, f"It was {percent}% sure."


def neuron_learns():
    """One step downhill for the mystery fruit: find the slope for each knob, then move each knob."""
    global knobs, old_knobs
    w_size, w_colour, cutoff = knobs
    here = error(w_size, w_colour, cutoff)
    slope_size = (error(w_size + TINY, w_colour, cutoff) - here) / TINY
    slope_colour = (error(w_size, w_colour + TINY, cutoff) - here) / TINY
    slope_cutoff = (error(w_size, w_colour, cutoff + TINY) - here) / TINY
    old_knobs = knobs
    knobs = [w_size - STEP_SIZE * slope_size, w_colour - STEP_SIZE * slope_colour, cutoff - STEP_SIZE * slope_cutoff]
    return here


# ---- the game


def reset():
    """A fresh game: empty memory, knobs at zero, no points."""
    global stored, knobs, old_knobs, scores, count, state
    stored = []
    knobs = [0.0, 0.0, 0.0]
    old_knobs = [0.0, 0.0, 0.0]
    scores = {player: [0] * SETS for player in PLAYERS}
    count = 0
    state = "play"
    next_fruit()


def next_fruit():
    """Bring a new mystery fruit. Both machines decide now, before you answer, and keep it to themselves."""
    global fruit, neighbours, answered_at
    fruit = new_fruit()
    size, colour = fruit[:2]
    said.clear()
    banked.clear()
    said["memory"], neighbours, reasons["memory"] = memory_says(size, colour)
    said["neuron"], reasons["neuron"] = neuron_says(size, colour)
    answered_at = None


def choose(kind):
    """Your answer: 0 for lemon, 1 for orange. The fruit is then shown, and the neuron learns from it."""
    global answered_at
    if state != "play" or answered_at is not None:
        return
    said["you"] = kind
    answered_at = f.millis()
    how_wrong = neuron_learns()
    turn = " A big miss, so a big turn of the knobs." if how_wrong > 0.2 else " A small miss, so a small turn."
    reasons["neuron"] += turn


def go_on():
    """The space bar: skip the wait, then the next fruit, then (after the last fruit) a new game."""
    global answered_at, count, state
    if state == "over":
        reset()
    elif answered_at is None:
        return
    elif since() < SHOW_DONE:
        answered_at = f.millis() - SHOW_DONE       # show everything now
    else:
        bank()
        stored.append(fruit)                       # the memory machine stores the fruit
        count += 1
        if count == SETS * PER_SET:
            state = "over"
        else:
            next_fruit()


def since():
    """Milliseconds since you answered, or -1 while the fruit is still a mystery."""
    return -1 if answered_at is None else f.millis() - answered_at


def bank():
    """Count each player's point when its answer comes up on the screen."""
    for player, shown_at in (("you", 0), ("memory", SHOW_MEMORY), ("neuron", SHOW_NEURON)):
        if answered_at is not None and since() >= shown_at and player not in banked:
            banked.add(player)
            if said[player] == fruit[2]:
                scores[player][min(count // PER_SET, SETS - 1)] += 1


def key_pressed():
    key = f.key.lower() if isinstance(f.key, str) else f.key
    if key in ("l", "left"):
        choose(0)
    elif key in ("o", "right"):
        choose(1)
    elif key in (" ", "space", "enter"):
        go_on()


def inside(box):
    x, y, w, h = box
    return x <= f.mouse_x <= x + w and y <= f.mouse_y <= y + h


def mouse_pressed():
    if state == "over" or answered_at is not None:
        if state == "over" or inside(BUTTON_NEXT):
            go_on()
    elif inside(BUTTON_LEMON):
        choose(0)
    elif inside(BUTTON_ORANGE):
        choose(1)


# ---- the drawing


def spot(column_x, size, colour):
    """Where a fruit sits on a chart: bigger is further right, more orange is higher."""
    return column_x + PLOT_LEFT + size / 10 * PLOT, PLOT_TOP + PLOT - colour / 10 * PLOT


def draw_mark(x, y, kind, r=6, faded=False):
    """A lemon is a circle and an orange is a diamond, so the shape tells them apart as well as the colour."""
    alpha = 90 if faded else 255
    f.stroke_width(1.2)
    if kind == 0:
        f.fill(*LEMON, alpha)
        f.stroke(*LEMON_EDGE, alpha)
        f.circle(x, y, r * 2)
    else:
        f.fill(*ORANGE, alpha)
        f.stroke(*ORANGE_EDGE, alpha)
        f.quad(x, y - r * 1.2, x + r * 1.2, y, x, y + r * 1.2, x - r * 1.2, y)


def draw_mystery(column_x):
    """The mystery fruit on a chart: a dashed ring, with the fruit inside it once it is shown."""
    x, y = spot(column_x, fruit[0], fruit[1])
    if answered_at is not None:
        draw_mark(x, y, fruit[2], 7)
    f.no_fill()
    f.stroke(INK)
    f.stroke_width(1.5)
    f.stroke_dash([4, 3])
    f.circle(x, y, 24)
    f.no_dash()


def draw_chart(column_x, title, about):
    """The empty chart of a machine: its name, the square, and the two scales."""
    left = column_x + PLOT_LEFT
    f.no_stroke()
    f.fill(INK)
    f.text_align("left", "top")
    f.text_style("bold")
    f.text_size(20)
    f.text(title, column_x, TITLE_Y)
    f.text_style("normal")
    f.text_size(14)
    f.text_box(about, column_x, ABOUT_Y, COLUMN_W, color=SOFT)
    f.fill(CARD)
    f.stroke(INK)
    f.stroke_width(1.5)
    f.rect(left, PLOT_TOP, PLOT, PLOT)
    f.no_stroke()
    f.fill(SOFT)
    f.text_size(12)
    f.text_align("center", "top")
    for value in (0, 5, 10):
        f.text(value, left + value / 10 * PLOT, PLOT_TOP + PLOT + 5)
    f.text("size in cm", left + PLOT / 2, PLOT_TOP + PLOT + 22)
    f.text_align("right", "center")
    for value in (0, 5, 10):
        f.text(value, left - 6, PLOT_TOP + PLOT - value / 10 * PLOT)
    f.text_align("center", "center")
    with f.saved_state():
        f.translate(column_x + 8, PLOT_TOP + PLOT / 2)
        f.rotate(-90)
        f.text("colour score", 0, 0)


def draw_report(column_x, player, shown_at, waiting):
    """Under a chart: what the machine said, whether it was right, and why."""
    f.no_stroke()
    f.text_align("left", "top")
    f.text_size(16)
    y = PLOT_TOP + PLOT + 48
    if answered_at is None or since() < shown_at:
        f.fill(SOFT)
        f.text_box(waiting, column_x, y, COLUMN_W)
        return
    right = said[player] == fruit[2]
    f.fill(RIGHT if right else WRONG)
    f.text_style("bold")
    f.text(f"Said {NAMES[said[player]]}: {'right' if right else 'wrong'}", column_x, y)
    f.text_style("normal")
    f.fill(INK)
    f.text_size(14)
    f.text_box(reasons[player], column_x, y + 26, COLUMN_W)


def draw_memory():
    """The memory machine's chart: every stored fruit, and lines to the ones it asked."""
    draw_chart(MEMORY_X, "Memory machine", f"stores every fruit, asks the {NEAREST} nearest")
    if since() >= SHOW_MEMORY:
        x, y = spot(MEMORY_X, fruit[0], fruit[1])
        f.stroke(TEAL)
        f.stroke_width(2)
        for other in neighbours:
            f.line(x, y, *spot(MEMORY_X, other[0], other[1]))
    for other in stored:
        draw_mark(*spot(MEMORY_X, other[0], other[1]), other[2])
    if state == "play":
        draw_mystery(MEMORY_X)
    draw_report(MEMORY_X, "memory", SHOW_MEMORY, "It has decided, and waits for you.")
    f.fill(SOFT)
    f.text_size(13)
    f.text(f"Stored fruits: {len(stored)}", MEMORY_X, FOOTER_Y)


def knobs_to_show():
    """The knobs the chart draws: the old ones until the neuron's answer is shown, then sliding to the new ones."""
    if answered_at is None:
        return knobs
    part = f.constrain((since() - SHOW_NEURON) / (SHOW_DONE - SHOW_NEURON), 0, 1)
    return [f.lerp(old, new, part) for old, new in zip(old_knobs, knobs)]


def draw_line(column_x, w_size, w_colour, cutoff, shade):
    """The line that three knobs make: the fruits where the neuron is exactly half sure."""
    length = math.hypot(w_size, w_colour)
    if length == 0:
        return False
    across, up = w_size / length, w_colour / length           # the direction that makes a fruit more "orange"
    on_x, on_y = MIDDLE + cutoff / length * across, MIDDLE + cutoff / length * up     # one fruit on the line
    far = 30
    a = (on_x - up * far, on_y + across * far)                # the two ends of the line, far off the chart
    b = (on_x + up * far, on_y - across * far)
    with f.saved_state():
        f.clip(f.path().rect(column_x + PLOT_LEFT, PLOT_TOP, PLOT, PLOT))
        if shade:
            f.no_stroke()
            for side, colour in ((1, ORANGE), (-1, LEMON)):
                push_x, push_y = across * far * side, up * far * side
                corners = [a, b, (b[0] + push_x, b[1] + push_y), (a[0] + push_x, a[1] + push_y)]
                f.fill(*colour, 50)
                f.polygon([spot(column_x, x, y) for x, y in corners])
            f.stroke(INK)
            f.stroke_width(2.5)
        else:
            f.stroke(SOFT)
            f.stroke_width(1.5)
            f.stroke_dash([6, 5])
        f.line(*spot(column_x, *a), *spot(column_x, *b))
        f.no_dash()
    return True


def draw_neuron():
    """The neuron machine's chart: its line, the side it calls orange, and the three knobs."""
    draw_chart(NEURON_X, "Neuron machine", "keeps 3 numbers, which make one line")
    shown = knobs_to_show()
    has_line = draw_line(NEURON_X, *shown, shade=True)
    if since() >= SHOW_NEURON:
        draw_line(NEURON_X, *old_knobs, shade=False)           # dashed: where the line was before this fruit
    f.no_fill()
    f.stroke(INK)
    f.stroke_width(1.5)
    f.rect(NEURON_X + PLOT_LEFT, PLOT_TOP, PLOT, PLOT)
    if not has_line:
        f.no_stroke()
        f.fill(SOFT)
        f.text_size(14)
        f.text_align("center", "center")
        f.text("no line yet", NEURON_X + PLOT_LEFT + PLOT / 2, PLOT_TOP + 24)
    for other in stored:
        draw_mark(*spot(NEURON_X, other[0], other[1]), other[2], 4, faded=True)
    if state == "play":
        draw_mystery(NEURON_X)
    draw_report(NEURON_X, "neuron", SHOW_NEURON, "It has decided, and waits for you.")
    f.fill(SOFT)
    f.text_size(13)
    w_size, w_colour, cutoff = shown
    f.text_box(f"size {w_size:.2f}   colour {w_colour:.2f}   cutoff {cutoff:.2f}", NEURON_X, FOOTER_Y, COLUMN_W)


def draw_button(box, label, colour):
    x, y, w, h = box
    f.no_stroke()
    f.fill(colour)
    f.rect(x, y, w, h, 10)
    f.fill(INK)
    f.text_size(16)
    f.text_align("center", "center")
    f.text(label, x + w / 2, y + h / 2)


def draw_fruit_card():
    """The left column, top: the mystery fruit as a blob, its two numbers, and your buttons."""
    x, y, w, h = FRUIT_BOX
    f.no_stroke()
    f.fill(CARD)
    f.rect(x, y, w, h, 14)
    f.fill(SOFT)
    f.text_size(14)
    f.text_align("left", "top")
    done = min(count, SETS * PER_SET - 1)
    f.text(f"Set {done // PER_SET + 1} of {SETS}   fruit {done % PER_SET + 1} of {PER_SET}", x + 16, y + 12)
    size, colour, answer = fruit
    f.fill(f.lerp_color((245, 212, 40), (240, 120, 20), colour / 10))
    f.stroke(INK)
    f.stroke_width(1.5)
    f.circle(*BLOB, size * 12)
    f.no_stroke()
    f.fill(INK)
    f.text_size(17)
    left, numbers_y, right = NUMBERS
    f.text(f"Size {size} cm", left, numbers_y)
    f.text_align("right", "top")
    f.text(f"Colour {colour} / 10", right, numbers_y)
    f.text_align("left", "top")
    if answered_at is None:
        f.text_size(15)
        f.text("Lemon or orange?", left, PROMPT_Y, SOFT)
        draw_button(BUTTON_LEMON, "Lemon  (L)", LEMON)
        draw_button(BUTTON_ORANGE, "Orange  (O)", ORANGE)
        return
    right = said["you"] == answer
    f.text_style("bold")
    f.text_size(17)
    f.text(f"It was {'an orange' if answer else 'a lemon'}.", left, MESSAGE_Y)
    f.text_style("normal")
    f.text_size(15)
    verdict = f"You said {NAMES[said['you']]}: {'right' if right else 'wrong'}"
    f.text(verdict, left, MESSAGE_Y + 23, RIGHT if right else WRONG)
    if since() >= SHOW_DONE:
        last_of_set = (count + 1) % PER_SET == 0
        last_of_game = count + 1 == SETS * PER_SET
        label = "Next fruit"
        if state == "over":
            label = "Play again"
        elif last_of_game:
            label = "See the result"
        elif last_of_set:
            label = f"Start set {(count + 1) // PER_SET + 1}"
        draw_button(BUTTON_NEXT, label + "  (space)", (225, 232, 240))


def draw_scores():
    """The left column, bottom: a table of points, one row for each player and one column for each set."""
    x, top, w, h = SCORE_BOX
    f.no_stroke()
    f.fill(CARD)
    f.rect(x, top, w, h, 14)
    now = min(count // PER_SET, SETS - 1)
    column = [x + 170 + i * 40 for i in range(SETS)]
    f.fill(235, 240, 246)
    f.rect(column[now] - 18, top + 10, 36, h - 20, 8)                   # the set being played
    f.text_size(13)
    f.text_align("center", "top")
    f.fill(SOFT)
    for i in range(SETS):
        f.text(f"Set {i + 1}", column[i], top + 18)
    for row, player in enumerate(PLAYERS):
        y = top + 54 + row * SCORE_ROW
        f.text_align("left", "center")
        f.text_size(15)
        f.fill(INK)
        f.text(LABELS[player], x + 16, y)
        f.text_align("center", "center")
        f.text_size(22)
        for i in range(SETS):
            started = i <= now                                 # a set not yet played shows a dash
            f.text(scores[player][i] if started else "-", column[i], y, INK if started else SOFT)


def draw_over():
    """The end of the game: the three totals, and what to look at."""
    x, y, w, h = OVER_BOX
    f.no_stroke()
    f.fill(*PAPER, 235)
    f.rect(*SHADE)
    f.fill(CARD)
    f.rect(x, y, w, h, 16)
    f.fill(INK)
    f.text_align("center", "top")
    f.text_style("bold")
    f.text_size(28)
    middle = x + w / 2
    f.text("Game over", middle, y + 24)
    f.text_style("normal")
    best = max(sum(scores[player]) for player in PLAYERS)
    for row, player in enumerate(PLAYERS):
        total = sum(scores[player])
        f.text_size(20)
        f.text_align("left", "top")
        f.text(LABELS[player], x + OVER_INSET, y + 82 + row * 36)
        f.text_align("right", "top")
        f.text(f"{total} of {SETS * PER_SET}", x + w - OVER_INSET, y + 82 + row * 36, RIGHT if total == best else INK)
    f.text_align("center", "top")
    f.text_size(15)
    f.text("Both machines began with a coin toss.", middle, y + 200, SOFT)
    f.text(f"Compare their set 1 with set {SETS}, in the scores.", middle, y + 222, SOFT)
    f.text(f"The memory kept {len(stored)} fruits; the neuron, 3 numbers.", middle, y + 244, SOFT)
    f.text_size(17)
    f.text("Space or a tap: play again", middle, y + h - 44)


def setup():
    f.size(W, H, title="Lemon or orange?")
    reset()


def draw():
    bank()
    f.background(PAPER)
    f.no_stroke()
    f.fill(INK)
    f.text_align("left", "top")
    f.text_style("bold")
    f.text_size(24)
    f.text("Lemon or orange?", FRUIT_BOX[0], 14)
    f.text_style("normal")
    if WIDE:
        f.text_size(14)
        f.text_align("right", "top")
        f.text("L or left arrow: lemon     O or right arrow: orange     space: next", W - 24, 24, SOFT)
    draw_fruit_card()
    draw_scores()
    draw_memory()
    draw_neuron()
    if state == "over":
        draw_over()


f.run()
