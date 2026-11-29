<a id="cls-Path"></a>
# `Path`

Part of the [API reference](../API.md).

```py
Path(segments: 'tuple[Segment, ...]' = ()) -> None
```

The plain data of a path: a fixed list of moves, lines, curves and closes.

You get one from PathBuilder.geometry. Most sketches never need it, because f.path() gives you a
PathBuilder with friendlier methods. A Path cannot be changed. Every method that builds returns a new
Path and leaves the first alone.

The parts are in Path.segments, a tuple. Each part is a tuple: ("move", (x, y)), ("line", (x, y)),
("cubic", (cx1, cy1), (cx2, cy2), (x, y)) or ("close",). A Path is also a sequence: len(p)
counts the parts and you can loop over them. y grows downward and angles are in degrees.

```py
import funground as f

p = f.path().circle(50, 50, 60).geometry    # the finished path
print(len(p), p.is_closed)
```

<a id="cls-Path-arc_to"></a>
## `Path.arc_to`

```py
Path.arc_to(cx: 'float', cy: 'float', rx: 'float', ry: 'float', start: 'float', stop: 'float') -> "'Path'"
```

Make a new path with an arc of an ellipse added.

The point at angle a is (cx + rx * cos a, cy + ry * sin a), so 0 degrees is right and 90 degrees is
straight down. The arc begins with a line from the current point to the start of the arc, or with a
move if the path is empty.

| Argument | Meaning |
|---|---|
| `cx`, `cy` | the centre of the ellipse. |
| `rx`, `ry` | the radii across and down. |
| `start`, `stop` | the angles where the arc begins and ends, in degrees, turning clockwise on the screen. If stop is not above start, only the line to the start is added. |

**Returns.** a new Path.

