<a id="cls-Area"></a>
# `Area`

Part of the [API reference](../API.md).

```py
Area(left: 'float', top: 'float', width: 'float', height: 'float') -> 'None'
```

A rectangle on the canvas, kept as a value.

An area has a left edge, a top edge, a width and a height, in canvas units. It also gives its right and bottom edges and its centre. Make one with f.area(x, y, w, h). f.ground, f.ground.content and every cell of a grid are areas too, so anything that takes an area takes them.

An area never changes. inset() and grid() give new values. An area may be 0 wide or 0 high, but never less.

```py
import funground as f

f.size(400, 300)
f.background("white")
panel = f.area(40, 40, 300, 200)
f.rect(panel.left, panel.top, panel.width, panel.height)
f.circle(panel.cx, panel.cy, 20)
```

<a id="cls-Area-bottom"></a>
## `Area.bottom`

```py
Area.bottom  # property
```

The y of the area's bottom edge: top + height.

<a id="cls-Area-cx"></a>
## `Area.cx`

```py
Area.cx  # property
```

The x of the area's centre.

<a id="cls-Area-cy"></a>
## `Area.cy`

```py
Area.cy  # property
```

The y of the area's centre.

<a id="cls-Area-grid"></a>
## `Area.grid`

```py
Area.grid(cols: 'int', rows: 'int', *, gutter: 'float | tuple' = 0) -> "'Grid'"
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

See also: [`inset`](#cls-Area-inset), [`area`](ground.md#fn-area).

<a id="cls-Area-height"></a>
## `Area.height`

```py
Area.height  # property
```

How high the area is: 0 or more.

<a id="cls-Area-inset"></a>
## `Area.inset`

```py
Area.inset(all: 'float | None' = None, *, top: 'float | None' = None, right: 'float | None' = None, bottom: 'float | None' = None, left: 'float | None' = None) -> "'Area'"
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

See also: [`grid`](#cls-Area-grid), [`area`](ground.md#fn-area).

<a id="cls-Area-left"></a>
## `Area.left`

```py
Area.left  # property
```

The x of the area's left edge.

<a id="cls-Area-right"></a>
## `Area.right`

```py
Area.right  # property
```

The x of the area's right edge: left + width.

<a id="cls-Area-top"></a>
## `Area.top`

```py
Area.top  # property
```

The y of the area's top edge.

<a id="cls-Area-width"></a>
## `Area.width`

```py
Area.width  # property
```

How wide the area is: 0 or more.
