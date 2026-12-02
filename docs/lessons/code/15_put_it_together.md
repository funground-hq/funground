# Lesson 15: Put it all together

*Python · 20 minutes*

**You will** run a sketch of a night sky that uses everything from the last few lessons, change it, and then read
it from the top, seeing each idea you know.

**Open it:** [the sketch, `15_put_it_together.py`](../../../examples/lessons/code/15_put_it_together.py)

## Run it

Wait until the line at the top of Play says **Ready. Press Run.** Then press **Run**. Move the mouse over the
picture. Then hold a mouse button down, and let it go.
<!-- step run praise="It runs. Move the mouse to move the moon, and hold a button down for day." -->

Then make the three changes beside the code, one at a time. Press Run after each one.

## Change it

1. In `range(12)`, change `12` to `20`. Then change `52` to `30`. How many stars are there now?
   <!-- step change anchor="range(" old="12" praise="A new number of stars." -->
2. Change `"lemonchiffon"` to another colour for the moon.
   <!-- step change anchor="f.fill(" old='"lemonchiffon"' praise="The moon has a new colour." -->
3. In the line that draws a star, change `60` to `40 + i * 15`. What shape do the stars make now?
   <!-- step change anchor="f.circle(30" old="60" praise="Each star is a little lower than the one before." -->

## How it works

This sketch has nothing new in it. Let's read it from the top, the way Python does, and name the lesson each
idea comes from.

`def moon(x, y):` teaches Python a new command, `moon`, with two parameters (lesson 12). Its recipe is a pale
yellow circle at `x`, `y`.

`setup()` runs once and makes the canvas. `draw()` runs again and again, and draws each frame (lesson 6):

1. `f.background("midnightblue")` paints the night sky, and wipes the frame before.
2. `if f.is_mouse_pressed:` asks whether a mouse button is down (lessons 9 and 13). If it is, a sky-blue
   background paints over the night, and it is day.
3. `for i in range(12):` draws 12 stars with one `f.circle` line (lesson 11). Each star is 52 pixels to the
   right of the one before.
4. `moon(f.mouse_x, f.mouse_y)` calls your function, with the mouse's place as its `x` and `y` (lessons 12 and
   13). So the moon follows the mouse.

## Why it works

Every idea here is small on its own. A function draws one thing. An `if` makes one choice. A loop repeats one
line. The mouse gives two numbers. Put together, they make something you can play with.

That is how most programs are made: from small pieces you already understand, put together one at a time. When
a sketch looks hard, read it from the top, a line at a time, and find the pieces you know.

## Your turn

Add a rocket that you fly with the arrow keys (lesson 14). Hint: an `x` made at the top, `global x`, two `if`s
with `f.key_down`, and a rectangle at `x`.

## The end of Learn to code

That is the last lesson of Learn to code. You can now draw, use variables, choose with `if`, repeat with `for`,
make your own functions, and answer the mouse and the keys.

## What next?

Pick whichever you like:

- **Make a sketch of your own, from an empty file.** Open [Play](https://funground-hq.github.io/play/), press
  **New sketch**, delete everything, and type the lines every sketch needs from memory. Then add your own ideas: a
  face that smiles while a button is down, or a car you drive along a road.
- **[Creative coding](https://funground-hq.github.io/learn/creative/):** patterns, colour, motion and randomness, one
  lesson at a time.
- **[How machines learn](https://funground-hq.github.io/learn/ml/):** teach a sketch to tell things apart.
- **[The gallery](../../gallery/README.md):** more than a hundred sketches to run, change and take apart.

Look it up: [The sketch, in the guide](../../guide/02_the_sketch.md)
{: .fg-lookup }
