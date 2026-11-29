<a id="cls-PathBuilder"></a>
# `PathBuilder`

Part of the [API reference](../API.md).

```py
PathBuilder(path: 'Path | None' = None) -> 'None'
```

A path that you build step by step, then draw, clip with, cut, outline or measure.

You get one from f.path(), f.text_path() and f.svg_paths(). Draw it with f.draw_path(p) or use it as
a clip with f.clip(p). A path does not draw anything until you do that, so you can reuse it as often
as you like.

Most methods change the path and give it back, so you can chain calls: f.path().move_to(0, 0).line_to(50, 0).
The building methods are move_to, line_to, curve_to, quad_to, close, rect, square, ellipse, circle,
triangle, quad and polygon. They change this builder. The methods that make a new shape (union, intersection, difference,
xor, remove_overlap, expand_stroke, translate, scale, rotate and copy) give you a new builder and leave
this one alone. The operators do the same: a | b is union, a & b is intersection, a - b and a % b are
difference, and a ^ b is xor.

Only closed paths are filled. An open path is stroked.

```py
import funground as f

f.size(400, 300)
f.background("white")
star = f.path().polygon([(0, -50), (15, -15), (50, -10), (22, 10), (30, 45), (0, 25), (-30, 45), (-22, 10), (-50, -10), (-15, -15)])
f.translate(200, 150)
f.scale(2)
f.draw_path(star)
```

<a id="cls-PathBuilder-bounds"></a>
## `PathBuilder.bounds`

```py
PathBuilder.bounds()
```

The box that exactly holds the path.

**Returns.** (x, y, w, h), the top left corner and the size, or None when the path has no lines or curves.

```py
import funground as f

x, y, w, h = f.path().circle(50, 50, 60).bounds()    # the smallest box round it
print(x, y, w, h)
```

