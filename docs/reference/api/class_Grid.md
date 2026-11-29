<a id="cls-Grid"></a>
# `Grid`

Part of the [API reference](../API.md).

```py
Grid(area, cols: 'int', rows: 'int', gutter: 'float | tuple' = 0) -> 'None'
```

An area divided into equal cells, with gutters between them.

f.grid() and area.grid() make one. A grid works like a list of its cells, row by row, left to right: a for loop goes through them, len() counts them, g[0] is the top-left cell and g[-1] the last one, and g[2:5] gives a list. It also finds cells by column and row, joins cells into larger areas, and draws guide lines to help you see the layout.

A grid never changes. Columns, rows and cells are all counted from 0.

```py
import funground as f

f.size(400, 300)
f.background("white")
g = f.grid(4, 3, gutter=10)
for cell in g:
    f.circle(cell.cx, cell.cy, cell.width * 0.6)
banner = g.span(0, 0, cols=4)    # the whole top row
f.rect(banner.left, banner.top, banner.width, banner.height)
```

<a id="cls-Grid-area"></a>
## `Grid.area`

```py
Grid.area  # property
```

The area the grid divides.

<a id="cls-Grid-cell"></a>
## `Grid.cell`

```py
Grid.cell(col: 'int', row: 'int') -> 'Cell'
```

Return the cell at a column and a row.

Both count from 0, so g.cell(0, 0) is the top-left cell. It is the same cell as g[row * g.column_count + col].

| Argument | Meaning |
|---|---|
| `col` | the column, from 0 at the left. |
| `row` | the row, from 0 at the top. |

**Returns.** The Cell.

**Raises.**

- `TypeError`: col or row is not a whole number.
- `IndexError`: there is no such column or row. The message says which ones there are.

```py
import funground as f

f.size(400, 300)
f.background("white")
corner = f.grid(3, 3).cell(2, 0)    # column 2, row 0
f.rect(corner.left, corner.top, corner.width, corner.height)
```

See also: [`span`](#cls-Grid-span), [`columns`](#cls-Grid-columns), [`rows`](#cls-Grid-rows).

<a id="cls-Grid-column_count"></a>
## `Grid.column_count`

```py
Grid.column_count  # property
```

How many columns the grid has.

<a id="cls-Grid-columns"></a>
## `Grid.columns`

```py
Grid.columns  # property
```

The columns as a list of areas, left to right, each as high as the whole grid.

<a id="cls-Grid-gutter"></a>
## `Grid.gutter`

```py
Grid.gutter  # property
```

The gaps between cells, as (column_gutter, row_gutter).

<a id="cls-Grid-row_count"></a>
## `Grid.row_count`

```py
Grid.row_count  # property
```

How many rows the grid has.

<a id="cls-Grid-rows"></a>
## `Grid.rows`

```py
Grid.rows  # property
```

The rows as a list of areas, top to bottom, each as wide as the whole grid.

<a id="cls-Grid-show"></a>
## `Grid.show`

```py
Grid.show(*, color='#1e90ff', in_files: 'bool' = False) -> 'None'
```

Draw thin guide lines that show the grid: the outline of its area and of every cell.

Guides help you see a layout while you work. They are drawn over everything else in the window, and they are not part of the picture: they are left out of every saved file (PNG, PDF, SVG, f.keep(), save_frames(), GIFs and movies), and get() and pixels do not see them. Give in_files=True to make them ordinary drawing instead, so they are saved too; then later drawing can cover them.

The lines are 1 unit wide and follow the current transform. show() does not change the fill, stroke, transform, clip or anything else. In an animated sketch the guides last one frame, so call show() in draw().

| Argument | Meaning |
|---|---|
| `color` | the colour of the lines. The default is a clear blue. |
| `in_files` | True draws the guides as ordinary drawing, so saved files have them. The default False shows them only in the window. |

**Raises.**

- `RuntimeError`: it is used inside a ``with f.mark()`` block without in_files=True, or before f.size().

```py
import funground as f

f.size(400, 300)
f.background("white")
g = f.grid(4, 3, gutter=10)
g.show()    # draws the guide lines
g.show(color="red", in_files=True)    # in red, and saved with the file
```

See also: [`cell`](#cls-Grid-cell), [`span`](#cls-Grid-span).

<a id="cls-Grid-span"></a>
## `Grid.span`

```py
Grid.span(col: 'int', row: 'int', cols: 'int' = 1, rows: 'int' = 1) -> 'Area'
```

Return one area that covers several cells, with the gutters between them.

The area starts at the cell (col, row) and is cols cells wide and rows cells high. The gutters inside it are part of it, so its edges line up with the cells around it.

| Argument | Meaning |
|---|---|
| `col` | the column of the top-left cell, from 0. |
| `row` | the row of the top-left cell, from 0. |
| `cols` | how many columns it covers. The default is 1. |
| `rows` | how many rows it covers. The default is 1. |

**Returns.** A new Area.

**Raises.**

- `TypeError`: a value is not a whole number.
- `ValueError`: cols or rows is less than 1.
- `IndexError`: the cells it would cover are not all in the grid. The message says which ones there are.

```py
import funground as f

f.size(400, 300)
f.background("white")
g = f.grid(4, 3, gutter=10)
title = g.span(0, 0, cols=4)    # four cells wide
f.rect(title.left, title.top, title.width, title.height)
```

See also: [`cell`](#cls-Grid-cell), [`columns`](#cls-Grid-columns), [`rows`](#cls-Grid-rows).
