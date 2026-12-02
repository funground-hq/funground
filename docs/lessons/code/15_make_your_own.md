# Lesson 15: Make your own

*Python · 20 minutes*

**You will** start from the few lines every sketch needs, and make a sketch of your own.

**Open it:** [the sketch, `15_make_your_own.py`](../../../examples/lessons/code/15_make_your_own.py)

## Run it

Wait until the line at the top of Play says **Ready. Press Run.** Then press **Run**. You see a white canvas, and
nothing else. That is all these lines do. The rest is up to you.
<!-- step run praise="A white canvas, ready for your own sketch." -->

Then make the three changes beside the code, one at a time. Press Run after each one.

## Change it

1. Under `f.background("white")`, add a line that draws a shape. Use any shape from lesson 4.
   <!-- step edit praise="Your first shape, in your own sketch." -->
2. Make the shape move, follow the mouse, or answer a key. Lessons 8, 13 and 14 show how.
   <!-- step edit praise="Your sketch does something now." -->
3. Choose the size of your canvas: change `640, 400` in `f.size` to the width and height you want.
   <!-- step change anchor="f.size(" old="640, 400" praise="Your canvas is the size you chose." -->

## How it works

Almost every sketch you write starts with these lines. Let's read them from the top, the way Python does.

```python
import funground as f


def setup():
    f.size(640, 400)


def draw():
    f.background("white")


f.run()
```

1. `import funground as f` brings in funground, and gives it the short name `f`. That is why every funground
   command starts with `f.`.
2. `def setup():` is the part that runs once, at the start. Here it sets the size of the canvas.
3. `def draw():` is the part that runs again and again, about 60 times every second. Each time, it draws one frame.
   Here it only paints the canvas white.
4. `f.run()` starts it all: it runs `setup()` once, then `draw()` again and again, until you press Stop.

## Why it works

`setup()` and `draw()` are functions, like `snowman` in lesson 12. You write their recipes, and funground calls
them for you, at the right time. So you only say what should happen at the start, and what each frame shows.

Everything else you have learned can go inside them: shapes and colours, variables, `if`, `for`, your own
functions, the mouse and the keys.

Some ideas if you are stuck:

- A face that follows the mouse, and smiles while a button is down.
- A car that you drive with the arrow keys, with a road drawn by a `for` loop.
- A night sky: stars from a `for` loop, and a moon you move with the mouse.

## Your turn

Give your sketch a name: change `# My sketch` in the first line. Then start again from nothing at all. Open
[Play](https://funground-hq.github.io/play/), press **New sketch**, delete everything, and type the lines above
from memory. Then make something of your own.

## Next

That is the end of Learn to code, for now. You can go on with the creative coding path, or with how machines
learn. More lessons are coming: lists of things, and words on the canvas.

Look it up: [The sketch, in the guide](../../guide/02_the_sketch.md) · [The gallery, for ideas](../../gallery/README.md)
{: .fg-lookup }
