<a id="pixels-and-filters"></a>
# Pixels and filters

Part of the [API reference](../API.md).

<a id="fn-get"></a>
## `f.get`

```py
f.get(x: float, y: float, w: float | None = None, h: float | None = None) -> Color | Picture
```

Read a pixel, or copy a region of the canvas.

It sees what has been drawn so far, this frame included. Outside the canvas is transparent. Coordinates are rounded down. On a high-resolution screen it reads the top-left real pixel of a logical one.

| Argument | Meaning |
|---|---|
| `x`, `y` | the pixel, or the top-left corner of the region. |
| `w`, `h` | the size of the region. Give both to copy a region. Leave them out (None) to read one pixel. |

**Returns.** With no w and h: a colour with .red, .green, .blue and .alpha. With w and h: a new Picture copied from that region.

```py
import funground as f

f.size(400, 300)
f.background("tomato")
c = f.get(10, 20)    # the colour of one pixel
part = f.get(0, 0, 50, 50)    # a piece, as a picture
print(c.red, part.width)
```

See also: [`set`](#fn-set), [`load_pixels`](#fn-load_pixels), [`image`](images_and_svg.md#fn-image).

<a id="fn-set"></a>
## `f.set`

```py
f.set(x: float, y: float, color: Any, *more: float) -> None
```

Make one pixel exactly one colour.

Fill, stroke, transform, clip, tint, opacity and blend mode do not apply. Outside the canvas, nothing happens.

The colour of the pixel can be written in these ways:

- A name: `f.set(10, 20, "gold")`.
- A hex string: `f.set(10, 20, "#F05A45")`.
- One number, a grey: `f.set(10, 20, 200)`. 0 is black and 255 is white.
- Two numbers, a grey and how see-through it is: `f.set(10, 20, 200, 128)`. 255 is solid and 0 is invisible.
- Three numbers, red, green and blue: `f.set(10, 20, 255, 99, 71)`.
- Four numbers, red, green, blue and how see-through: `f.set(10, 20, 255, 99, 71, 128)`.
- A tuple of three or four numbers: `f.set(10, 20, (255, 99, 71))`.
- A colour from `f.color()`: `f.set(10, 20, f.color("tomato"))`.

The numbers follow the colour mode (see color_mode()). The examples above are for the start mode, where each number goes from 0 to 255. Only numbers can be followed by more numbers. A name, a hex string or a colour followed by more numbers is an error.

| Argument | Meaning |
|---|---|
| `x`, `y` | the pixel. |
| `color` | the colour of the pixel, written in any of the ways above. A gradient is not allowed. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.set(10, 20, "red")    # one pixel
f.set(11, 20, "red")
f.set(12, 20, "red")
```

See also: [`get`](#fn-get), [`update_pixels`](#fn-update_pixels).

<a id="fn-set_pixel"></a>
## `f.set_pixel`

```py
f.set_pixel(x: float, y: float, color: Any, *more: float) -> None
```

Make one pixel exactly one colour: the same as set().

This name also works after from funground import *, where set is Python's own set() (D-088). Fill, stroke, transform, clip, tint, opacity and blend mode do not apply. Outside the canvas, nothing happens.

The colour of the pixel can be written in these ways:

- A name: `f.set_pixel(10, 20, "gold")`.
- A hex string: `f.set_pixel(10, 20, "#F05A45")`.
- One number, a grey: `f.set_pixel(10, 20, 200)`. 0 is black and 255 is white.
- Two numbers, a grey and how see-through it is: `f.set_pixel(10, 20, 200, 128)`. 255 is solid and 0 is invisible.
- Three numbers, red, green and blue: `f.set_pixel(10, 20, 255, 99, 71)`.
- Four numbers, red, green, blue and how see-through: `f.set_pixel(10, 20, 255, 99, 71, 128)`.
- A tuple of three or four numbers: `f.set_pixel(10, 20, (255, 99, 71))`.
- A colour from `f.color()`: `f.set_pixel(10, 20, f.color("tomato"))`.

The numbers follow the colour mode (see color_mode()). The examples above are for the start mode, where each number goes from 0 to 255. Only numbers can be followed by more numbers. A name, a hex string or a colour followed by more numbers is an error.

| Argument | Meaning |
|---|---|
| `x`, `y` | the pixel. |
| `color` | the colour of the pixel, written in any of the ways above. A gradient is not allowed. |

```py
import funground as f

f.size(400, 300)
f.background("white")
for x in range(10, 60):
    f.set_pixel(x, 20, "red")
```

See also: [`set`](#fn-set), [`get`](#fn-get), [`update_pixels`](#fn-update_pixels).

<a id="fn-load_pixels"></a>
## `f.load_pixels`

```py
f.load_pixels() -> None
```

Copy the canvas into f.pixels.

f.pixels is then a bytearray with red, green, blue and alpha (0 to 255, not premultiplied) for every pixel, row by row from the top left. The pixel at (x, y) starts at index (y * f.width + x) * 4. Change the numbers in place, then call update_pixels(). A Python loop over a whole 640 by 400 canvas takes seconds.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.load_pixels()
for x in range(100):
    f.pixels[(20 * f.width + x) * 4 + 1] = 0    # no green in 100 pixels: they turn pink
f.update_pixels()
```

See also: [`update_pixels`](#fn-update_pixels), [`get`](#fn-get), [`set`](#fn-set).

<a id="fn-update_pixels"></a>
## `f.update_pixels`

```py
f.update_pixels() -> None
```

Write f.pixels back onto the canvas.

It works like a set() of every pixel.

**Raises.**

- `RuntimeError`: load_pixels() was not called first.

See also: [`load_pixels`](#fn-load_pixels), [`set`](#fn-set).

<a id="fn-filter"></a>
## `f.filter`

```py
f.filter(kind: CONSTANTS.FILTER, value: float | None = None) -> None
```

Change everything drawn so far, in place.

Alpha is kept, except by "opaque". "posterize", "erode" and "dilate" are faster with funground[extras] installed, but the result is the same.

| Argument | Meaning |
|---|---|
| `kind` | "threshold", "gray", "opaque", "invert", "blur", "posterize", "erode", "dilate" or "edges". |
| `value` | for "threshold", a level from 0 to 1 (default 0.5). For "blur", a radius in pixels (default 1). For "posterize", the number of levels, 2 to 255 (required). The others take none. |

**The words for `kind`.**

| Word | What it does |
|---|---|
| `"threshold"` | Every pixel becomes black or white: white where its brightness is above the value (0 to 1, default 0.5). |
| `"gray"` | Every pixel becomes the grey of its brightness: a black-and-white picture. |
| `"opaque"` | Makes every pixel fully opaque, removing any see-through parts. |
| `"invert"` | Every colour becomes its opposite, like a photographic negative: black and white swap, red becomes cyan. |
| `"blur"` | Softens the picture; the value is the radius in pixels (default 1). Larger is blurrier. |
| `"posterize"` | Each colour channel keeps only that many levels (2 to 255, required), giving flat bands of colour like a screen print. |
| `"erode"` | Each pixel takes the darkest colour around it: dark shapes grow, light ones shrink and thin lines of light vanish. |
| `"dilate"` | Each pixel takes the lightest colour around it: light shapes grow, dark ones shrink. |
| `"edges"` | The outlines: white where the brightness changes, black where it stays the same, like a line drawing of the picture. (Since 0.2.) |

**Raises.**

- `ValueError`: the kind is unknown, or the value is out of range.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.circle(200, 150, 140)
f.filter("blur", 3)
```

See also: [`get`](#fn-get), [`create_graphics`](pictures_and_layers.md#fn-create_graphics).

<a id="fn-apply_filter"></a>
## `f.apply_filter`

```py
f.apply_filter(kind: CONSTANTS.FILTER, value: float | None = None) -> None
```

Change everything drawn so far, in place: the same as filter().

This name also works after from funground import *, where filter is Python's own filter() (D-088). Alpha is kept, except by "opaque".

| Argument | Meaning |
|---|---|
| `kind` | "threshold", "gray", "opaque", "invert", "blur", "posterize", "erode", "dilate" or "edges". |
| `value` | for "threshold", a level from 0 to 1 (default 0.5). For "blur", a radius in pixels (default 1). For "posterize", the number of levels, 2 to 255 (required). The others take none. |

**The words for `kind`.**

| Word | What it does |
|---|---|
| `"threshold"` | Every pixel becomes black or white: white where its brightness is above the value (0 to 1, default 0.5). |
| `"gray"` | Every pixel becomes the grey of its brightness: a black-and-white picture. |
| `"opaque"` | Makes every pixel fully opaque, removing any see-through parts. |
| `"invert"` | Every colour becomes its opposite, like a photographic negative: black and white swap, red becomes cyan. |
| `"blur"` | Softens the picture; the value is the radius in pixels (default 1). Larger is blurrier. |
| `"posterize"` | Each colour channel keeps only that many levels (2 to 255, required), giving flat bands of colour like a screen print. |
| `"erode"` | Each pixel takes the darkest colour around it: dark shapes grow, light ones shrink and thin lines of light vanish. |
| `"dilate"` | Each pixel takes the lightest colour around it: light shapes grow, dark ones shrink. |
| `"edges"` | The outlines: white where the brightness changes, black where it stays the same, like a line drawing of the picture. (Since 0.2.) |

**Raises.**

- `ValueError`: the kind is unknown, or the value is out of range.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.circle(200, 150, 140)
f.apply_filter("blur", 3)
```

See also: [`filter`](#fn-filter), [`get`](#fn-get), [`create_graphics`](pictures_and_layers.md#fn-create_graphics).
