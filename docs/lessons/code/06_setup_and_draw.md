# Lesson 6: A sketch that keeps drawing

*Python · 10 minutes*

**You will make** a circle that follows your mouse, as in lesson 1, and find out why it can.

**Open it:** [the sketch, `06_setup_and_draw.py`](../../../examples/lessons/code/06_setup_and_draw.py)

## Change it

Press Run after each change.

1. Change `"gold"` to another colour and move the mouse over the picture.
   <!-- step change anchor="f.fill(" old='"gold"' praise="The circle has a new colour." -->
2. Move the line `f.background("navy")` from `draw()` into `setup()`, under `f.size(640, 400)`. Keep its four
   spaces at the start. Now move the mouse. What do you see?
   <!-- step edit praise="Nothing paints over the old circles now, so they leave a trail." -->
3. Put it back. Then delete the last line, `f.run()`, and press Run. What happens? Put it back.
   <!-- step edit praise="Without f.run(), the sketch never starts." -->

## Why it works

Lessons 3 to 5 ran once, from top to bottom. This sketch has three parts:

- `def setup():` names the lines that run **once**, at the start. Here they make the canvas.
- `def draw():` names the lines that run **again and again**, about 60 times a second. Each time draws one
  **frame**, like one page of a flip book.
- `f.run()` starts it: it runs `setup()` once, then `draw()` for every frame.

The lines that belong to `setup()` or `draw()` start with four spaces. The spaces are called the **indent**.

Because `draw()` runs again and again, the circle is drawn again each frame, where the mouse is now. That is
why it follows you. `f.background` paints over the last frame first. When it was only in `setup()`, nothing
painted over the old circles, so they left a trail.

## Your turn

Make a painting sketch: the background in `setup()`, and a small see-through circle in `draw()` that follows
the mouse.

## Next

**[Lesson 7: When something goes wrong →](07_errors.md)**

Look it up: [The sketch in the guide](../../guide/02_the_sketch.md) · [setup() once, draw() every frame, in the gallery](../../gallery/README.md#setup-once-draw-every-frame)
{: .fg-lookup }
