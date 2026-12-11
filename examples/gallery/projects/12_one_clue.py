"""One clue

Three of the twelve words on the board are yours. One word is a trap. Type one clue word and press Enter. A machine
then picks the three board words it thinks are closest to your clue. You score a point for each of your words it
picks. If it picks the trap, the round is lost. Letters make your clue, Backspace deletes and Enter sends. After a
round, press R to try the same board again, or N, Space or the Next button for a new board. You can also click the
buttons.
The word numbers are from ConceptNet Numberbatch 19.08, by Luminoso Technologies, Inc. (CC BY-SA 4.0); they are
downloaded once, then kept in data/. The typed-clue dictionary was chosen with FrequencyWords by Hermit Dave (CC
BY-SA 4.0).

How it works:
- A model made the numbers ahead of time: ConceptNet Numberbatch, word vectors (a list of numbers for each word)
  learnt from a large web of word meanings and text. It knows about 22,000 everyday words you can type as a clue.
  The sketch never runs a model. The first time you play, the numbers are downloaded and kept in the data folder.
  After that the game works offline.
- The sketch does only plain Python: the dot products (the same sum as the neuron's in Lemon or orange: multiply in
  pairs and add up), the sorting and the scoring.
- The closeness of your clue to a board word is that dot product of the two lists of numbers, each scaled to length
  1.
- A clue is refused, and costs nothing, if it is not one word, if the machine does not know it, or if it is, holds
  or shares a stem with a board word.
- The boards were made ahead of time. Each has a clue that gets all three words, shown after the round. The boards
  were checked against the clues a player is likely to type: most of them win, and none picks the trap. Some words
  are never shown as a neighbour, such as a rude second meaning, so the sketch says "some words are left out" when
  it hides one.

Make it yours:
- Change PICKS to 2 or 4 to change how many words the machine picks.
- Add a board to data/clue_boards.json: three targets, a trap and eight others.
- Change the words in REFUSAL to say the refusals your way.
- Stop a clue from being used twice by keeping a list of used clues.
"""
import json
import os

import funground as f
from meaning import Meanings, stem

# ---- Settings
PICKS = 3                # how many board words the machine picks
NEAR_TIE = 0.03          # a missed word this close to the machine's last pick is called a near tie
MAX_LENGTH = 20          # the longest clue you can type

INK = (35, 35, 48)       # dark ink for words and lines
PAPER = (247, 245, 239)  # light background
ACCENT = (0, 112, 122)   # the one accent colour: your words, picks and buttons
SOFT = (222, 233, 233)   # a pale tint of the accent
GREY = (120, 120, 128)   # notes and plain borders

HERE = os.path.dirname(os.path.abspath(__file__))     # the folder of this file; the data folder is beside it

GRID_X, GRID_Y = 42, 84          # top left of the grid of 12 words
CELL_W, CELL_H, GAP = 195, 62, 12
COLUMNS = 4

INPUT_BOX = (42, 318, 330, 40)   # x, y, width, height of the box your clue appears in
BUTTONS = {                      # name: (x, y, width, height, label)
    "send": (384, 318, 90, 40, "Send"),
    "again": (486, 318, 110, 40, "Same board"),
    "next": (608, 318, 90, 40, "Next"),
}

REFUSAL = {
    "space": "Give one word only. A clue cannot have a space in it.",
    "unknown": "The machine does not know that word yet. Try another.",
    "board": "That word is on the board. Pick a word that is not.",
    "holds": "That word is part of a board word, or holds one. Try another.",
    "stem": "That word is a form of a board word, so it is too close. Try another.",
    "empty": "Type a clue first.",
}

# ---- Game state
meanings = None        # the Meanings helper: closeness between two words
# One clue knows 20,000 more everyday words, so a player may type them as a clue. Their two files, by path: (size in
# bytes, SHA-256), checked as meaning.py checks its own. They are named here, so only this game downloads them.
CLUE_FILES = {
    "data/clue_words.txt": (156965, "5eb258303a6ef85322610776a7a7d5f050423330f05c0326af40d082c05198b6"),
    "data/clue_vectors_numberbatch.bin": (6000000, "a304a1442f59009e55baad86f1af8408567abb5e986fc6ca114e9f12a4a16ff4"),
}

