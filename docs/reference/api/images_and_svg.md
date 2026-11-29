<a id="images-and-svg"></a>
# Images and SVG

Part of the [API reference](../API.md).

<a id="fn-image"></a>
## `f.image`

```py
f.image(picture: 'Picture | FrameSource', x: 'float', y: 'float', width: 'float | None' = None, height: 'float | None' = None, sx: 'float | None' = None, sy: 'float | None' = None, sw: 'float | None' = None, sh: 'float | None' = None) -> 'None'
```

Draw a picture.

It is drawn as it is at this moment: later drawing on the picture does not change what was placed. image_mode() changes how x, y, width and height are read. tint() colours it.

| Argument | Meaning |
|---|---|
| `picture` | a Picture, from load_image(), load_svg(), create_graphics(), get() or sound.spectrogram(), or a camera from camera.open(). A camera draws its latest frame, and nothing before the first one arrives. |
| `x`, `y` | where to put it, by default the top-left corner. |
| `width`, `height` | the size to stretch it to. The default None uses the picture's own size. |
| `sx`, `sy`, `sw`, `sh` | give all four to draw only that part of the picture (in its own pixels) into the box. A part that reaches outside the picture is clipped and keeps its place. sw and sh must be above 0. |

**Raises.**

- `ValueError`: only some of sx, sy, sw and sh were given, or sw or sh is not above 0.

```py
import funground as f

f.size(400, 300)
photo = f.load_image("photo.jpg")
f.image(photo, 0, 0)
f.image(photo, 200, 150, 100, 75, 40, 30, 50, 40)    # a piece of it, drawn bigger or smaller
```

See also: [`load_image`](#fn-load_image), [`create_graphics`](pictures_and_layers.md#fn-create_graphics), [`image_mode`](#fn-image_mode), [`tint`](fill_and_stroke.md#fn-tint).

<a id="fn-image_mode"></a>
## `f.image_mode`

```py
f.image_mode(mode: 'CONSTANTS.MODE') -> 'None'
```

Choose how image() reads its numbers.

The choice is saved by push() and brought back by pop().

| Argument | Meaning |
|---|---|
| `mode` | "corner" (the default: x, y is the top-left corner), "center" (x, y is the middle) or "corners" (x, y and the opposite corner; it needs a width and height). |

**Raises.**

- `ValueError`: the mode is not one of those words.

```py
import funground as f

f.size(400, 300)
photo = f.load_image("photo.jpg")
f.image_mode("center")    # x and y now name the middle
f.image(photo, 200, 150)
```

See also: [`image`](#fn-image), [`rect_mode`](shapes.md#fn-rect_mode).

<a id="fn-load_image"></a>
## `f.load_image`

```py
f.load_image(path: 'str') -> 'Picture'
```

Read an image file and return it as a picture.

Draw it with image(). A relative path is looked for next to your sketch file first, then in the current folder. Photos from phones are turned the right way up. Transparency is kept. You can draw on the picture like any other.

| Argument | Meaning |
|---|---|
| `path` | the file name: PNG, JPEG, GIF, BMP, TGA and others. |

**Returns.** A Picture, with width and height in pixels.

**Raises.**

- `FileNotFoundError`: the file is not found in either place.
- `ValueError`: the file is not an image.

```py
import funground as f

f.size(400, 300)
photo = f.load_image("photo.jpg")    # a file next to your sketch
f.image(photo, 0, 0)
```

See also: [`image`](#fn-image), [`load_svg`](#fn-load_svg), [`create_graphics`](pictures_and_layers.md#fn-create_graphics).

<a id="fn-load_svg"></a>
## `f.load_svg`

```py
f.load_svg(path: 'str') -> 'Picture'
```

Read an SVG file and return a picture of its shapes.

It stays sharp at any size, and stays vector in a saved PDF or SVG. The size is the file's width and height (96 to the inch), or its viewBox. It reads paths, rect, circle, ellipse, line, polyline, polygon, groups, use, transforms, fill and stroke colours, stroke width, caps, joins, dashes and fill-rule. A gradient or pattern uses its first colour. Text, images, filters, masks and animation are ignored. A relative path is looked for next to your sketch file first, then in the current folder.

| Argument | Meaning |
|---|---|
| `path` | the SVG file name. |

**Returns.** A Picture. Draw it with image().

**Raises.**

- `FileNotFoundError`: the file is not found.
- `ValueError`: the file is not an SVG.

```py
import funground as f

f.size(400, 300)
f.background("white")
badge = f.load_svg("badge.svg")    # a file next to your sketch
f.image(badge, 20, 20)
```

See also: [`svg_paths`](#fn-svg_paths), [`load_image`](#fn-load_image), [`image`](#fn-image).

<a id="fn-svg_paths"></a>
## `f.svg_paths`

```py
f.svg_paths(path: 'str') -> 'list[PathBuilder]'
```

Read an SVG file and return its shapes as paths.

There is one path for each shape, in the file's own coordinates. Use them for booleans, clips or your own colours.

| Argument | Meaning |
|---|---|
| `path` | the SVG file name. A relative path is looked for next to your sketch file first, then in the current folder. |

**Returns.** A list of path builders, as from path().

**Raises.**

- `FileNotFoundError`: the file is not found.
- `ValueError`: the file is not an SVG.

```py
import funground as f

f.size(400, 300)
f.background("white")
shapes = f.svg_paths("badge.svg")    # a file next to your sketch
f.draw_path(shapes[0])
```

See also: [`load_svg`](#fn-load_svg), [`path`](paths_and_clipping.md#fn-path), [`draw_path`](paths_and_clipping.md#fn-draw_path).
