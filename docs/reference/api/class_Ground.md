<a id="cls-Ground"></a>
# `Ground`

Part of the [API reference](../API.md).

```py
Ground(left: 'float', top: 'float', width: 'float', height: 'float', margin: 'tuple' = (0, 0, 0, 0)) -> 'None'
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

<a id="cls-Ground-bottom"></a>
## `Ground.bottom`

```py
Ground.bottom  # property
```

The y of the area's bottom edge: top + height.

<a id="cls-Ground-content"></a>
## `Ground.content`

```py
Ground.content  # property
```

The area inside the margins. With no margin it is this same object, and its own margin is (0, 0, 0, 0).

<a id="cls-Ground-cx"></a>
## `Ground.cx`

```py
Ground.cx  # property
```

The x of the area's centre.

<a id="cls-Ground-cy"></a>
## `Ground.cy`

```py
Ground.cy  # property
```

The y of the area's centre.

<a id="cls-Ground-grid"></a>
## `Ground.grid`

```py
Ground.grid(cols: 'int', rows: 'int', *, gutter: 'float | tuple' = 0) -> "'Grid'"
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

See also: [`inset`](#cls-Ground-inset), [`area`](ground.md#fn-area).

<a id="cls-Ground-height"></a>
## `Ground.height`

```py
Ground.height  # property
```

How high the area is: 0 or more.

<a id="cls-Ground-inset"></a>
## `Ground.inset`

```py
Ground.inset(all: 'float | None' = None, *, top: 'float | None' = None, right: 'float | None' = None, bottom: 'float | None' = None, left: 'float | None' = None) -> "'Area'"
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

See also: [`grid`](#cls-Ground-grid), [`area`](ground.md#fn-area).

<a id="cls-Ground-left"></a>
## `Ground.left`

```py
Ground.left  # property
```

The x of the area's left edge.

<a id="cls-Ground-margin"></a>
## `Ground.margin`

```py
Ground.margin  # property
```

The margins as (top, right, bottom, left). (0, 0, 0, 0) when there are none.

<a id="cls-Ground-right"></a>
## `Ground.right`

```py
Ground.right  # property
```

The x of the area's right edge: left + width.

<a id="cls-Ground-top"></a>
## `Ground.top`

```py
Ground.top  # property
```

The y of the area's top edge.

<a id="cls-Ground-width"></a>
## `Ground.width`

```py
Ground.width  # property
```

How wide the area is: 0 or more.