boards = []            # all the boards, from data/clue_boards.json
order = []             # the order the boards are played in
board_number = 0       # which board in order we are on
board = None           # the board being played: targets, trap, others, best_clue
layout = []            # the 12 board words in the order shown on screen
typed = ""             # the clue being typed
message = ""           # the last refusal, or a note
result = None          # the dict from play_clue after a round, else None
total = 0              # the total score
rounds = 0             # boards scored so far: only the first clue on a board scores
tries = 0              # clues sent on the board in play; a second try is practice, for no points


def load_boards():
    """Read the boards and put them in a new random order."""
    global boards, order
    with open(os.path.join(HERE, "data/clue_boards.json"), encoding="utf-8") as file:
        boards = json.load(file)["numberbatch"]
    order = shuffled(range(len(boards)))


def shuffled(items):
    """A shuffled copy of a list (swap each place with an earlier one), using f.random."""
    items = list(items)
    for i in range(len(items) - 1, 0, -1):
        j = int(f.random(i + 1))
        items[i], items[j] = items[j], items[i]
    return items


def start_board(number):
    """Make board number (counting through order) the one in play, with its words shuffled."""
    global board_number, board, layout, typed, message, result, tries
    board_number = number % len(order)
    board = boards[order[board_number]]
    layout = shuffled(board["targets"] + [board["trap"]] + board["others"])
    typed, message, result = "", "", None
    tries = 0


def board_words():
    """All 12 words of the board in play."""
    return board["targets"] + [board["trap"]] + board["others"]


def refusal(clue):
    """The sentence that says why a clue is refused, or None if it is allowed. Refused clues cost nothing."""
    clue = clue.strip().lower()
    if not clue:
        return REFUSAL["empty"]
    if " " in clue:
        return REFUSAL["space"]
    if not meanings.knows(clue):
        return REFUSAL["unknown"]
    words = board_words()
    if clue in words:
        return REFUSAL["board"]
    if any(word in clue or clue in word for word in words):
        return REFUSAL["holds"]
    if any(stem(word) == stem(clue) for word in words):
        return REFUSAL["stem"]
    return None


def judge(clue):
    """Score a clue on the board in play, and change nothing. Returns the result dict."""
    clue = clue.strip().lower()
    scored = sorted(((meanings.closeness(clue, word), word) for word in board_words()), reverse=True)
    picks = [word for _, word in scored[:PICKS]]
    lost = board["trap"] in picks
    score = 0 if lost else sum(1 for word in picks if word in board["targets"])
    shown = set(picks) | set(board["targets"]) | {board["trap"]}
    result = {"clue": clue, "picks": picks, "score": score, "lost": lost,
              "top": [(word, number) for number, word in scored if word in shown],
              "best_clue": board["best_clue"], "missed": None}
    missed = [(rank, number, word) for rank, (number, word) in enumerate(scored)
              if word in board["targets"] and word not in picks]
    if missed:
        rank, number, word = missed[0]
        last_number, last_pick = scored[PICKS - 1]
        result["missed"] = {"word": word, "place": rank + 1, "number": number,
                            "behind": last_pick, "behind_number": last_number,
                            "near_tie": last_number - number <= NEAR_TIE,
                            "near": meanings.closest(word, 3), "left_out": meanings.left_out(word, 3)}
    return result


def play_clue(clue):
    """Send a clue: score it, keep the result to show, and add it to the total if it is the board's first clue (a try on
    the same board again is practice, so points cannot be won twice). Returns the result dict."""
    global result, total, rounds, tries
    result = judge(clue)
    if tries == 0:
        total += result["score"]
        rounds += 1
    tries += 1
    return result


def send():
    """Try to send the typed clue: say why not if it is refused."""
    global message
    reason = refusal(typed)
    if reason:
        message = reason
    else:
        message = ""
        play_clue(typed)


