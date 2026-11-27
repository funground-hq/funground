<a id="live-values"></a>
# Live values

Part of the [API reference](../API.md).

These look like variables. Read them as `f.width`, `f.mouse_x` and so on. They always hold the current value, and you cannot set them.

<a id="live-delta_time"></a>
## `f.delta_time`

The seconds that the previous frame took.

It is a number, such as 0.016 at 60 frames a second. It is 0.0 in the first frame. It is updated once a frame. Use it to move at the same speed on any computer.

```py
x += 120 * f.delta_time
```

<a id="live-frame_count"></a>
## `f.frame_count`

How many frames have been completed since the sketch started.

It is a whole number. It is 0 during the first draw(), 1 during the second, and so on. It goes up by one after each draw().

```py
f.rotate(f.frame_count * 3)
```

<a id="live-ground"></a>
## `f.ground`

The canvas as an area, with its margins.

It is a read-only value, always up to date, like width. It is an Area, so it has left, top, right, bottom, width, height, cx and cy (the centre), and inset() and grid(). It also has margin, a tuple (top, right, bottom, left) from size(). It starts at (0, 0), so left and top are 0, and right and bottom are the canvas width and height. Its content is the area inside the margins: a value of the same kind, whose own margin is (0, 0, 0, 0) and whose own content is itself. With no margin, ground.content is ground. It follows size(), resize_canvas() and new_page(). The margin stays when the canvas changes size. Margins are a guide: drawing outside them is allowed. Inside a ``with f.layer(...)`` block it is still the canvas.

```py
f.size(400, 300, margin=20)
f.rect(f.ground.content.left, f.ground.content.top, f.ground.content.width, f.ground.content.height)
```

<a id="live-height"></a>
## `f.height`

The height of the canvas, in pixels.

It is a whole number, exactly what you gave to size(). It is 480 until you call size(). It changes with resize_canvas() and full_screen().

```py
f.line(0, f.height, f.width, 0)
```

<a id="live-is_key_pressed"></a>
## `f.is_key_pressed`

Whether any key is held down now.

It is True or False. It is updated before every call to draw(). It is always False with no window.

```py
if f.is_key_pressed:
    f.fill("gold")
```

<a id="live-is_mouse_pressed"></a>
## `f.is_mouse_pressed`

Whether a mouse button is held down now.

It is True or False. It is True while any of the first three mouse buttons is held. It is updated before every call to draw(). To act once when a click starts, define a mouse_pressed() function instead.

```py
if f.is_mouse_pressed:
    f.fill("tomato")
```

<a id="live-key"></a>
## `f.key`

The last key that was pressed or released.

It is a one-character string such as "a" or " ", or a name such as "left", "right", "up", "down", "enter" or "escape". It is None before any key has been used. It changes when a key goes down or up, and it stays after the key is let go. To ask whether a key is held right now, use key_down().

```py
if f.key == "r":
    f.background("white")
```

<a id="live-key_code"></a>
## `f.key_code`

The code of the last key that was pressed or released.

It is a whole number, or None before any key has been used. It changes at the same time as key. Most programs use key instead, which is easier to read.

```py
print(f.key_code)
```

<a id="live-mouse_button"></a>
## `f.mouse_button`

The last mouse button that was pressed or released.

It is the word "left", "center" or "right", or None before any button has been used. It changes when a button goes down or up, and it stays after the button is let go.

```py
if f.mouse_button == "right":
    f.background("white")
```

<a id="live-mouse_x"></a>
## `f.mouse_x`

The mouse's x position over the canvas, in pixels from the left edge.

It is a number. It is updated before every call to draw(). It is 0 with no window.

```py
f.circle(f.mouse_x, f.mouse_y, 30)
```

<a id="live-mouse_y"></a>
## `f.mouse_y`

The mouse's y position over the canvas, in pixels from the top edge.

It is a number. It is updated before every call to draw(). It is 0 with no window. The panel of controls below the canvas is not counted.

```py
f.circle(f.mouse_x, f.mouse_y, 30)
```

<a id="live-pixels"></a>
## `f.pixels`

The canvas pixels, after load_pixels().

It is a bytearray with red, green, blue and alpha (0 to 255, not premultiplied) for every pixel, row by row from the top left. The pixel at (x, y) starts at index (y * f.width + x) * 4. It is None until you call load_pixels(). Change the numbers in place, then call update_pixels(). Inside a ``with f.layer(...)`` block it holds the layer's pixels.

```py
f.load_pixels()
f.pixels[0] = 255
f.update_pixels()
```

<a id="live-pmouse_x"></a>
## `f.pmouse_x`

Where the mouse's x was in the previous frame, in pixels.

It is a number. It is updated before every call to draw(), together with mouse_x. Use it with mouse_x to draw a line that follows the mouse.

```py
f.line(f.pmouse_x, f.pmouse_y, f.mouse_x, f.mouse_y)
```

<a id="live-pmouse_y"></a>
## `f.pmouse_y`

Where the mouse's y was in the previous frame, in pixels.

It is a number. It is updated before every call to draw(), together with mouse_y.

```py
f.line(f.pmouse_x, f.pmouse_y, f.mouse_x, f.mouse_y)
```

<a id="live-width"></a>
## `f.width`

The width of the canvas, in pixels.

It is a whole number, exactly what you gave to size(). It is 640 until you call size(). It changes with resize_canvas() and full_screen(). On a high-resolution screen it is still the number you asked for.

```py
f.circle(f.width / 2, f.height / 2, 80)
```
