# Lesson 13: The mouse

*Python · 10 minutes*

**You will make** a circle that follows the mouse and changes colour when you press a button.

**Open it:** [the sketch, `13_the_mouse.py`](../../../examples/lessons/code/13_the_mouse.py)

## Change it

Press Run after each change. Then move the mouse over the picture, and press a button.

1. Change `f.mouse_y` to `200`. How does the circle move now?
   <!-- step change anchor="f.circle(" old="f.mouse_y" praise="Now the circle only moves from side to side." -->
2. Change `60` to `f.mouse_x / 4`. Move the mouse from left to right. What happens to the size?
   <!-- step change anchor="f.circle(" old="60" praise="The circle grows as the mouse goes right." -->
3. Change `"seagreen"` to a colour you like. Press a button to see it.
   <!-- step change anchor="f.fill(" nth="2" old='"seagreen"' praise="Your colour shows while the button is down." -->

## Why it works

funground keeps a few values up to date for you, all the time.

- `f.mouse_x` and `f.mouse_y` are where the mouse is, in the canvas's x and y from lesson 3.
- `f.is_mouse_pressed` is `True` while a button is held down, and `False` when it is not.

`draw()` runs again and again, so in each frame the circle is drawn wherever the mouse is now. `f.background`
wipes the old circle first. That is why only one circle shows.

The `if` from lesson 9 picks the colour. The fill is `"tomato"`, unless a button is down. Then it is `"seagreen"`.

## Your turn

Draw a second circle at `640 - f.mouse_x`. Which way does it move when the mouse moves?

## Next

**[Lesson 14: Keys →](14_keys.md)**

Look it up: [Interaction in the guide](../../guide/10_interaction.md) · [Follow the mouse, in the gallery](../../gallery/README.md#follow-the-mouse)
{: .fg-lookup }