def same_board():
    """Try the same board again with a new clue."""
    global typed, message, result
    typed, message, result = "", "", None


def next_board():
    """Go on to the next board."""
    start_board(board_number + 1)


def press(name):
    """Do what a button does."""
    if name == "send" and result is None:
        send()
    elif name == "again" and result is not None:
        same_board()
    elif name == "next":
        next_board()


def setup():
    global meanings
    f.size(900, 600)
    meanings = Meanings(clues=CLUE_FILES)
    load_boards()
    start_board(0)


def key_pressed():
    """Letters build the clue. After a round R tries again and N or Space goes on."""
    global typed, message
    key = f.key
    if not isinstance(key, str):
        return
    if result is not None:
        if key.lower() == "r":
            same_board()
        elif key.lower() == "n" or key in ("space", " "):
            next_board()
        return
    if key == "enter":
        send()
    elif key == "backspace":
        typed = typed[:-1]
    elif key == "space":
        typed += " "
    elif len(key) == 1 and (key.isalpha() or key == " ") and len(typed) < MAX_LENGTH:
        typed += key.lower()
        message = ""


def mouse_clicked():
    """Click a button."""
    for name, (x, y, w, h, _label) in BUTTONS.items():
        if x <= f.mouse_x <= x + w and y <= f.mouse_y <= y + h:
            press(name)
            return


# ---- Drawing
def write(message_text, x, y, size=16, color=INK, align="left"):
    """Draw a line of text with its top at y."""
    f.text_size(size)
    f.text_align(align, "top")
    f.fill(color)
    f.no_stroke()
    f.text(message_text, x, y)


