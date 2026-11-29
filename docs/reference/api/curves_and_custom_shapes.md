<a id="curves-and-custom-shapes"></a>
# Curves and custom shapes

Part of the [API reference](../API.md).

<a id="fn-bezier"></a>
## `f.bezier`

```py
f.bezier(x1: 'float', y1: 'float', cx1: 'float', cy1: 'float', cx2: 'float', cy2: 'float', x2: 'float', y2: 'float') -> 'None'
```

Draw a Bezier curve from one point to another.

Two control points pull the curve. It is stroked only, never filled.

| Argument | Meaning |
|---|---|
| `x1`, `y1` | where the curve starts. |
| `cx1`, `cy1` | the first control point. |
| `cx2`, `cy2` | the second control point. |
| `x2`, `y2` | where the curve ends. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.no_fill()
f.bezier(40, 240, 40, 40, 360, 40, 360, 240)
```

See also: [`curve`](#fn-curve), [`bezier_vertex`](#fn-bezier_vertex), [`bezier_point`](#fn-bezier_point).

<a id="fn-bezier_point"></a>
## `f.bezier_point`

```py
f.bezier_point(a: 'float', b: 'float', c: 'float', d: 'float', t: 'float') -> 'float'
```

Return one coordinate of a Bezier curve at a place along it.

Call it once for x and once for y.

| Argument | Meaning |
|---|---|
| `a` | the start coordinate. |
| `b` | the first control coordinate. |
| `c` | the second control coordinate. |
| `d` | the end coordinate. |
| `t` | the place along the curve, 0 (start) to 1 (end). |

**Returns.** The coordinate at t.

```py
import funground as f

x = f.bezier_point(20, 20, 180, 180, 0.5)    # halfway along the curve
y = f.bezier_point(80, 0, 0, 80, 0.5)
print(x, y)
```

See also: [`bezier`](#fn-bezier), [`bezier_tangent`](#fn-bezier_tangent).

<a id="fn-bezier_tangent"></a>
## `f.bezier_tangent`

```py
f.bezier_tangent(a: 'float', b: 'float', c: 'float', d: 'float', t: 'float') -> 'float'
```

Return the slope of one coordinate of a Bezier curve at a place along it.

Call it once for x and once for y, then use math.atan2 to get the direction.

| Argument | Meaning |
|---|---|
| `a` | the start coordinate. |
| `b` | the first control coordinate. |
| `c` | the second control coordinate. |
| `d` | the end coordinate. |
| `t` | the place along the curve, 0 (start) to 1 (end). |

**Returns.** The rate of change of the coordinate at t.

See also: [`bezier`](#fn-bezier), [`bezier_point`](#fn-bezier_point).

<a id="fn-curve"></a>
## `f.curve`

```py
f.curve(x1: 'float', y1: 'float', x2: 'float', y2: 'float', x3: 'float', y3: 'float', x4: 'float', y4: 'float') -> 'None'
```

Draw a smooth curve from point 2 to point 3.

Points 1 and 4 only steer it. It is stroked only, never filled. curve_tightness() changes how tight it is.

| Argument | Meaning |
|---|---|
| `x1`, `y1` | the first steering point. |
| `x2`, `y2` | where the curve starts. |
| `x3`, `y3` | where the curve ends. |
| `x4`, `y4` | the last steering point. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.no_fill()
f.curve(0, 250, 80, 80, 320, 80, 400, 250)
```

