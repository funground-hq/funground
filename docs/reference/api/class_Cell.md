<a id="cls-Cell"></a>
# `Cell`

Part of the [API reference](../API.md).

```py
Cell(left: 'float', top: 'float', width: 'float', height: 'float', col: 'int', row: 'int', index: 'int') -> 'None'
```

One cell of a grid: an area that knows its column, row and place in the grid.

A cell has everything an area has (left, top, width, height, cx, cy and so on), plus col, row and index, all counted from 0. A cell can be the area of another grid, so grids nest.

```py
import funground as f

f.size(400, 300)
f.background("white")
for cell in f.grid(3, 2, gutter=10):
    if cell.row == 0:    # only the top row
        f.circle(cell.cx, cell.cy, cell.width * 0.5)
```

<a id="cls-Cell-bottom"></a>
## `Cell.bottom`

```py
Cell.bottom  # property
```

The y of the area's bottom edge: top + height.

<a id="cls-Cell-col"></a>
## `Cell.col`

```py
Cell.col  # property
```

The cell's column, counted from 0 at the left.

<a id="cls-Cell-cx"></a>
## `Cell.cx`

```py
Cell.cx  # property
```

The x of the area's centre.

<a id="cls-Cell-cy"></a>
## `Cell.cy`

```py
Cell.cy  # property
```

The y of the area's centre.

<a id="cls-Cell-grid"></a>
## `Cell.grid`

```py
Cell.grid(cols: 'int', rows: 'int', *, gutter: 'float | tuple' = 0) -> "'Grid'"
```

Return a grid of equal cells over this area.

It is the same as f.grid(cols, rows, gutter=gutter, area=this_area). A cell is an area too, so a cell can hold a grid of its own.

| Argument | Meaning |
|---|---|
| `cols` | how many columns. A whole number above 0. |
| `rows` | how many rows. A whole number above 0. |
| `gutter` | the gap between cells. One number is used both across and down. A tuple (column_gutter, row_gutter) sets them apart. The default is 0. |

**Returns.** A Grid. It goes row by row, left to right, like a list of cells.

**Raises.**

- `TypeError`: cols or rows is not a whole number, or a gutter is not a number.
- `ValueError`: cols or rows is 0 or less, a gutter is negative, or the gutters leave no room for the cells.

```py
import funground as f

f.size(400, 300)
f.background("white")
for cell in f.ground.content.grid(4, 3, gutter=8):
    f.circle(cell.cx, cell.cy, cell.width * 0.5)
```

See also: [`inset`](#cls-Cell-inset), [`area`](ground.md#fn-area).

<a id="cls-Cell-height"></a>
## `Cell.height`

```py
Cell.height  # property
```

How high the area is: 0 or more.

<a id="cls-Cell-index"></a>
## `Cell.index`

```py
Cell.index  # property
```

The cell's place in the grid, counted from 0, row by row: row * column_count + col.

<a id="cls-Cell-inset"></a>
## `Cell.inset`

```py
Cell.inset(all: 'float | None' = None, *, top: 'float | None' = None, right: 'float | None' = None, bottom: 'float | None' = None, left: 'float | None' = None) -> "'Area'"
```

Return a smaller area inside this one.

One number moves every edge in by that much. top=, right=, bottom= and left= move one edge each, and a side you name wins over the one number. A side you leave out does not move. A negative number moves that edge out instead, which makes the area bigger, as for a bleed around a page. The area itself does not change.

| Argument | Meaning |
|---|---|
| `all` | how far to move every edge in. The default None moves none of them. |
| `top` | how far to move the top edge down. The default None uses all. |
| `right` | how far to move the right edge left. The default None uses all. |
| `bottom` | how far to move the bottom edge up. The default None uses all. |
| `left` | how far to move the left edge right. The default None uses all. |

**Returns.** A new Area. It may be 0 wide or 0 high.

**Raises.**

- `TypeError`: a side is not a number.
- `ValueError`: the insets are more than the width or the height, which would leave a negative size.

```py
import funground as f

f.size(400, 300)
f.background("white")
page = f.ground.inset(20)
header = page.inset(bottom=page.height - 60)    # the top 60 pixels of the page
f.rect(page.left, page.top, page.width, page.height)
f.rect(header.left, header.top, header.width, header.height)
```

See also: [`grid`](#cls-Cell-grid), [`area`](ground.md#fn-area).

<a id="cls-Cell-left"></a>
## `Cell.left`

```py
Cell.left  # property
```

The x of the area's left edge.

<a id="cls-Cell-right"></a>
## `Cell.right`

```py
Cell.right  # property
```

The x of the area's right edge: left + width.

<a id="cls-Cell-row"></a>
## `Cell.row`

```py
Cell.row  # property
```

The cell's row, counted from 0 at the top.

<a id="cls-Cell-top"></a>
## `Cell.top`

```py
Cell.top  # property
```

The y of the area's top edge.

<a id="cls-Cell-width"></a>
## `Cell.width`

```py
Cell.width  # property
```

How wide the area is: 0 or more.