def cell_position(index):
    """Left and top of cell number index in the grid."""
    return (GRID_X + (index % COLUMNS) * (CELL_W + GAP), GRID_Y + (index // COLUMNS) * (CELL_H + GAP))


def draw_cell(index, word):
    """One board word: yours, the trap or a plain word, each with a word as well as a look."""
    x, y = cell_position(index)
    picked = result is not None and word in result["picks"]
    f.stroke_width(4 if picked else 1.5)
    f.stroke(ACCENT if picked else GREY)
    if word in board["targets"]:
        f.fill(SOFT)
    else:
        f.fill(255)
    f.rect(x, y, CELL_W, CELL_H, 8)
    f.no_stroke()
    write(word, x + CELL_W / 2, y + 10, 20, INK, "center")
    if word in board["targets"]:
        f.fill(ACCENT)
        f.circle(x + 16, y + CELL_H - 15, 12)
        write("yours", x + 28, y + CELL_H - 25, 14, ACCENT)
    elif word == board["trap"]:
        f.stroke(INK)
        f.stroke_width(2)
        f.line(x + 10, y + CELL_H - 21, x + 22, y + CELL_H - 9)
        f.line(x + 22, y + CELL_H - 21, x + 10, y + CELL_H - 9)
        write("avoid", x + 28, y + CELL_H - 25, 14, INK)
    if picked:
        write("picked", x + CELL_W - 8, y + CELL_H - 25, 14, ACCENT, "right")


def draw_grid():
    """All 12 board words."""
    for index, word in enumerate(layout):
        draw_cell(index, word)


def draw_input():
    """The box for the clue, and what is said about it."""
    x, y, w, h = INPUT_BOX
    f.stroke_width(2)
    f.stroke(ACCENT if result is None else GREY)
    f.fill(255)
    f.rect(x, y, w, h, 6)
    shown = typed
    if result is None and (f.frame_count // 15) % 2 == 0:
        shown += "|"
    write(shown, x + 10, y + 9, 20)
    if not typed and result is None:
        write("type one clue word", x + 10, y + 11, 16, GREY)
    if result is not None:
        write(result["clue"], x + 10, y + 9, 20, GREY)


def draw_buttons():
    """Send, Same board and Next. A button that does nothing now is drawn pale."""
    for name, (x, y, w, h, label) in BUTTONS.items():
        live = (name == "send" and result is None) or (name == "again" and result is not None) or name == "next"
        f.stroke_width(2)
        f.stroke(ACCENT if live else GREY)
        f.fill(ACCENT if live else PAPER)
        f.rect(x, y, w, h, 6)
        write(label, x + w / 2, y + 11, 16, PAPER if live else GREY, "center")


def draw_prompt():
    """Before a round: what to do. Also the refusal, if there is one."""
    write("Give one clue word that points to your three words, and away from the trap word.", 42, 372)
    write("The machine picks the three board words with the greatest closeness to your clue", 42, 396, 14, GREY)
    write("(closeness: how alike two words are in meaning, from 0 to 1).", 42, 414, 14, GREY)
    if message:
        write(message, 42, 446, 16, ACCENT)


def draw_bars():
    """After a round: a bar for each word the machine picked, each of your words and the trap, closest first, with
    their numbers, so a word that was missed shows where it came."""
    top = 392
    write("The machine's numbers (closeness of your clue \"" + result["clue"] + "\" to each board word):",
          42, top - 24, 14, GREY)
    for row, (word, number) in enumerate(result["top"]):
        y = top + row * 21
        picked = word in result["picks"]
        label = word + (" (yours)" if word in board["targets"] else " (trap)" if word == board["trap"] else "")
        write(label, 42, y, 14, INK)
        f.no_stroke()
        f.fill(ACCENT if picked else (190, 190, 196))
        width = max(2.0, 300 * max(number, 0))
        f.rect(170, y + 2, width, 14)
        write("%.2f" % number, 170 + width + 8, y, 14, INK)
        if picked:
            write("picked", 560, y, 14, ACCENT)
    write("A clue that gets all three: " + result["best_clue"], 42, top + len(result["top"]) * 21 + 4, 14, INK)


def why_line():
    """Why one of your words was not picked: where it came, and the words the machine finds closest to it, which show
    what the word means to the machine (sometimes a second meaning)."""
    missed = result["missed"]
    how = "a near tie" if missed["near_tie"] else "%.2f" % missed["behind_number"]
    return ("\"%s\" came %s, at %.2f, behind \"%s\" (%s). The words closest to %s, for the machine: %s%s."
            % (missed["word"], ordinal(missed["place"]), missed["number"], missed["behind"], how, missed["word"],
               ", ".join(missed["near"]), " (some words are left out)" if missed["left_out"] else ""))


def ordinal(n):
    return "%d%s" % (n, {1: "st", 2: "nd", 3: "rd"}.get(n if n < 20 else n % 10, "th"))


def draw_verdict():
    """After a round: how it went, in words."""
    x = 650
    if result["lost"]:
        write("Round lost.", x, 396, 20, INK)
        f.fill(INK)
        f.text_size(13)
        f.text_align("left", "top")
        f.text_box("The machine picked the trap word \"" + board["trap"] + "\". This round scores 0.",
                   x, 424, 235, 36)
    else:
        if tries > 1:
            write("Practice: %d of 3" % result["score"], x, 396, 20, ACCENT)
        else:
            write("%d of 3 points" % result["score"], x, 396, 20, ACCENT)
        write("Your words picked: %d" % result["score"], x, 424, 14, INK)
    if result["missed"]:
        f.fill(INK)
        f.text_size(13)
        f.text_align("left", "top")
        f.text_box(why_line(), x, 464, 235, 80)
    write("R: same board again", x, 548, 13, GREY)
    write("N or Space: next board", x, 566, 13, GREY)


def draw():
    f.background(*PAPER)
    write("One clue", 42, 18, 26)
    write("Score %d    Rounds %d" % (total, rounds), 858, 26, 18, ACCENT, "right")
    write("Your words are marked yours. Avoid the trap.", 42, 56, 14, GREY)
    draw_grid()
    draw_input()
    draw_buttons()
    if result is None:
        draw_prompt()
    else:
        draw_bars()
        draw_verdict()
    write("Giving one clue for several words is the idea of a well-known party game.", 42, 560, 13, GREY)
    write("Here your partner is a machine, and you can see the numbers it used.", 42, 578, 13, GREY)


f.run()