See also: [`bezier`](#fn-bezier), [`curve_vertex`](#fn-curve_vertex), [`curve_tightness`](#fn-curve_tightness).

<a id="fn-curve_point"></a>
## `f.curve_point`

```py
f.curve_point(a: 'float', b: 'float', c: 'float', d: 'float', t: 'float') -> 'float'
```

Return one coordinate of a curve() segment at a place along it.

It uses the current curve_tightness(). Call it once for x and once for y.

| Argument | Meaning |
|---|---|
| `a`, `b`, `c`, `d` | the four coordinates, as for curve(): the first and last steer, and the curve runs from b to c. |
| `t` | the place along the segment, 0 (at b) to 1 (at c). |

**Returns.** The coordinate at t.

See also: [`curve`](#fn-curve), [`curve_tangent`](#fn-curve_tangent), [`curve_tightness`](#fn-curve_tightness).

<a id="fn-curve_tangent"></a>
## `f.curve_tangent`

```py
f.curve_tangent(a: 'float', b: 'float', c: 'float', d: 'float', t: 'float') -> 'float'
```

Return the slope of one coordinate of a curve() segment at a place along it.

| Argument | Meaning |
|---|---|
| `a`, `b`, `c`, `d` | the four coordinates, as for curve(). |
| `t` | the place along the segment, 0 to 1. |

**Returns.** The rate of change of the coordinate at t.

See also: [`curve`](#fn-curve), [`curve_point`](#fn-curve_point).

<a id="fn-curve_tightness"></a>
## `f.curve_tightness`

```py
f.curve_tightness(tightness: 'float') -> 'None'
```

Set how tight curve_vertex() and curve() curves are.

| Argument | Meaning |
|---|---|
| `tightness` | 0 is smooth (the default). 1 gives straight lines. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.no_fill()
f.curve_tightness(0.5)
f.curve(0, 250, 80, 80, 320, 80, 400, 250)
```

See also: [`curve_vertex`](#fn-curve_vertex), [`curve`](#fn-curve).

<a id="fn-begin_shape"></a>
## `f.begin_shape`

```py
f.begin_shape() -> 'None'
```

Start a shape that you build from its corners.

Call vertex() for each corner, then end_shape(). Calling it twice without end_shape() is an error. A shape still open when draw() ends is dropped with a warning.

**Raises.**

- `RuntimeError`: a shape is already being built.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.begin_shape()
f.vertex(200, 40)
f.vertex(340, 240)
f.vertex(60, 260)
f.end_shape(close=True)
```

See also: [`vertex`](#fn-vertex), [`end_shape`](#fn-end_shape), [`begin_contour`](#fn-begin_contour).

<a id="fn-end_shape"></a>
## `f.end_shape`

```py
f.end_shape(close: 'bool' = False) -> 'None'
```

Draw the shape that you built from corners.

It uses the current fill and stroke. An open shape is only stroked, never filled. A shape that crosses itself, like a five-pointed star, is filled right through its centre.

| Argument | Meaning |
|---|---|
| `close` | True joins the last corner to the first, then fills and strokes it. The default False leaves the shape open. |

**Raises.**

- `RuntimeError`: there is no begin_shape() before it.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.begin_shape()
f.vertex(60, 60)
f.vertex(340, 80)
f.vertex(200, 250)
f.end_shape(close=True)    # joins the last point back to the first
```

See also: [`begin_shape`](#fn-begin_shape), [`vertex`](#fn-vertex).

<a id="fn-vertex"></a>
## `f.vertex`

```py
f.vertex(x: 'float', y: 'float') -> 'None'
```

Add a corner to the shape begun by begin_shape().

| Argument | Meaning |
|---|---|
| `x`, `y` | the corner, in pixels. |

**Raises.**

- `RuntimeError`: there is no begin_shape() before it.

See also: [`begin_shape`](#fn-begin_shape), [`end_shape`](#fn-end_shape), [`bezier_vertex`](#fn-bezier_vertex).

<a id="fn-bezier_vertex"></a>
## `f.bezier_vertex`

```py
f.bezier_vertex(cx1: 'float', cy1: 'float', cx2: 'float', cy2: 'float', x: 'float', y: 'float') -> 'None'
```

Add a Bezier curve segment to the shape being built.

It goes from the last point to (x, y). It needs a vertex() before it.

| Argument | Meaning |
|---|---|
| `cx1`, `cy1` | the first control point, which pulls the start of the curve. |
| `cx2`, `cy2` | the second control point, which pulls the end of the curve. |
| `x`, `y` | where the curve ends. |

**Raises.**

- `RuntimeError`: there is no begin_shape() or no earlier vertex().

```py
import funground as f

f.size(400, 300)
f.background("white")
f.begin_shape()
f.vertex(40, 240)
f.bezier_vertex(40, 40, 360, 40, 360, 240)
f.end_shape()
```

See also: [`quadratic_vertex`](#fn-quadratic_vertex), [`curve_vertex`](#fn-curve_vertex), [`bezier`](#fn-bezier).

<a id="fn-quadratic_vertex"></a>
## `f.quadratic_vertex`

```py
f.quadratic_vertex(cx: 'float', cy: 'float', x: 'float', y: 'float') -> 'None'
```

Add a quadratic curve segment to the shape being built.

It goes from the last point to (x, y), pulled by one control point.

| Argument | Meaning |
|---|---|
| `cx`, `cy` | the control point. |
| `x`, `y` | where the curve ends. |

**Raises.**

- `RuntimeError`: there is no begin_shape() or no earlier vertex().

```py
import funground as f

f.size(400, 300)
f.background("white")
f.begin_shape()
f.vertex(40, 240)
f.quadratic_vertex(200, 20, 360, 240)
f.end_shape()
```

See also: [`bezier_vertex`](#fn-bezier_vertex), [`curve_vertex`](#fn-curve_vertex).

<a id="fn-curve_vertex"></a>
## `f.curve_vertex`

```py
f.curve_vertex(x: 'float', y: 'float') -> 'None'
```

Add a point for a smooth curve that passes through the points.

Give at least four in a row. The first and last only steer the curve. curve_tightness() changes how tight it is.

| Argument | Meaning |
|---|---|
| `x`, `y` | the point, in pixels. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.no_fill()
f.begin_shape()
for x, y in [(0, 250), (80, 80), (320, 80), (400, 250)]:
    f.curve_vertex(x, y)
f.end_shape()
```

See also: [`curve`](#fn-curve), [`curve_tightness`](#fn-curve_tightness), [`bezier_vertex`](#fn-bezier_vertex).

<a id="fn-begin_contour"></a>
## `f.begin_contour`

```py
f.begin_contour() -> 'None'
```

Start a hole inside the shape being built.

List the hole's corners with vertex(), then call end_contour().

See also: [`end_contour`](#fn-end_contour), [`begin_shape`](#fn-begin_shape).

<a id="fn-end_contour"></a>
## `f.end_contour`

```py
f.end_contour() -> 'None'
```

Finish the hole started by begin_contour().

See also: [`begin_contour`](#fn-begin_contour), [`end_shape`](#fn-end_shape).
