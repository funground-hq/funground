<a id="cls-Picture"></a>
# `Picture`

Part of the [API reference](../API.md).

```py
Picture(width: 'int', height: 'int', backing_scale: 'float', name: 'str') -> 'None'
```

A surface that you can draw on and then draw onto the canvas, save, copy or use as a mask.

You get one from f.create_graphics(width, height) (an empty, see-through canvas), f.layer(name) (a
layer that sits over the canvas), f.load_image(path) (a picture file), f.load_svg(path) (a vector
file), f.get(x, y, w, h) (a copy of part of the canvas) and sound.spectrogram() (a picture of a sound).

A picture has its own state and its own transform, and nothing about it is cleared between frames. It
starts see-through. Draw on it with the same commands as f.: fill, stroke, circle, rect, line, text,
push, pop, translate, rotate, scale, begin_shape, path, clip, background, clear, get, set, filter and
so on. For example, g.circle(50, 50, 20) draws on the picture g. Window-only commands such as size(),
run() and cursor(), and plain helpers such as random() and noise(), are not on a picture.

The picture's width and height, in pixels, are g.width and g.height. Its name is g.name.

A layer made by f.layer() is a picture too. Use it with with: everything drawn inside the block goes to
the layer.

```py
import funground as f

f.size(400, 300)
f.background("white")
g = f.create_graphics(100, 100)
g.fill("tomato")
g.circle(50, 50, 80)
f.image(g, 10, 10)
f.image(g, 140, 10, 50, 50)    # the same picture, smaller
```

<a id="cls-Picture-copy"></a>
## `Picture.copy`

```py
Picture.copy() -> "'Picture'"
```

Make a new picture with the same pixels and drawing history.

Changing one picture never changes the other. The copy starts with the default drawing state and
transform, like any new picture.

**Returns.** a new Picture.

```py
import funground as f

f.size(400, 300)
f.background("white")
g = f.create_graphics(100, 100)
g.fill("tomato")
g.circle(50, 50, 80)
h = g.copy()
h.background("black")    # g is not changed
f.image(g, 20, 20)
f.image(h, 140, 20)
```

