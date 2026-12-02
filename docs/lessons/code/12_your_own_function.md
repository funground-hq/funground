# Lesson 12: Your own function

*Python · 15 minutes*

**You will make** three snowmen, each drawn by one line, from a command you made yourself.

**Open it:** [the sketch, `12_your_own_function.py`](../../../examples/lessons/code/12_your_own_function.py)

## Change it

Press Run after each change.

1. In the last line that says `snowman`, change `520, 300` to `520, 200`. Which snowman moved?
   <!-- step change anchor="snowman(520" old="520, 300" praise="One snowman moved, and the others stayed put." -->
2. In the lines under `def snowman`, change `"black"` to `"red"`. How many hats changed?
   <!-- step change anchor="f.fill(" nth="2" old='"black"' praise="One change, and every snowman has a new hat." -->
3. Add a new line `snowman(220, 150)` under the other three. Then add one of your own.
   <!-- step edit praise="A new snowman, from one short line." -->

## Why it works

`def snowman(x, y):` makes a new command called `snowman`. A command you make is called a **function**.

- The indented lines under `def` are the function's **body**. They say how to draw one snowman.
- `x` and `y` are the function's **parameters**. They are the numbers it needs: where the snowman stands.
- `snowman(120, 300)` **calls** the function. Python runs the body with `x` as 120 and `y` as 300.
- The head is drawn at `y - 65`, so it is always 65 pixels above the body, wherever the snowman stands. The hat
  works the same way.

`f.circle` is a function too. funground made it, so you could use it from lesson 4. Now you can make your own.

The hat shows why functions help. It is drawn once, in the body, so one change gave all three snowmen a new hat.

## Your turn

Give `snowman` a third parameter, `colour`, and use it for the hat: `def snowman(x, y, colour):`. Then give each
snowman its own colour: `snowman(120, 300, "red")`.

## Next

**[Lesson 13: The mouse →](13_the_mouse.md)**

Look it up: [The sketch, in the guide](../../guide/02_the_sketch.md)
{: .fg-lookup }
