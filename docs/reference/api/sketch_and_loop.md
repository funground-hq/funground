<a id="sketch-and-loop"></a>
# Sketch and loop

Part of the [API reference](../API.md).

<a id="fn-size"></a>
## `f.size`

```py
f.size(width: 'int | CONSTANTS.PAGE | str', height: 'int | None' = None, *, title: 'str' = 'funground', fps: 'int | None' = None, margin: 'float | tuple' = 0, landscape: 'bool' = False) -> 'None'
```

Create the canvas, or change its size.

Call it once, at the start of setup(). In an animated sketch it opens the window. In a script (a file with no draw()) it makes a canvas with no window; use show() to look at it. If setup() never calls size(), run() opens a 640 by 480 window for you. Instead of numbers you can give a page name, such as size("A4") (see page_size). The margin is a guide for your drawing: read it back with f.ground.content, or use grid(). It does not clip anything.

| Argument | Meaning |
|---|---|
| `width` | the canvas width in pixels (above 0), or a page name such as "A4". |
| `height` | the canvas height in pixels (above 0). Leave it out when width is a page name. |
| `title` | the text in the window's title bar. The default is "funground". |
| `fps` | the target frames per second, above 0. The default None keeps the current rate: 60 to begin with, or the one run(fps=...) gives, which wins over this one. |
| `margin` | the space kept free around the edge. One number is used on all four sides. A tuple of four numbers is (top, right, bottom, left). The default is 0. It stays when the canvas changes size or a new page starts. |
| `landscape` | True turns a named page on its side, as in size("A4", landscape=True). The default is False. It only goes with a page name. |

**Raises.**

- `ValueError`: the width, height or fps is 0 or less, a page name has a height, the name is unknown, a margin is negative, or the margins leave no room.

```py
import funground as f

f.size("A4", margin=f.mm(15))    # a sheet of paper with a 15 mm margin
f.background("white")
c = f.ground.content
f.rect(c.left, c.top, c.width, c.height)
```

