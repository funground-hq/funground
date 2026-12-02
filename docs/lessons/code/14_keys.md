# Lesson 14: Keys

*Python · 15 minutes*

**You will** run a sketch with a ball, drive the ball with the arrow keys, and then change how it answers the keys.

**Open it:** [the sketch, `14_keys.py`](../../../examples/lessons/code/14_keys.py)

## Run it

Wait until the line at the top of Play says **Ready. Press Run.** Then press **Run**. Click the picture, so the
keys go to the sketch and not into your code. Hold the left arrow key, then the right one.
<!-- step run praise="It runs. Click the picture, then hold the left or the right arrow key." -->

If the ball goes off the edge, hold the other arrow key to bring it back. Then make the three changes beside the
code, one at a time. Press Run after each one, and click the picture again before you press a key.

## Change it

1. In `x = x + 4`, change `4` to `12`. Which way is the ball faster now?
   <!-- step change anchor="x = x +" old="4" praise="Now the ball is faster going right." -->
2. Change `"left"` to `"a"`. Now which key moves the ball left?
   <!-- step change anchor="f.key_down(" old='"left"' praise="The a key moves the ball left now." -->
3. Change `x = 320` at the top to `x = 600`. Where does the ball start?
   <!-- step change anchor="x = " old="320" praise="The ball starts near the right edge." -->

## How it works

Let's read the sketch from the top, the way Python does.

`x = 320` makes a variable called `x`, the ball's place across the canvas. It is made at the top, outside
`setup()` and `draw()`, so it is made only once and is not forgotten between frames.

`setup()` runs once and makes the canvas.

`draw()` runs again and again, about 60 times every second. Each time:

1. `global x` says that `draw()` may change the `x` made at the top, as in lesson 10.
2. `if f.key_down("left"):` asks: is the left arrow key held down, right now? If it is, `x = x - 4` moves the
   ball 4 pixels to the left.
3. `if f.key_down("right"):` asks the same about the right arrow key. If it is held, `x = x + 4` moves the ball 4
   pixels to the right.
4. `f.background("navy")` wipes the canvas, and `f.circle(x, 200, 50)` draws the ball at its new place.

While you hold a key, its question is answered yes in every frame. So the ball moves 4 pixels, 60 times a second,
and it glides. When you let go, the answer is no, and the ball stops.

## Why it works

`f.key_down("left")` is a question with a yes or no answer: `True` or `False`. Questions like that are exactly
what an `if` needs, so the two fit together.

Every key has a name. A letter key's name is the letter: `"a"`, `"b"`, `"z"`. The arrows are `"left"`, `"right"`,
`"up"` and `"down"`, and the space bar is `" "`. That is why change 2 worked: you asked about a different key.

## Your turn

Make the up and down arrows move the ball too. Hint: you need a `y`, made at the top, and `global x, y`.

Then stop the ball at the edges, with two `if`s as in lesson 10: if `x` is more than 615, make it 615.

## Next

**[Lesson 15: Put it all together →](15_put_it_together.md)**

Look it up: [Interaction in the guide](../../guide/10_interaction.md) · [Move with the keyboard, in the gallery](../../gallery/README.md#move-with-the-keyboard)
{: .fg-lookup }
