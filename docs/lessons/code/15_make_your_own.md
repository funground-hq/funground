# Lesson 15: Make your own

*Python · 20 minutes*

**You will make** a sketch of your own, starting from the few lines every sketch needs.

**Open it:** [the sketch, `15_make_your_own.py`](../../../examples/lessons/code/15_make_your_own.py)

## Change it

This time the sketch draws nothing but a white canvas. You add the rest. Press Run after each change.

1. Under `f.background("white")`, add a line that draws a shape. Use any shape from lesson 4.
   <!-- step edit praise="Your first shape, in your own sketch." -->
2. Make the shape move, follow the mouse, or answer a key. Lessons 8, 13 and 14 show how.
   <!-- step edit praise="Your sketch does something now." -->
3. Choose the size of your canvas: change `640, 400` in `f.size` to the width and height you want.
   <!-- step change anchor="f.size(" old="640, 400" praise="Your canvas is the size you chose." -->

## Why it works

Almost every sketch you will write starts with these lines:

```python
import funground as f


def setup():
    f.size(640, 400)


def draw():
    f.background("white")


f.run()
```

- `import funground as f` lets you use funground's commands, each starting with `f.`.
- `setup()` runs once, at the start: it sets the size of the canvas.
- `draw()` runs again and again: it draws each frame.
- `f.run()` starts it all.

You know these lines from lesson 6. Everything else is yours: shapes, colours, variables, `if`, `for`, your own
functions, the mouse and the keys.

Some ideas if you are stuck:

- A face that follows the mouse, and smiles while a button is down.
- A car that you drive with the arrow keys, with a road drawn by a `for` loop.
- A night sky: stars from a `for` loop, and a moon you move with the mouse.

## Your turn

Give your sketch a name: change `# My sketch` in the first line. Then start again from
nothing at all. Open [Play](https://funground-hq.github.io/play/), press **New sketch**, delete everything, and type
the lines above from memory. Then make something of your own.

## Next

That is the end of Learn to code, for now. You can go on with the creative coding path, or with how machines
learn. More lessons are coming: lists of things, and words on the canvas.

Look it up: [The sketch, in the guide](../../guide/02_the_sketch.md) · [The gallery, for ideas](../../gallery/README.md)
{: .fg-lookup }
