# Lesson 13: The mouse

*Python · 10 minutes*

**You will** run a sketch that follows your mouse, play with it, and then change how it answers the mouse.

**Open it:** [the sketch, `13_the_mouse.py`](../../../examples/lessons/code/13_the_mouse.py)

## Run it

Wait until the line at the top of Play says **Ready. Press Run.** Then press **Run**. Move the mouse over the
picture. Then hold a mouse button down, and let it go.
<!-- step run praise="It runs. Move the mouse over the picture, then hold a button down." -->

Then make the three changes beside the code, one at a time. Press Run after each one.

## Change it

1. Change `f.mouse_y` to `200`. How does the circle move now?
   <!-- step change anchor="f.circle(" old="f.mouse_y" praise="Now the circle only moves from side to side." -->
2. Change `60` to `f.mouse_x / 4`. Move the mouse from left to right. What happens to the size?
   <!-- step change anchor="f.circle(" old="60" praise="The circle grows as the mouse goes right." -->
3. Change `"seagreen"` to a colour you like. Press a button to see it.
   <!-- step change anchor="f.fill(" nth="2" old='"seagreen"' praise="Your colour shows while the button is down." -->

## How it works

Let's read the sketch from the top, the way Python does.

`setup()` runs once, when you press Run. It makes a canvas 640 wide and 400 tall.

`draw()` runs again and again, about 60 times every second. Each time, it draws one picture, called a **frame**:

1. `f.background("white")` paints the whole canvas white. That wipes away the circle from the frame before.
2. `f.fill("tomato")` picks tomato red for the circle.
3. `if f.is_mouse_pressed:` asks a question: is a mouse button down, right now? If the answer is yes, the line
   under it changes the colour to sea green.
4. `f.circle(f.mouse_x, f.mouse_y, 60)` draws the circle. Its x and y are where the mouse is, right now.

So in every frame, the circle is drawn wherever the mouse is at that moment. The frames come so fast that it looks
like one circle following your mouse.

## Why it works

`f.mouse_x` and `f.mouse_y` are numbers, like the 320 and 200 you typed in lesson 3. There is one difference:
funground changes them for you, every time the mouse moves. `f.is_mouse_pressed` is a yes or no, `True` or `False`,
that funground keeps up to date in the same way.

You can put `f.mouse_x` anywhere you could put a number. In this sketch it is a place. In change 2 you made it a
size. That is how a sketch listens to you.

## Your turn

Draw a second circle at `640 - f.mouse_x`. Which way does it move when the mouse moves?

## Next

**[Lesson 14: Keys →](14_keys.md)**

Look it up: [Interaction in the guide](../../guide/10_interaction.md) · [Follow the mouse, in the gallery](../../gallery/README.md#follow-the-mouse)
{: .fg-lookup }