See also: [`ground`](ground.md#fn-ground), [`grid`](ground.md#fn-grid), [`run`](#fn-run), [`resize_canvas`](#fn-resize_canvas), [`full_screen`](#fn-full_screen), [`page_size`](motion_and_pages.md#fn-page_size).

<a id="fn-resize_canvas"></a>
## `f.resize_canvas`

```py
f.resize_canvas(width: 'int', height: 'int') -> 'None'
```

Change the canvas size while the sketch runs.

f.width and f.height follow the new size.

| Argument | Meaning |
|---|---|
| `width`, `height` | the new size in pixels. |

```py
import funground as f

f.size(400, 300)

def draw():
    f.background("white")
    if f.frame_count == 3:
        f.resize_canvas(200, 150)    # f.width and f.height follow
    f.circle(f.width / 2, f.height / 2, f.height * 0.8)

f.run()
```

See also: [`size`](#fn-size), [`full_screen`](#fn-full_screen).

<a id="fn-full_screen"></a>
## `f.full_screen`

```py
f.full_screen() -> 'None'
```

Fill the whole screen with the canvas.

Use it instead of size(), in setup(). f.width and f.height become the screen's size. Escape still ends the sketch. In a script it makes the canvas the screen's size, and show() then shows it full screen.

```py
import funground as f

def setup():
    f.full_screen()    # used instead of f.size()

def draw():
    f.background("navy")
    f.fill("gold")
    f.circle(f.width / 2, f.height / 2, f.height / 2)

f.run()
```

See also: [`size`](#fn-size), [`resize_canvas`](#fn-resize_canvas).

<a id="fn-run"></a>
## `f.run`

```py
f.run(*, fps: 'int | None' = None, max_frames: 'int | None' = None) -> 'None'
```

Start the sketch: call setup() once, then draw() again and again.

Put it as the last line of your file. It finds the functions called setup() and draw() in your file, so you do not pass them in. setup() is optional. draw() is required. The window closes with its close button, the Escape key or stop().

| Argument | Meaning |
|---|---|
| `fps` | the frames per second, replacing the one given to size(). The default None keeps it. |
| `max_frames` | stop by itself after this many frames. The default None runs until the window closes. It is mostly for tests and for runs with no window. |

**Raises.**

- `RuntimeError`: f.run() cannot find the file that called it, or the file mixes the script style with run().

```py
import funground as f

f.size(400, 300)
x = 0

def draw():
    global x
    f.background("white")
    f.circle(x, 150, 40)
    x = (x + 4) % f.width

f.run(max_frames=300)    # stops by itself after 300 frames
```

See also: [`size`](#fn-size), [`stop`](#fn-stop), [`no_loop`](#fn-no_loop).

<a id="fn-loop"></a>
## `f.loop`

```py
f.loop() -> 'None'
```

Call draw() every frame again, after no_loop().

See also: [`no_loop`](#fn-no_loop), [`redraw`](#fn-redraw).

<a id="fn-no_loop"></a>
## `f.no_loop`

```py
f.no_loop() -> 'None'
```

Stop calling draw() every frame. The window stays open.

draw() still runs once at the start, and after redraw(). Use loop() to start again.

```py
import funground as f

f.size(400, 300)

def draw():
    f.background("white")
    f.circle(200, 150, 100)
    f.no_loop()    # draw() runs once and then waits

f.run()
```

See also: [`loop`](#fn-loop), [`redraw`](#fn-redraw), [`is_looping`](#fn-is_looping).

<a id="fn-redraw"></a>
## `f.redraw`

```py
f.redraw() -> 'None'
```

Call draw() once more.

Use it, for example, after a key press when the sketch is not looping.

```py
import funground as f

f.size(400, 300)
count = 1

def setup():
    f.no_loop()    # draw only when asked

def draw():
    f.background("white")
    for i in range(count):
        f.circle(40 + i * 50, 150, 20)

def key_pressed():
    global count
    count += 1
    f.redraw()    # draw once more now

f.run()
```

See also: [`no_loop`](#fn-no_loop), [`loop`](#fn-loop).

<a id="fn-is_looping"></a>
## `f.is_looping`

```py
f.is_looping() -> 'bool'
```

Return whether draw() is called every frame.

**Returns.** True while the sketch is looping. False after no_loop().

See also: [`no_loop`](#fn-no_loop), [`loop`](#fn-loop).

<a id="fn-exit"></a>
## `f.exit`

```py
f.exit() -> 'None'
```

End the sketch after this frame.

It is the same as stop(). It shadows Python's own exit() only inside funground.

```py
import funground as f

f.size(400, 300)

def draw():
    f.background("white")
    f.circle(f.frame_count * 20, 150, 30)
    if f.frame_count == 5:
        f.exit()    # the window closes after this frame

f.run()
```

See also: [`stop`](#fn-stop).

<a id="fn-stop"></a>
## `f.stop`

```py
f.stop() -> 'None'
```

Ask the sketch to stop.

The sketch ends after the current frame. It is the same as exit().

```py
import funground as f

f.size(400, 300)

def draw():
    f.background("white")
    f.rect(10, 10, f.frame_count * 3, 40)
    if f.frame_count > 6:
        f.stop()    # the sketch ends after this frame

f.run()
```

See also: [`exit`](#fn-exit), [`run`](#fn-run), [`no_loop`](#fn-no_loop).

<a id="fn-frame_rate"></a>
## `f.frame_rate`

```py
f.frame_rate() -> 'float'
```

Return the frames per second that the sketch is really achieving.

The number is smoothed over a few frames. It is 0.0 until the second frame.

**Returns.** A number of frames a second.

```py
import funground as f

f.size(400, 300)

def draw():
    f.background("white")
    f.fill("black")
    f.text(round(f.frame_rate()), 20, 40)    # frames per second now

f.run()
```

See also: [`size`](#fn-size), [`millis`](time.md#fn-millis).

<a id="fn-show"></a>
## `f.show`

```py
f.show() -> 'None'
```

Open a window on what a script has drawn, and wait until it is closed.

This is for the script style (a file with no draw()). Call size() first. The window also closes with the Escape key. With a document of several pages, the arrow keys turn the pages. With no window (FUNGROUND_HEADLESS=1) it returns at once.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.circle(200, 150, 100)
f.show()    # opens a window on the drawing
```

See also: [`size`](#fn-size), [`new_page`](motion_and_pages.md#fn-new_page), [`save`](saving.md#fn-save).

<a id="fn-smooth"></a>
## `f.smooth`

```py
f.smooth() -> 'None'
```

Draw smooth (anti-aliased) edges again.

This is the start. Use it after no_smooth().

See also: [`no_smooth`](#fn-no_smooth).

<a id="fn-no_smooth"></a>
## `f.no_smooth`

```py
f.no_smooth() -> 'None'
```

Draw hard, pixel-sharp edges from now on.

There is no anti-aliasing, which suits pixel art. It is a setting of the sketch, so pop() does not undo it. Use smooth() to go back.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.no_smooth()    # hard edges, no softening
f.circle(200, 150, 100)
```

See also: [`smooth`](#fn-smooth).
