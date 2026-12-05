"""Doodle cards

A card game against a model. The machine deals a card, such as "Draw a ladder. 20 seconds." Draw it on the white pad with the
mouse. If the model's first guess is the thing on the card before the time runs out, you win a point. A round is five cards.
Press C, or the Clear button, to wipe the pad and start the card's drawing again. It needs the models library, which is a
separate install: funground-ml.

How it works:
- The pad is a picture of its own (f.create_graphics). Each time the mouse is dragged, a short line is drawn on it from where
  the mouse was to where it is.
- ml.doodle(pad) looks at the picture and gives a Guess: guess.name is the thing it thinks you drew. It knows 15 things, and
  THINGS lists them. With nothing drawn yet, or while the answer is still on its way, there is no Guess to read: it is None.
- deal() makes the round's five cards. It picks from THINGS at random and takes each pick out of the list, so a card never
  comes twice in a round.
- state says what the game is doing: "play" (a card is on), "got" (you won it: "Got it!"), "time" (the time ran out: "Time!") or
  "over" (the round has ended). The sketch looks at the clock, f.millis(), to know how long the card has been on. The clock
  starts with your first stroke, so time spent reading the card, or waiting for the model to download, does not count.
- The model learnt from 52,500 drawings that people made in Google's game Quick, Draw!. Before it looks, your drawing is fitted
  to a tiny picture, 28 pixels wide and 28 tall, so where you draw on the pad, and how big, does not matter.
- In Play the guess comes a moment after you draw, and the first time it asks to download the model (2 MB). On a computer it
  downloads the model once into a models folder beside the sketch. The drawing never leaves your computer.

Make it yours:
- Change SECONDS from 20 to 10. Is the game fair? Which things are hard to draw fast?
- Change CARDS from 5 to 3, or to 15 to play every card once.
- Change PAUSE to 3000. You get more time to see "Got it!".
- Make a point worth more when you draw quickly: use seconds_left() when you win.
- Make the model a little surer: win only when the first guess is the card and guess.score is above 0.5.
"""
import math

import funground as f
from funground import ml

THINGS = ["apple", "baseball bat", "basketball", "clock", "compass", "cookie", "donut", "ladder", "mountain", "pizza",
          "rabbit", "soccer ball", "spider", "t-shirt", "wheel"]
PAD = (20, 20, 560, 560)            # the drawing pad: left, top, width, height
SIDE = 610                          # where the side's text begins
SECONDS = 20                        # how long each card lasts
CARDS = 5                           # how many cards in a round
PAUSE = 1200                        # how long "Got it!" or "Time!" stays, in thousandths of a second
PEN = 6                             # how wide the pen is
CLEAR = (SIDE, 520, 250, 44)        # the Clear button

pad = None                          # the picture you draw on
drawn = False                       # is anything on the pad?
cards = []                          # this round's cards
number = 0                          # which card is on, counting from 0
score = 0                           # the points so far
state = "play"                      # "play", "got", "time" or "over"
since = None                        # when this card's clock began (None until the first stroke) or this message began, in thousandths of a second


def inside(box):
    x, y, w, h = box
    return x <= f.mouse_x <= x + w and y <= f.mouse_y <= y + h


def clear():
    global drawn
    pad.background(255)
    drawn = False


def a(thing):
    """The thing with a or an in front: an apple, a ladder."""
    return ("an " if thing[0] in "aeiou" else "a ") + thing


def deal():
    """Make the five cards of a round, none twice."""
    left = list(THINGS)
    round_cards = []
    for _ in range(CARDS):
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
    """Put the card on: an empty pad and a full clock."""
    global state, since
    clear()
    state = "play"
    since = None                    # the clock starts with the first stroke


def seconds_left():
    if since is None:
        return SECONDS
    return max(0, math.ceil(SECONDS - (f.millis() - since) / 1000))


def end_card(new_state):
    """The card is over, won or lost: show the message for a moment."""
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


