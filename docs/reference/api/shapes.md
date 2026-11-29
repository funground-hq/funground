<a id="shapes"></a>
# Shapes

Part of the [API reference](../API.md).

<a id="fn-point"></a>
## `f.point`

```py
f.point(x: 'float', y: 'float') -> 'None'
```

Draw a dot.

The dot has the stroke colour and is about stroke_width pixels across.

| Argument | Meaning |
|---|---|
| `x`, `y` | the position, in pixels. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.stroke_width(6)
f.point(200, 150)
```

See also: [`line`](#fn-line), [`stroke`](fill_and_stroke.md#fn-stroke), [`stroke_width`](fill_and_stroke.md#fn-stroke_width).

<a id="fn-line"></a>
## `f.line`

```py
f.line(x1: 'float', y1: 'float', x2: 'float', y2: 'float') -> 'None'
```

Draw a straight line between two points.

A line uses the stroke only. The fill does not matter.

| Argument | Meaning |
|---|---|
| `x1`, `y1` | where the line starts. |
| `x2`, `y2` | where the line ends. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.stroke_width(3)
f.line(60, 60, 340, 240)
```

See also: [`stroke`](fill_and_stroke.md#fn-stroke), [`stroke_width`](fill_and_stroke.md#fn-stroke_width), [`point`](#fn-point).

<a id="fn-rect"></a>
## `f.rect`

```py
f.rect(x: 'float', y: 'float', width: 'float', height: 'float', *radii: 'float') -> 'None'
```

Draw a rectangle.

It uses the current fill and stroke. By default (x, y) is the top-left corner. rect_mode() can change that. Corner radii cannot be negative, and big ones are cut to half the shorter side.

| Argument | Meaning |
|---|---|
| `x`, `y` | the corner, in pixels from the top-left of the canvas. |
| `width` | the width, in pixels. |
| `height` | the height, in pixels. |
| `radii` | optional corner rounding. Give one number to round all four corners, or four numbers (top-left, top-right, bottom-right, bottom-left). |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.rect(40, 40, 120, 60)         # square corners
f.rect(40, 160, 120, 60, 12)    # corners rounded by 12
```

See also: [`square`](#fn-square), [`rect_mode`](#fn-rect_mode), [`fill`](fill_and_stroke.md#fn-fill), [`stroke`](fill_and_stroke.md#fn-stroke).

<a id="fn-square"></a>
## `f.square`

```py
f.square(x: 'float', y: 'float', size: 'float', *radii: 'float') -> 'None'
```

Draw a square.

It is placed like rect(): by its top-left corner, unless rect_mode() says otherwise.

| Argument | Meaning |
|---|---|
| `x`, `y` | the corner, in pixels. |
| `size` | the length of each side, in pixels. |
| `radii` | optional corner rounding, as for rect(): one number, or four. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.square(40, 40, 80)
f.square(180, 40, 80, 20)    # rounded corners
```

See also: [`rect`](#fn-rect), [`rect_mode`](#fn-rect_mode).

<a id="fn-ellipse"></a>
## `f.ellipse`

```py
f.ellipse(x: 'float', y: 'float', width: 'float', height: 'float') -> 'None'
```

Draw an ellipse.

It uses the current fill and stroke. By default (x, y) is the centre. ellipse_mode() can change that.

| Argument | Meaning |
|---|---|
| `x`, `y` | the centre, in pixels from the top-left corner. |
| `width` | the width across, in pixels. |
| `height` | the height, in pixels. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.ellipse(200, 150, 200, 100)
```

See also: [`circle`](#fn-circle), [`ellipse_mode`](#fn-ellipse_mode), [`arc`](#fn-arc).

<a id="fn-circle"></a>
## `f.circle`

```py
f.circle(x: 'float', y: 'float', diameter: 'float') -> 'None'
```

Draw a circle.

The circle uses the current fill and stroke. By default (x, y) is the centre. ellipse_mode() can change that. The last number is the diameter, not the radius.

| Argument | Meaning |
|---|---|
| `x`, `y` | the centre, in pixels from the top-left corner. |
| `diameter` | the width across, in pixels. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.circle(200, 150, 160)    # the third number is the width across
```

See also: [`ellipse`](#fn-ellipse), [`ellipse_mode`](#fn-ellipse_mode), [`fill`](fill_and_stroke.md#fn-fill), [`stroke`](fill_and_stroke.md#fn-stroke).

<a id="fn-triangle"></a>
## `f.triangle`

```py
f.triangle(x1: 'float', y1: 'float', x2: 'float', y2: 'float', x3: 'float', y3: 'float') -> 'None'
```

Draw a triangle through three corners.

It uses the current fill and stroke.

| Argument | Meaning |
|---|---|
| `x1`, `y1` | the first corner. |
| `x2`, `y2` | the second corner. |
| `x3`, `y3` | the third corner. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.triangle(60, 250, 340, 250, 200, 40)
```

See also: [`quad`](#fn-quad), [`polygon`](#fn-polygon).

<a id="fn-quad"></a>
## `f.quad`

```py
f.quad(x1: 'float', y1: 'float', x2: 'float', y2: 'float', x3: 'float', y3: 'float', x4: 'float', y4: 'float') -> 'None'
```

Draw a four-sided shape through four corners.

The corners are joined in the order you give them. It uses the current fill and stroke.

| Argument | Meaning |
|---|---|
| `x1`, `y1` | the first corner. |
| `x2`, `y2` | the second corner. |
| `x3`, `y3` | the third corner. |
| `x4`, `y4` | the fourth corner. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.quad(60, 60, 340, 90, 300, 240, 100, 260)
```

See also: [`triangle`](#fn-triangle), [`polygon`](#fn-polygon).

<a id="fn-polygon"></a>
## `f.polygon`

```py
f.polygon(points: 'list[tuple[float, float]]') -> 'None'
```

Draw a closed shape through a list of points.

It uses the current fill and stroke. The last point is joined back to the first.

| Argument | Meaning |
|---|---|
| `points` | a list of (x, y) pairs, at least two. |

**Raises.**

- `ValueError`: an item is not an (x, y) pair, or there are fewer than two points.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.polygon([(60, 250), (200, 40), (340, 250), (200, 180)])
```

See also: [`triangle`](#fn-triangle), [`quad`](#fn-quad), [`begin_shape`](curves_and_custom_shapes.md#fn-begin_shape).

<a id="fn-arc"></a>
## `f.arc`

```py
f.arc(x: 'float', y: 'float', width: 'float', height: 'float', start: 'float', stop: 'float', mode: 'CONSTANTS.ARC' = 'open') -> 'None'
```

Draw part of an ellipse.

Angles are in degrees and go clockwise, starting from the right (3 o'clock). If stop is less than start, 360 is added to it. An arc is never more than one full turn. ellipse_mode() changes how x, y, width and height are read.

| Argument | Meaning |
|---|---|
| `x`, `y` | the centre of the whole ellipse. |
| `width`, `height` | the size of the whole ellipse, in pixels. |
| `start`, `stop` | the first and last angle, in degrees. |
| `mode` | "open" (the default: the area is filled, but only the curve is outlined), "chord" (closed by a straight line) or "pie" (closed through the centre, like a slice). |

**Raises.**

- `ValueError`: the mode is not one of those words.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("seagreen")
f.arc(200, 150, 240, 240, 20, 160, "pie")    # a slice, from 20 to 160 degrees
```

See also: [`ellipse`](#fn-ellipse), [`ellipse_mode`](#fn-ellipse_mode).

<a id="fn-rect_mode"></a>
## `f.rect_mode`

```py
f.rect_mode(mode: 'CONSTANTS.MODE') -> 'None'
```

Choose how rect() and square() read their numbers.

The choice is saved by push() and brought back by pop().

| Argument | Meaning |
|---|---|
| `mode` | "corner" (the default: x, y is the top-left corner, then the size), "corners" (two opposite corners), "center" (x, y is the middle, then the size) or "radius" (x, y is the middle, then half-sizes). |

**Raises.**

- `ValueError`: the mode is not one of those words.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.rect_mode("center")    # x and y now name the middle
f.rect(200, 150, 160, 80)
```

See also: [`rect`](#fn-rect), [`square`](#fn-square), [`ellipse_mode`](#fn-ellipse_mode), [`image_mode`](images_and_svg.md#fn-image_mode).

<a id="fn-ellipse_mode"></a>
## `f.ellipse_mode`

```py
f.ellipse_mode(mode: 'CONSTANTS.MODE') -> 'None'
```

Choose how ellipse(), circle() and arc() read their numbers.

The choice is saved by push() and brought back by pop().

| Argument | Meaning |
|---|---|
| `mode` | "center" (the default: x, y is the middle), "radius" (x, y is the middle, then half-sizes), "corner" (x, y is the top-left of the box around the shape) or "corners" (two opposite corners of that box). |

**Raises.**

- `ValueError`: the mode is not one of those words.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.ellipse_mode("corner")    # x and y now name the top left corner
f.ellipse(40, 40, 200, 120)
```

See also: [`ellipse`](#fn-ellipse), [`circle`](#fn-circle), [`arc`](#fn-arc), [`rect_mode`](#fn-rect_mode).