See also: [`contains`](#cls-PathBuilder-contains).

<a id="cls-PathBuilder-circle"></a>
## `PathBuilder.circle`

```py
PathBuilder.circle(x: 'float', y: 'float', d: 'float') -> "'PathBuilder'"
```

Add a circle as a closed part of the path.

| Argument | Meaning |
|---|---|
| `x`, `y` | the centre. |
| `d` | the diameter, which is the distance across. |

**Returns.** this builder, changed.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.draw_path(f.path().circle(200, 150, 160))
```

See also: [`ellipse`](#cls-PathBuilder-ellipse), [`rect`](#cls-PathBuilder-rect).

<a id="cls-PathBuilder-close"></a>
## `PathBuilder.close`

```py
PathBuilder.close() -> "'PathBuilder'"
```

Join the current point back to where the part of the path began.

Only closed paths are filled.

**Returns.** this builder, changed.

**Raises.**

- `ValueError`: if the path has no starting point yet. Begin with move_to().

```py
import funground as f

f.size(400, 300)
f.background("white")
p = f.path().move_to(60, 60).line_to(340, 60).line_to(200, 250).close()
f.draw_path(p)
```

See also: [`move_to`](#cls-PathBuilder-move_to), [`line_to`](#cls-PathBuilder-line_to), [`is_closed`](#cls-PathBuilder-is_closed).

<a id="cls-PathBuilder-contains"></a>
## `PathBuilder.contains`

```py
PathBuilder.contains(x: 'float', y: 'float') -> 'bool'
```

Whether a point is inside the shape that the path fills.

| Argument | Meaning |
|---|---|
| `x`, `y` | the point. |

**Returns.** True when the point is inside what is filled, otherwise False.

```py
import funground as f

f.size(400, 300)
button = f.path().rect(100, 100, 200, 100)

def draw():
    f.background("white")
    if button.contains(f.mouse_x, f.mouse_y):    # is the mouse inside?
        f.fill("gold")
    f.draw_path(button)

f.run()
```

See also: [`bounds`](#cls-PathBuilder-bounds).

<a id="cls-PathBuilder-copy"></a>
## `PathBuilder.copy`

```py
PathBuilder.copy() -> "'PathBuilder'"
```

Make a new builder with the same path.

Building on the copy does not change the original.

**Returns.** a new PathBuilder.

```py
import funground as f

f.size(400, 300)
f.background("white")
a = f.path().move_to(60, 60).line_to(200, 60)
b = a.copy().line_to(200, 200)    # a is not changed
f.no_fill()
f.draw_path(b)
```

See also: [`translate`](#cls-PathBuilder-translate).

<a id="cls-PathBuilder-curve_to"></a>
## `PathBuilder.curve_to`

```py
PathBuilder.curve_to(cx1: 'float', cy1: 'float', cx2: 'float', cy2: 'float', x: 'float', y: 'float') -> "'PathBuilder'"
```

Add a smooth curve from the current point to a new point (a cubic Bezier curve).

The two control points pull the curve towards them.

| Argument | Meaning |
|---|---|
| `cx1`, `cy1` | the first control point. |
| `cx2`, `cy2` | the second control point. |
| `x`, `y` | the end of the curve. |

**Returns.** this builder, changed.

**Raises.**

- `ValueError`: if the path has no starting point yet. Begin with move_to().

```py
import funground as f

f.size(400, 300)
f.background("white")
f.no_fill()
f.draw_path(f.path().move_to(40, 240).curve_to(40, 40, 360, 40, 360, 240))
```

See also: [`quad_to`](#cls-PathBuilder-quad_to), [`line_to`](#cls-PathBuilder-line_to).

<a id="cls-PathBuilder-difference"></a>
## `PathBuilder.difference`

```py
PathBuilder.difference(other: "'PathBuilder'") -> "'PathBuilder'"
```

Make a new path of what this path covers, minus what another path covers.

| Argument | Meaning |
|---|---|
| `other` | another path made with f.path(). |

**Returns.** a new PathBuilder. Neither original is changed.

**Raises.**

- `TypeError`: if other is not a path from f.path().

```py
import funground as f

f.size(400, 300)
f.background("white")
ring = f.path().circle(200, 150, 240).difference(f.path().circle(200, 150, 120))    # a hole in the middle
f.draw_path(ring)
```

See also: [`union`](#cls-PathBuilder-union), [`intersection`](#cls-PathBuilder-intersection), [`xor`](#cls-PathBuilder-xor).

<a id="cls-PathBuilder-ellipse"></a>
## `PathBuilder.ellipse`

```py
PathBuilder.ellipse(x: 'float', y: 'float', w: 'float', h: 'float') -> "'PathBuilder'"
```

Add an ellipse as a closed part of the path.

| Argument | Meaning |
|---|---|
| `x`, `y` | the centre. |
| `w`, `h` | the width and the height. |

**Returns.** this builder, changed.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.draw_path(f.path().ellipse(200, 150, 240, 120))
```

See also: [`circle`](#cls-PathBuilder-circle), [`rect`](#cls-PathBuilder-rect).

<a id="cls-PathBuilder-expand_stroke"></a>
## `PathBuilder.expand_stroke`

```py
PathBuilder.expand_stroke(width: 'float', cap: 'CONSTANTS.CAP' = 'round', join: 'CONSTANTS.JOIN' = 'round', miter_limit: 'float' = 10, dash=None) -> "'PathBuilder'"
```

Make a new path that is the outline a stroke would paint, so you can fill, cut or clip with it.

Open parts of the path are included. Overlaps are removed.

| Argument | Meaning |
|---|---|
| `width` | how thick the stroke is. It must be more than 0. |
| `cap` | the ends of open parts: "round", "square" or "butt". It is "round" at first. |
| `join` | the corners: "round", "miter" or "bevel". It is "round" at first. |
| `miter_limit` | how long a pointed corner may get, at least 1. It is 10 at first. |
| `dash` | None for a solid line, or a length, or a list of lengths for dashes and gaps, such as [10, 5]. It is None at first. |

**The words for `cap`.**

| Word | What it does |
|---|---|
| `"round"` | Each end of a line is a half circle, so the line reaches half its width past its end points. The default. |
| `"square"` | Each end is squared off half the line's width past its end point. |
| `"butt"` | Each end is cut off flat exactly at its end point. |

**The words for `join`.**

| Word | What it does |
|---|---|
| `"round"` | Corners are rounded. The default. |
| `"miter"` | Corners come to a sharp point. A very sharp corner is cut flat instead, so the point does not shoot far out. |
| `"bevel"` | Corners are cut off flat. |

**Returns.** a new closed PathBuilder.

**Raises.**

- `ValueError`: if width, cap, join, miter_limit or dash is not allowed.

```py
import funground as f

f.size(400, 300)
f.background("white")
line = f.path().move_to(40, 150).line_to(360, 150)
outline = line.expand_stroke(24, cap="butt", dash=[30, 15])    # the shape a thick dashed line covers
f.draw_path(outline)
```

See also: [`remove_overlap`](#cls-PathBuilder-remove_overlap), [`contains`](#cls-PathBuilder-contains).

<a id="cls-PathBuilder-geometry"></a>
## `PathBuilder.geometry`

```py
PathBuilder.geometry  # property
```

The plain path data built so far.

It cannot be changed. It is what funground draws.

**Returns.** a Path (from funground.geometry).

See also: [`is_empty`](#cls-PathBuilder-is_empty), [`is_closed`](#cls-PathBuilder-is_closed).

<a id="cls-PathBuilder-intersection"></a>
## `PathBuilder.intersection`

```py
PathBuilder.intersection(other: "'PathBuilder'") -> "'PathBuilder'"
```

Make a new path of only what both paths cover.

| Argument | Meaning |
|---|---|
| `other` | another path made with f.path(). |

**Returns.** a new PathBuilder. Neither original is changed.

**Raises.**

- `TypeError`: if other is not a path from f.path().

```py
import funground as f

f.size(400, 300)
f.background("white")
lens = f.path().circle(160, 150, 200).intersection(f.path().circle(240, 150, 200))    # only the overlap
f.draw_path(lens)
```

See also: [`union`](#cls-PathBuilder-union), [`difference`](#cls-PathBuilder-difference), [`xor`](#cls-PathBuilder-xor).

<a id="cls-PathBuilder-is_closed"></a>
## `PathBuilder.is_closed`

```py
PathBuilder.is_closed  # property
```

Whether every part of the path that draws something is closed.

Only closed paths are filled. Open ones are stroked.

**Returns.** True when the path is closed, otherwise False. An empty path is not closed.

```py
import funground as f

print(f.path().circle(50, 50, 60).is_closed)    # True
```

See also: [`close`](#cls-PathBuilder-close), [`is_empty`](#cls-PathBuilder-is_empty).

<a id="cls-PathBuilder-is_empty"></a>
## `PathBuilder.is_empty`

```py
PathBuilder.is_empty  # property
```

Whether nothing has been added to the path.

**Returns.** True when the path has no parts, otherwise False.

```py
import funground as f

print(f.path().is_empty)    # True
```

See also: [`is_closed`](#cls-PathBuilder-is_closed).

<a id="cls-PathBuilder-line_to"></a>
## `PathBuilder.line_to`

```py
PathBuilder.line_to(x: 'float', y: 'float') -> "'PathBuilder'"
```

Add a straight line from the current point to a new point.

| Argument | Meaning |
|---|---|
| `x`, `y` | the end of the line. |

**Returns.** this builder, changed.

**Raises.**

- `ValueError`: if the path has no starting point yet. Begin with move_to().

```py
import funground as f

f.size(400, 300)
f.background("white")
p = f.path().move_to(60, 60).line_to(340, 60).line_to(200, 250).close()
f.draw_path(p)
```

See also: [`move_to`](#cls-PathBuilder-move_to), [`curve_to`](#cls-PathBuilder-curve_to), [`close`](#cls-PathBuilder-close).

<a id="cls-PathBuilder-move_to"></a>
## `PathBuilder.move_to`

```py
PathBuilder.move_to(x: 'float', y: 'float') -> "'PathBuilder'"
```

Start a new part of the path at a point, without drawing.

| Argument | Meaning |
|---|---|
| `x`, `y` | the point. |

**Returns.** this builder, changed.

```py
import funground as f

f.size(400, 300)
f.background("white")
p = f.path().move_to(60, 60).line_to(340, 60)    # start at (60, 60), then go across
f.stroke_width(4)
f.draw_path(p)
```

See also: [`line_to`](#cls-PathBuilder-line_to), [`close`](#cls-PathBuilder-close).

<a id="cls-PathBuilder-polygon"></a>
## `PathBuilder.polygon`

```py
PathBuilder.polygon(points) -> "'PathBuilder'"
```

Add a closed shape through a list of corners.

| Argument | Meaning |
|---|---|
| `points` | a list of at least 3 (x, y) pairs. |

**Returns.** this builder, changed.

**Raises.**

- `ValueError`: if there are fewer than 3 points.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.draw_path(f.path().polygon([(200, 40), (340, 250), (60, 250)]))
```

See also: [`rect`](#cls-PathBuilder-rect), [`line_to`](#cls-PathBuilder-line_to).

<a id="cls-PathBuilder-quad"></a>
## `PathBuilder.quad`

<p class="fg-since">Since 0.2.</p>

```py
PathBuilder.quad(x1: 'float', y1: 'float', x2: 'float', y2: 'float', x3: 'float', y3: 'float', x4: 'float', y4: 'float') -> "'PathBuilder'"
```

Add a four-sided shape through four corners as a closed part of the path.

The corners are joined in the order you give them.

| Argument | Meaning |
|---|---|
| `x1`, `y1` | the first corner. |
| `x2`, `y2` | the second corner. |
| `x3`, `y3` | the third corner. |
| `x4`, `y4` | the fourth corner. |

**Returns.** this builder, changed.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.draw_path(f.path().quad(60, 60, 340, 80, 360, 240, 40, 260))
```

See also: [`triangle`](#cls-PathBuilder-triangle), [`polygon`](#cls-PathBuilder-polygon).

<a id="cls-PathBuilder-quad_to"></a>
## `PathBuilder.quad_to`

```py
PathBuilder.quad_to(cx: 'float', cy: 'float', x: 'float', y: 'float') -> "'PathBuilder'"
```

Add a curve from the current point to a new point, pulled towards one control point (a quadratic Bezier curve).

| Argument | Meaning |
|---|---|
| `cx`, `cy` | the control point. |
| `x`, `y` | the end of the curve. |

**Returns.** this builder, changed.

**Raises.**

- `ValueError`: if the path has no starting point yet. Begin with move_to().

```py
import funground as f

f.size(400, 300)
f.background("white")
f.no_fill()
f.draw_path(f.path().move_to(40, 240).quad_to(200, 20, 360, 240))
```

See also: [`curve_to`](#cls-PathBuilder-curve_to), [`line_to`](#cls-PathBuilder-line_to).

<a id="cls-PathBuilder-rect"></a>
## `PathBuilder.rect`

```py
PathBuilder.rect(x: 'float', y: 'float', w: 'float', h: 'float', *radii: 'float') -> "'PathBuilder'"
```

Add a rectangle as a closed part of the path.

| Argument | Meaning |
|---|---|
| `x`, `y` | the top left corner. |
| `w`, `h` | the width and the height. |
| `radii` | no radius, one radius for all four corners, or four radii (top left, top right, bottom right, bottom left). A radius is cut down to half the shorter side. |

**Returns.** this builder, changed.

**Raises.**

- `ValueError`: if the number of radii is not 0, 1 or 4, or a radius is negative.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.draw_path(f.path().rect(60, 60, 280, 180, 24))    # corners rounded by 24
```

See also: [`ellipse`](#cls-PathBuilder-ellipse), [`circle`](#cls-PathBuilder-circle), [`polygon`](#cls-PathBuilder-polygon).

<a id="cls-PathBuilder-remove_overlap"></a>
## `PathBuilder.remove_overlap`

```py
PathBuilder.remove_overlap() -> "'PathBuilder'"
```

Make a new path that fills the same area, drawn as one clean outline with no overlapping parts.

**Returns.** a new PathBuilder. This one is not changed.

```py
import funground as f

f.size(400, 300)
f.background("white")
clean = f.path().circle(160, 150, 200).circle(240, 150, 200).remove_overlap()    # one shape, no overlap
f.draw_path(clean)
```

See also: [`union`](#cls-PathBuilder-union), [`expand_stroke`](#cls-PathBuilder-expand_stroke).

<a id="cls-PathBuilder-rotate"></a>
## `PathBuilder.rotate`

```py
PathBuilder.rotate(degrees: 'float', cx: 'float' = 0, cy: 'float' = 0) -> "'PathBuilder'"
```

Make a new path that is this path turned about a point.

| Argument | Meaning |
|---|---|
| `degrees` | how far to turn it. A positive angle turns clockwise on the screen. |
| `cx`, `cy` | the point to turn about. It is (0, 0) at first. |

**Returns.** a new PathBuilder. This one is not changed.

```py
import funground as f

f.size(400, 300)
f.background("white")
bar = f.path().rect(-120, -15, 240, 30).rotate(45).translate(200, 150)
f.draw_path(bar)
```

See also: [`translate`](#cls-PathBuilder-translate), [`scale`](#cls-PathBuilder-scale).

<a id="cls-PathBuilder-scale"></a>
## `PathBuilder.scale`

```py
PathBuilder.scale(sx: 'float', sy: 'float | None' = None) -> "'PathBuilder'"
```

Make a new path that is this path scaled about the point (0, 0).

| Argument | Meaning |
|---|---|
| `sx` | how much to scale across. 2 makes it twice as wide. |
| `sy` | how much to scale down. If you leave it out, it is the same as sx. |

**Returns.** a new PathBuilder. This one is not changed.

```py
import funground as f

f.size(400, 300)
f.background("white")
big = f.path().circle(0, 0, 40).scale(3).translate(200, 150)    # three times as big
f.draw_path(big)
```

See also: [`translate`](#cls-PathBuilder-translate), [`rotate`](#cls-PathBuilder-rotate).

<a id="cls-PathBuilder-square"></a>
## `PathBuilder.square`

<p class="fg-since">Since 0.2.</p>

```py
PathBuilder.square(x: 'float', y: 'float', size: 'float', *radii: 'float') -> "'PathBuilder'"
```

Add a square as a closed part of the path.

| Argument | Meaning |
|---|---|
| `x`, `y` | the top left corner. |
| `size` | the length of each side. |
| `radii` | optional corner rounding, as for rect(): one number, or four. |

**Returns.** this builder, changed.

**Raises.**

- `ValueError`: if the number of radii is not 0, 1 or 4, or a radius is negative.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.draw_path(f.path().square(100, 50, 200, 24))
```

See also: [`rect`](#cls-PathBuilder-rect), [`circle`](#cls-PathBuilder-circle).

<a id="cls-PathBuilder-translate"></a>
## `PathBuilder.translate`

```py
PathBuilder.translate(dx: 'float', dy: 'float') -> "'PathBuilder'"
```

Make a new path that is this path moved.

| Argument | Meaning |
|---|---|
| `dx`, `dy` | how far to move it across and down. |

**Returns.** a new PathBuilder. This one is not changed.

```py
import funground as f

f.size(400, 300)
f.background("white")
moved = f.path().circle(0, 0, 80).translate(200, 150)    # slide it across and down
f.draw_path(moved)
```

See also: [`scale`](#cls-PathBuilder-scale), [`rotate`](#cls-PathBuilder-rotate).

<a id="cls-PathBuilder-triangle"></a>
## `PathBuilder.triangle`

<p class="fg-since">Since 0.2.</p>

```py
PathBuilder.triangle(x1: 'float', y1: 'float', x2: 'float', y2: 'float', x3: 'float', y3: 'float') -> "'PathBuilder'"
```

Add a triangle through three corners as a closed part of the path.

| Argument | Meaning |
|---|---|
| `x1`, `y1` | the first corner. |
| `x2`, `y2` | the second corner. |
| `x3`, `y3` | the third corner. |

**Returns.** this builder, changed.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.draw_path(f.path().triangle(60, 250, 340, 250, 200, 40))
```

See also: [`quad`](#cls-PathBuilder-quad), [`polygon`](#cls-PathBuilder-polygon).

<a id="cls-PathBuilder-union"></a>
## `PathBuilder.union`

```py
PathBuilder.union(other: "'PathBuilder'") -> "'PathBuilder'"
```

Make a new path of everything that either path covers.

| Argument | Meaning |
|---|---|
| `other` | another path made with f.path(). |

**Returns.** a new PathBuilder. Neither original is changed.

**Raises.**

- `TypeError`: if other is not a path from f.path().

```py
import funground as f

f.size(400, 300)
f.background("white")
both = f.path().circle(160, 150, 200).union(f.path().circle(240, 150, 200))    # joined into one
f.draw_path(both)
```

See also: [`intersection`](#cls-PathBuilder-intersection), [`difference`](#cls-PathBuilder-difference), [`xor`](#cls-PathBuilder-xor).

<a id="cls-PathBuilder-xor"></a>
## `PathBuilder.xor`

```py
PathBuilder.xor(other: "'PathBuilder'") -> "'PathBuilder'"
```

Make a new path of what exactly one of the two paths covers.

| Argument | Meaning |
|---|---|
| `other` | another path made with f.path(). |

**Returns.** a new PathBuilder. Neither original is changed.

**Raises.**

- `TypeError`: if other is not a path from f.path().

```py
import funground as f

f.size(400, 300)
f.background("white")
p = f.path().circle(160, 150, 200).xor(f.path().circle(240, 150, 200))    # everything but the overlap
f.draw_path(p)
```

See also: [`union`](#cls-PathBuilder-union), [`intersection`](#cls-PathBuilder-intersection), [`difference`](#cls-PathBuilder-difference).