def check(guess):
    """Win the card when the model's first guess is the card's thing; lose it when the time is up."""
    global score
    if guess is not None and guess.name == cards[number]:
        score += 1
        end_card("got")
    elif seconds_left() == 0:
        end_card("time")


def mouse_pressed():
    if inside(CLEAR):
        clear()


def mouse_dragged():
    global drawn, since
    if state == "play" and inside(PAD):
        if since is None:
            since = f.millis()
        x, y = PAD[0], PAD[1]
        pad.stroke(30)
        pad.stroke_width(PEN)
        pad.line(f.pmouse_x - x, f.pmouse_y - y, f.mouse_x - x, f.mouse_y - y)
        drawn = True


def key_pressed():
    if f.key in ("c", "C"):
        clear()
    elif f.key == " " and state == "over":
        new_round()


def draw_button():
    ink = (40, 50, 70)
    x, y, w, h = CLEAR
    f.stroke(190, 185, 170)
    f.stroke_width(1.5)
    f.fill(255)
    f.rect(x, y, w, h, 8)
    f.no_stroke()
    f.text_align("center", "center")
    f.text_size(16)
    f.text("Clear  (C)", x + w / 2, y + h / 2, ink)
    f.text_align("left", "top")


def draw_clock():
    """The bar that shrinks as the time runs out."""
    f.fill(225, 228, 235)
    f.rect(SIDE, 190, 250, 12, 6)
    left = seconds_left() / SECONDS
    f.fill((200, 70, 60) if seconds_left() <= 5 else (30, 140, 90))
    f.rect(SIDE, 190, max(12, 250 * left), 12, 6)


def draw_playing(guess):
    ink, soft = (40, 50, 70), (110, 120, 135)
    f.text_size(16)
    f.text("Card " + str(number + 1) + " of " + str(CARDS) + "     Score " + str(score), SIDE, 30, soft)
    f.text_size(26)
    f.text_style("bold")
    f.text_box("Draw " + a(cards[number]) + ". " + str(SECONDS) + " seconds.", SIDE, 70, 250, 100, color=ink)
    f.text_style("normal")
    f.text_size(16)
    f.text(str(seconds_left()) + " seconds left", SIDE, 160, soft)
    draw_clock()
    if not drawn:
        f.text("Draw it on the pad", SIDE, 230, soft)
    elif guess is None:
        f.text("Let me look...", SIDE, 230, soft)
    else:
        f.text("I see " + a(guess.name) + "?", SIDE, 230, ink)


def draw_message(words, color):
    f.text_size(40)
    f.text_style("bold")
    f.text(words, SIDE, 100, color)
    f.text_style("normal")
    f.text_size(16)
    f.text("The card was " + a(cards[number]) + ".", SIDE, 170, (110, 120, 135))


def draw_over():
    ink, soft = (40, 50, 70), (110, 120, 135)
    f.text_size(40)
    f.text_style("bold")
    f.text("Score: " + str(score) + " of " + str(CARDS), SIDE, 100, ink)
    f.text_style("normal")
    f.text_size(18)
    f.text("press Space to play again", SIDE, 170, soft)


def draw_side(guess):
    f.no_stroke()
    f.text_align("left", "top")
    if state == "play":
        draw_playing(guess)
    elif state == "got":
        draw_message("Got it!", (30, 140, 90))
    elif state == "time":
        draw_message("Time!", (190, 120, 20))
    else:
        draw_over()
    draw_button()


def setup():
    global pad
    f.size(880, 600, title="Doodle cards")
    pad = f.create_graphics(PAD[2], PAD[3])
    new_round()


def draw():
    f.background(245, 243, 236)
    x, y, w, h = PAD
    f.image(pad, x, y)
    f.no_fill()
    f.stroke(190)
    f.stroke_width(2)
    f.rect(x, y, w, h, 10)
    guess = None
    if state == "play":
        if drawn:
            guess = ml.doodle(pad)
        check(guess)
    elif f.millis() - since > PAUSE:
        next_card()
    draw_side(guess)


f.run()
