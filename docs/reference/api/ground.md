<a id="ground"></a>
# Ground

Part of the [API reference](../API.md).

<a id="fn-area"></a>
## `f.area`

```py
f.area(x: 'float', y: 'float', w: 'float', h: 'float') -> 'Area'
```

Make an area: a rectangle kept as a value.

An area has left, top, right, bottom, width, height, cx and cy (its centre). inset() gives a smaller area inside it, and grid() divides it into cells. f.ground, f.ground.content and every grid cell are areas too. An area may be 0 wide or 0 high, but not less. It draws nothing by itself.

| Argument | Meaning |
|---|---|
| `x` | the left edge. |
| `y` | the top edge. |
| `w` | the width, 0 or more. |
| `h` | the height, 0 or more. |

**Returns.** A new Area.

**Raises.**

- `TypeError`: a value is not a number.
- `ValueError`: w or h is negative, or a value is nan or infinity.

```py
import funground as f

f.size(400, 300)
f.background("white")
panel = f.area(40, 40, 320, 200)
f.rect(panel.left, panel.top, panel.width, panel.height)
for cell in panel.inset(10).grid(4, 2, gutter=6):
    f.circle(cell.cx, cell.cy, 20)
```

See also: [`grid`](#fn-grid), [`ground`](#fn-ground).

<a id="fn-grid"></a>
## `f.grid`

```py
f.grid(cols: 'int', rows: 'int', *, gutter: 'float | tuple' = 0, area: 'object' = None) -> 'Grid'
```

Divide an area into a grid of equal cells.

The cells cover f.ground.content (the canvas inside the margins), or the area you give. The grid works like a list of its cells, row by row, left to right: a for loop goes through them, len() counts them, g[0] is the top-left cell, g[-1] the last, and g[1:3] gives a list. Each cell is an area (left, top, right, bottom, width, height, cx, cy) with col, row and index, all counted from 0, so a cell can be the area of another grid.

The grid also has g.cell(col, row), g.span(col, row, cols, rows) for one area over several cells and the gutters between them, g.column_count and g.row_count, g.columns and g.rows as lists of areas, and g.show() to draw guide lines in the window.

| Argument | Meaning |
|---|---|
| `cols` | how many columns. A whole number above 0. |
| `rows` | how many rows. A whole number above 0. |
| `gutter` | the gap between cells. One number is used both across and down. A tuple (column_gutter, row_gutter) sets them apart. The default is 0. |
| `area` | what to divide: an area such as f.ground, a cell or f.area(...), or any object with left, top, width and height. The default None is f.ground.content. |

**Returns.** A Grid of cols times rows cells.

**Raises.**

- `TypeError`: cols or rows is not a whole number, a gutter is not a number, or area has no edges.
- `ValueError`: cols or rows is 0 or less, a gutter is negative, or the gutters leave no room for the cells.

```py
import funground as f

f.size(400, 300)
f.background("white")
g = f.grid(3, 2, gutter=10)
for cell in g:
    f.circle(cell.cx, cell.cy, cell.width * 0.8)
g.show()    # draws the guide lines
```

See also: [`area`](#fn-area), [`ground`](#fn-ground), [`size`](sketch_and_loop.md#fn-size), [`mm`](#fn-mm).

<a id="fn-mm"></a>
## `f.mm`

```py
f.mm(n: 'float') -> 'float'
```

Convert millimetres to funground units.

One unit is one point, as in a PDF: 72 to the inch, so 1 mm is about 2.83 units. It is a plain conversion. It does not change the canvas.

| Argument | Meaning |
|---|---|
| `n` | a length in millimetres. |

**Returns.** The length in funground units, as a float.

```py
import funground as f

f.size("A4", margin=f.mm(15))    # 15 millimetres
print(f.mm(15))    # the same length in pixels
```

See also: [`inch`](#fn-inch), [`size`](sketch_and_loop.md#fn-size), [`grid`](#fn-grid).

<a id="fn-inch"></a>
## `f.inch`

```py
f.inch(n: 'float') -> 'float'
```

Convert inches to funground units.

One unit is one point, as in a PDF: 72 to the inch. It is a plain conversion. It does not change the canvas.

| Argument | Meaning |
|---|---|
| `n` | a length in inches. |

**Returns.** The length in funground units, as a float. inch(1) is 72.0.

```py
import funground as f

f.size(f.inch(6), f.inch(4))    # six inches by four
f.background("white")
f.circle(f.width / 2, f.height / 2, f.height / 2)
```

See also: [`mm`](#fn-mm), [`size`](sketch_and_loop.md#fn-size), [`grid`](#fn-grid).

<a id="fn-ground"></a>
## `f.ground`

```py
f.ground
```

The canvas as an area, with its margins.

f.ground is the whole canvas and f.ground.content is the part inside the margins. Both are areas, so they have left, top, right, bottom, width, height, cx and cy, and inset() and grid(). f.ground is made fresh each time you read it, so it always matches the canvas. You do not make a Ground yourself: set the margins with f.size(..., margin=...).

```py
import funground as f

f.size("A5", margin=f.mm(12))
f.background("linen")
c = f.ground.content    # the page inside its margin
f.rect(c.left, c.top, c.width, c.height)
```

See also: [`area`](#fn-area), [`grid`](#fn-grid), [`size`](sketch_and_loop.md#fn-size).