See also: [`ellipse`](#cls-Path-ellipse), [`line_to`](#cls-Path-line_to).

<a id="cls-Path-bounds"></a>
## `Path.bounds`

```py
Path.bounds() -> 'tuple[float, float, float, float] | None'
```

The box that holds every point of the path, including curve control points.

Because it counts control points, a curved path may have a smaller real extent. PathBuilder.bounds()
gives the exact one.

**Returns.** (min_x, min_y, max_x, max_y), or None for an empty path.

See also: [`points`](#cls-Path-points).

<a id="cls-Path-close"></a>
## `Path.close`

```py
Path.close() -> "'Path'"
```

Make a new path with the current part closed.

**Returns.** a new Path.

See also: [`move_to`](#cls-Path-move_to), [`is_closed`](#cls-Path-is_closed).

<a id="cls-Path-cubic_to"></a>
## `Path.cubic_to`

```py
Path.cubic_to(c1x: 'float', c1y: 'float', c2x: 'float', c2y: 'float', x: 'float', y: 'float') -> "'Path'"
```

Make a new path with a cubic Bezier curve added.

| Argument | Meaning |
|---|---|
| `c1x`, `c1y` | the first control point. |
| `c2x`, `c2y` | the second control point. |
| `x`, `y` | the end of the curve. |

**Returns.** a new Path.

See also: [`quad_to`](#cls-Path-quad_to), [`line_to`](#cls-Path-line_to).

<a id="cls-Path-current_point"></a>
## `Path.current_point`

```py
Path.current_point() -> 'Point'
```

The point where the path now ends.

**Returns.** an (x, y) pair.

**Raises.**

- `ValueError`: if the path is empty, so it has no current point.

See also: [`move_to`](#cls-Path-move_to), [`points`](#cls-Path-points).

<a id="cls-Path-ellipse"></a>
## `Path.ellipse`

```py
Path.ellipse(cx: 'float', cy: 'float', rx: 'float', ry: 'float') -> "'Path'"
```

Make a new path that is one closed ellipse.

It is built from four curves, and is within about 0.03 per cent of a true ellipse.

| Argument | Meaning |
|---|---|
| `cx`, `cy` | the centre. |
| `rx`, `ry` | the radii across and down. |

**Returns.** a new Path.

See also: [`rect`](#cls-Path-rect).

<a id="cls-Path-is_closed"></a>
## `Path.is_closed`

```py
Path.is_closed  # property
```

Whether every part that draws something ends with a close.

Only closed shapes are filled. A move at the end on its own draws nothing, and does not count.

**Returns.** True when the path is closed. An empty path is not closed.

See also: [`close`](#cls-Path-close), [`is_empty`](#cls-Path-is_empty).

<a id="cls-Path-is_empty"></a>
## `Path.is_empty`

```py
Path.is_empty  # property
```

Whether the path has no parts.

**Returns.** True when there are no parts, otherwise False.

See also: [`is_closed`](#cls-Path-is_closed).

<a id="cls-Path-line_to"></a>
## `Path.line_to`

```py
Path.line_to(x: 'float', y: 'float') -> "'Path'"
```

Make a new path with a straight line added.

| Argument | Meaning |
|---|---|
| `x`, `y` | the end of the line. |

**Returns.** a new Path.

See also: [`move_to`](#cls-Path-move_to), [`cubic_to`](#cls-Path-cubic_to).

<a id="cls-Path-move_to"></a>
## `Path.move_to`

```py
Path.move_to(x: 'float', y: 'float') -> "'Path'"
```

Make a new path with a new part started at a point.

| Argument | Meaning |
|---|---|
| `x`, `y` | the point. |

**Returns.** a new Path.

See also: [`line_to`](#cls-Path-line_to), [`close`](#cls-Path-close).

<a id="cls-Path-points"></a>
## `Path.points`

```py
Path.points() -> 'Iterator[Point]'
```

Every point in the path, including curve control points, in order.

**Returns.** an iterator of (x, y) pairs.

See also: [`bounds`](#cls-Path-bounds), [`current_point`](#cls-Path-current_point).

<a id="cls-Path-quad_to"></a>
## `Path.quad_to`

```py
Path.quad_to(cx: 'float', cy: 'float', x: 'float', y: 'float') -> "'Path'"
```

Make a new path with a quadratic Bezier curve added.

It is stored as the same curve written as a cubic, so a path only needs one kind of curve.

| Argument | Meaning |
|---|---|
| `cx`, `cy` | the control point. |
| `x`, `y` | the end of the curve. |

**Returns.** a new Path.

**Raises.**

- `ValueError`: if the path has no current point.

See also: [`cubic_to`](#cls-Path-cubic_to).

<a id="cls-Path-rect"></a>
## `Path.rect`

```py
Path.rect(x: 'float', y: 'float', w: 'float', h: 'float') -> "'Path'"
```

Make a new path that is one closed rectangle.

| Argument | Meaning |
|---|---|
| `x`, `y` | the top left corner. |
| `w`, `h` | the width and the height. |

**Returns.** a new Path.

See also: [`rounded_rect`](#cls-Path-rounded_rect), [`ellipse`](#cls-Path-ellipse).

<a id="cls-Path-rounded_rect"></a>
## `Path.rounded_rect`

```py
Path.rounded_rect(x: 'float', y: 'float', w: 'float', h: 'float', radii: 'tuple[float, float, float, float]') -> "'Path'"
```

Make a new path that is one closed rectangle with rounded corners.

| Argument | Meaning |
|---|---|
| `x`, `y` | the top left corner. |
| `w`, `h` | the width and the height. |
| `radii` | four corner radii: top left, top right, bottom right, bottom left. They must already be no more than half the shorter side. A radius of 0 gives a sharp corner. |

**Returns.** a new Path.

See also: [`rect`](#cls-Path-rect).

<a id="cls-Path-transformed"></a>
## `Path.transformed`

```py
Path.transformed(t: 'Transform') -> "'Path'"
```

Make a new path with every point moved by a transform.

| Argument | Meaning |
|---|---|
| `t` | a Transform from funground.geometry, which turns a point (x, y) into (a*x + c*y + e, b*x + d*y + f). |

**Returns.** a new Path. It is this path itself when the transform changes nothing.

See also: [`bounds`](#cls-Path-bounds).

<a id="cls-Path-translated"></a>
## `Path.translated`

```py
Path.translated(dx: 'float', dy: 'float') -> "'Path'"
```

Make a new path with every point moved across and down.

It gives the same points as transformed(Transform.translation(dx, dy)), but it is simpler and quicker,
because no transform is built.

| Argument | Meaning |
|---|---|
| `dx`, `dy` | how far to move it across and down. |

**Returns.** a new Path. This one is not changed.

```py
import funground as f

f.size(400, 300)
f.background("white")
p = f.path().circle(0, 0, 80).geometry
moved = p.translated(200, 150)    # a copy, moved across and down
f.draw_path(moved)
```

See also: [`transformed`](#cls-Path-transformed).