See also: [`resize`](#cls-Picture-resize), [`mask`](#cls-Picture-mask).

<a id="cls-Picture-from_pixels"></a>
## `Picture.from_pixels`

```py
Picture.from_pixels(width: 'int', height: 'int', bgra: 'bytes', name: 'str') -> "'Picture'"
```

Make a picture from decoded image pixels.

f.load_image() uses it. You do not need to call it.

| Argument | Meaning |
|---|---|
| `width`, `height` | the size of the image in pixels. |
| `bgra` | the pixels as bytes: blue, green, red and alpha for each pixel, with the colour already multiplied by the alpha. |
| `name` | the name for the picture. |

**Returns.** a new Picture whose scale is 1.

**Raises.**

- `RuntimeError`: if bgra is not the right length for the size.

See also: [`copy`](#cls-Picture-copy).

<a id="cls-Picture-image"></a>
## `Picture.image`

```py
Picture.image(picture: "'Picture'", x: 'float', y: 'float', width: 'float | None' = None, height: 'float | None' = None, sx: 'float | None' = None, sy: 'float | None' = None, sw: 'float | None' = None, sh: 'float | None' = None) -> 'None'
```

Draw another picture onto this one, the same as f.image() does on the canvas.

You can give a box to fit it in, and a part of the picture to use. It uses this picture's current
transform, clip, blend mode and opacity.

| Argument | Meaning |
|---|---|
| `picture` | the Picture to draw. It cannot be this picture. |
| `x`, `y` | where to put it (the top left corner, unless image_mode() says otherwise). |
| `width`, `height` | the size to draw it, in pixels. They are the picture's own size if left out. |
| `sx`, `sy`, `sw`, `sh` | the part of the picture to use, as a box in its own pixels. Give all four or none. |

**Raises.**

- `TypeError`: if picture is not a Picture.
- `ValueError`: if picture is this picture, if only some of sx, sy, sw and sh are given, or if sw or sh is 0 or less.

```py
import funground as f

f.size(400, 300)
g = f.create_graphics(200, 200)
g.background("white")
stamp = f.create_graphics(40, 40)
stamp.fill("gold")
stamp.circle(20, 20, 36)
g.image(stamp, 50, 50)    # a small picture drawn on a bigger one
f.image(g, 100, 50)
```

See also: [`copy`](#cls-Picture-copy), [`save`](#cls-Picture-save).

<a id="cls-Picture-mask"></a>
## `Picture.mask`

```py
Picture.mask(other: "'Picture'") -> 'None'
```

Make this picture see-through where another picture is see-through, in place.

Each pixel's alpha is multiplied by the alpha of the other picture, which is scaled to this picture's
size first. Only how see-through the mask is matters, not its colours. Draw a shape on a see-through picture to use it as a stencil.

| Argument | Meaning |
|---|---|
| `other` | the Picture to use as the mask. |

**Raises.**

- `TypeError`: if other is not a Picture.

```py
import funground as f

f.size(400, 300)
f.background("white")
photo = f.load_image("photo.jpg")    # a file next to your sketch
stencil = f.create_graphics(photo.width, photo.height)
stencil.circle(photo.width / 2, photo.height / 2, photo.height)
photo.mask(stencil)    # now it is a circle
f.image(photo, 100, 50)
```

See also: [`copy`](#cls-Picture-copy), [`image`](#cls-Picture-image).

<a id="cls-Picture-outline"></a>
## `Picture.outline`

<p class="fg-since">Since 0.2.</p>

```py
Picture.outline(points: 'int' = 80) -> 'list[tuple[float, float]]'
```

Give the border of the part you can see as a list of points, to draw, drag and clip with.

The part is the largest connected group of pixels that are more than half opaque, so use it after
remove_background or remove_color, best with tidy=True. The points are spread evenly along the border,
in order round the part, in pixels of this picture. Pass the list to f.path().polygon() to draw it, or
make a path of it for f.clip(). Move a point and the shape changes. A picture with nothing to see gives
an empty list. The picture is not changed.

| Argument | Meaning |
|---|---|
| `points` | the most points to give, a whole number of 3 or more. It is 80 at first. A small shape may give fewer. |

**Returns.** A list of (x, y) tuples.

**Raises.**

- `ValueError`: if points is not a whole number of 3 or more.

```py
import funground as f

f.size(400, 300)
f.background("white")
g = f.create_graphics(100, 100)
g.fill("tomato")
g.circle(50, 50, 60)
shape = g.outline(points=12)    # 12 points round the circle
f.translate(150, 100)
f.draw_path(f.path().polygon(shape))
```

See also: [`remove_background`](#cls-Picture-remove_background), [`remove_color`](#cls-Picture-remove_color), [`mask`](#cls-Picture-mask).

<a id="cls-Picture-pixels"></a>
## `Picture.pixels`

```py
Picture.pixels  # property
```

The colour of every pixel, after load_pixels().

It is a list of numbers, four for each pixel (red, green, blue, alpha, each from 0 to 255), row by row
from the top left. Change the numbers, then call update_pixels() to put them back on the picture.

**Returns.** the numbers, or None before g.load_pixels() has been called.

```py
import funground as f

f.size(400, 300)
f.background("white")
g = f.create_graphics(10, 10)
g.background("white")
g.load_pixels()
g.pixels[0] = 0    # no red in the first pixel
g.update_pixels()
f.image(g, 100, 100, 100, 100)    # drawn bigger
```

See also: [`copy`](#cls-Picture-copy), [`mask`](#cls-Picture-mask).

<a id="cls-Picture-remove_background"></a>
## `Picture.remove_background`

<p class="fg-since">Since 0.2.</p>

```py
Picture.remove_background(empty: "'Picture'", tolerance: 'int' = 30, tidy: 'bool' = False, at: 'tuple[float, float] | None' = None) -> 'None'
```

Make every pixel that looks the same as an empty picture see-through, in place.

Take a picture of the room with nobody in it, then compare each new picture with it. A pixel is the
same when its red, green and blue each differ from the same pixel of the empty picture by at most the
tolerance. What is left is whatever changed, such as you. Pixels that are kept are not changed. The
drawing history is dropped.

A camera leaves specks (bits of the room that changed) and holes (bits of you that look like the room).
With tidy=True only one connected part is kept, the largest, and its holes are filled with the picture's
own colours. With at=(x, y), a point on you, the part that contains that point is kept instead.

| Argument | Meaning |
|---|---|
| `empty` | a Picture of the same size, showing only the background. |
| `tolerance` | how different a pixel may be and still count as the same, from 0 to 255. It is 30 at first. A camera flickers a little, so 0 rarely works. |
| `tidy` | True to keep one connected part and fill its holes. It is False at first. |
| `at` | a point (x, y) on the part to keep, in pixels of this picture. It implies tidy=True. It is None at first. |

**Returns.** None. The picture itself is changed.

**Raises.**

- `TypeError`: if empty is not a Picture, or if tidy is not True or False.
- `ValueError`: if the tolerance is not a whole number from 0 to 255, if empty has a different size, or if at is not a point, is outside the picture, or is on a pixel that is see-through after the removal.

```py
import funground as f

f.size(400, 300)
f.background("white")
empty = f.create_graphics(100, 100)
empty.background("navy")
now = empty.copy()
now.fill("gold")
now.circle(50, 50, 40)
now.remove_background(empty)    # only the gold circle is left
f.image(now, 150, 100)
```

See also: [`remove_color`](#cls-Picture-remove_color), [`mask`](#cls-Picture-mask), [`filter`](pixels_and_filters.md#fn-filter).

<a id="cls-Picture-remove_color"></a>
## `Picture.remove_color`

<p class="fg-since">Since 0.2.</p>

```py
Picture.remove_color(color: 'Any', tolerance: 'int' = 40, tidy: 'bool' = False, at: 'tuple[float, float] | None' = None) -> 'None'
```

Make every pixel that is close to a colour see-through, in place.

A pixel is close when its red, green and blue each differ from the colour by at most the tolerance.
Draw something behind the picture and it shows through. Use it with a green cloth, a blue wall or a
flat background. Pixels that are kept are not changed, and pixels that are already see-through stay
see-through. The drawing history is dropped.

The cut-out can leave specks (bits of the background that look like you) and holes (bits of you that look
like the background). With tidy=True only one connected part is kept, the largest, and its holes are filled
with the picture's own colours. With at=(x, y) the part that contains that point is kept instead.

| Argument | Meaning |
|---|---|
| `color` | the colour to remove, in one argument: a name, a hex string, a grey number or (red, green, blue), read as fill() reads it. |
| `tolerance` | how different a colour may be and still go, from 0 (exactly this colour) to 255 (every colour). It is 40 at first. |
| `tidy` | True to keep one connected part and fill its holes. It is False at first. |
| `at` | a point (x, y) on the part to keep, in pixels of this picture. It implies tidy=True. It is None at first. |

**Returns.** None. The picture itself is changed.

**Raises.**

- `TypeError`: if tidy is not True or False.
- `ValueError`: if the tolerance is not a whole number from 0 to 255, or if at is not a point, is outside the picture, or is on a pixel that is see-through after the removal.

```py
import funground as f

f.size(400, 300)
f.background("white")
g = f.create_graphics(100, 100)
g.background("lime")
g.fill("tomato")
g.circle(50, 50, 60)
g.remove_color("lime", tolerance=60)    # only the red circle is left
f.image(g, 150, 100)
```

See also: [`remove_background`](#cls-Picture-remove_background), [`mask`](#cls-Picture-mask), [`filter`](pixels_and_filters.md#fn-filter).

<a id="cls-Picture-resize"></a>
## `Picture.resize`

```py
Picture.resize(width: 'int', height: 'int') -> 'None'
```

Change the size of the picture, in place, scaling its pixels smoothly.

Put a 0 for one side to keep the shape of the picture. The drawing history is dropped. The transform,
the clip and any open push() start again.

| Argument | Meaning |
|---|---|
| `width`, `height` | the new size in pixels, whole numbers. One of them may be 0 to keep the shape. Both may not be 0. |

**Raises.**

- `ValueError`: if a side is not a whole number, is negative, or both are 0.

```py
import funground as f

f.size(400, 300)
photo = f.load_image("photo.jpg")    # a file next to your sketch
photo.resize(200, 0)    # 200 wide, with the height to match
f.image(photo, 0, 0)
```

See also: [`copy`](#cls-Picture-copy), [`mask`](#cls-Picture-mask).

<a id="cls-Picture-save"></a>
## `Picture.save`

```py
Picture.save(path: 'str', *, text: 'CONSTANTS.SAVE_TEXT' = 'live') -> 'None'
```

Write the picture to a file straight away.

The file type comes from the name. A PNG file gets the picture's pixels. A PDF or SVG file replays the
drawing as shapes when it can. It cannot when the picture drew more than 10 000 things since its last
opaque background or clear, or when its pixels were changed directly. Then the pixels are put in the
file as an image instead, so saving never fails for being too big. A DXF file holds only the lines, in
millimetres, for a laser cutter (as f.save() says); it has no pixels to fall back on, so then it is an
error.

| Argument | Meaning |
|---|---|
| `path` | the file name, such as "art.png", "art.pdf", "art.svg" or "box.dxf". |
| `text` | for PDF and SVG files only. "live" keeps text as text. "shapes" draws every letter as a shape. It is "live" at first. |

```py
import funground as f

f.size(400, 300)
f.background("white")
g = f.create_graphics(200, 200)
g.fill("tomato")
g.circle(100, 100, 150)
g.save("circle.png")    # writes a new file
f.image(g, 100, 50)
```

See also: [`copy`](#cls-Picture-copy), [`image`](#cls-Picture-image).
