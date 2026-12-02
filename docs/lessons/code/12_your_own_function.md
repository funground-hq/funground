# Lesson 12: Your own function

*Python · 15 minutes*

**You will** run a sketch that draws three snowmen, change it, and find out how one command of your own draws each
of them.

**Open it:** [the sketch, `12_your_own_function.py`](../../../examples/lessons/code/12_your_own_function.py)

## Run it

Wait until the line at the top of Play says **Ready. Press Run.** Then press **Run**. Look at the three snowmen.
Then find the three lines near the bottom of the sketch that start with `snowman`.
<!-- step run praise="Three snowmen. Each one is drawn by one line near the bottom." -->

Then make the three changes beside the code, one at a time. Press Run after each one.

## Change it

1. In the last line that says `snowman`, change `520, 300` to `520, 200`. Which snowman moved?
   <!-- step change anchor="snowman(520" old="520, 300" praise="One snowman moved, and the others stayed put." -->
2. In the lines under `def snowman`, change `"black"` to `"red"`. How many hats changed?
   <!-- step change anchor="f.fill(" nth="2" old='"black"' praise="One change, and every snowman has a new hat." -->
3. Add a new line `snowman(220, 150)` under the other three. Then add one of your own.
   <!-- step edit praise="A new snowman, from one short line." -->

## How it works

Let's read the sketch from the top, the way Python does.

First Python meets `def snowman(x, y):`. This line draws nothing yet. It teaches Python a new command, called
`snowman`. The indented lines under it are like a recipe for one snowman: a big white circle for the body, a
smaller circle for the head, and a black rectangle for the hat.

Next, `f.size` and `f.background` make a sky-blue canvas, as in lesson 4.

Then comes `snowman(120, 300)`. Now Python uses the new command. It goes back to the recipe and follows it, with
`x` as 120 and `y` as 300:

- the body is a circle at 120, 300;
- the head is a circle at 120, 235, because `y - 65` is 300 take away 65;
- the hat sits on top of the head.

`snowman(320, 300)` and `snowman(520, 300)` follow the same recipe again, with a different `x`. So the snowmen
stand in a row. Last, `f.show()` shows the picture.

## Why it works

A command you make yourself is called a **function**. The names in its brackets, `x` and `y`, are its
**parameters**: the numbers you give it each time you use it. Writing `snowman(120, 300)` is called **calling**
the function.

Because the head is drawn at `y - 65`, it is always just above the body, wherever the snowman stands. The hat
works the same way. So the recipe works for any `x` and `y` you give it.

Functions save you from writing the same lines again and again. They also mean one fix is enough. In change 2,
you changed the hat's colour once, in the recipe, and all three snowmen got a new hat.

`f.circle` is a function too. funground wrote its recipe, so you could use it from lesson 4. Now you can write your
own.

## Your turn

Give `snowman` a third parameter, `colour`, and use it for the hat: `def snowman(x, y, colour):`. Then give each
snowman its own colour: `snowman(120, 300, "red")`.

## Next

**[Lesson 13: The mouse →](13_the_mouse.md)**

Look it up: [The sketch, in the guide](../../guide/02_the_sketch.md)
{: .fg-lookup }
