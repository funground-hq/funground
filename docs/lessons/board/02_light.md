# Board lesson 2: Click to switch on the board's light

*Board · 10 minutes*

**You will** switch a real light on the board by clicking in your sketch.

**Open it:** [the sketch, `02_light.py`](../../../examples/lessons/board/02_light.py)

**Before you start:** the board has `line_link` on it, from [lesson 1](01_hello.md). There is nothing to wire: the
light is part of the board.

![An Arduino Uno seen from above. The L light is the small orange part near the middle of the top half.](images/uno.png)

## Run it

1. Open the sketch in Play. Press **Run**, then **Connect**, and choose your board.
2. Wait two seconds.
3. Click on the canvas.

You should see the canvas turn gold, and the **L light** on the board come on. Click again: both go dark.

## Change it

1. Change `"gold"` to a colour you like. The board's light stays the same colour. Why?
2. Swap `"LED 1"` and `"LED 0"`. Now what does the light do when the canvas is gold?
3. Change `mouse_pressed` to `key_pressed`. Now press any key.

## How it works

`lit` remembers whether the light is on. It starts as `False`, which means off.

`mouse_pressed()` runs once each time you click. It does two things:

1. `lit = not lit` flips the value. `not False` is `True`, and `not True` is `False`. So each click changes it.
2. `board.send(...)` writes a note to the board: `LED 1` if `lit` is now `True`, and `LED 0` if it is `False`.

On the board, `line_link` reads the note. `LED 1` means "switch your light on". `LED 0` means "switch it off".

`draw()` paints the canvas gold or black from the same `lit`, so the canvas and the light always agree.

## Why it works

Your sketch cannot reach the light. Only the board's chip can switch it. So the sketch **asks**: it sends a short
line of text, and the board's program does the work. Every lesson here works this way. The sketch and the board each
do the part they are good at, and lines of text join the two.

## When nothing happens

- **The canvas changes but the light does not.** Did you press Connect? Did you wait two seconds before clicking?
- **Nothing changes at all.** Click on the canvas itself, not beside it.

## Your turn

Make the light come on only **while** the mouse button is held down, like a doorbell. Hint: lesson 13 of
[Learn to code](../code/13_the_mouse.md) used `f.is_mouse_pressed`.

## Next

**[Board lesson 3: Make a switch from two wires →](03_wire.md)**
