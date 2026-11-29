<a id="paths-and-clipping"></a>
# Paths and clipping

Part of the [API reference](../API.md).

<a id="fn-path"></a>
## `f.path`

```py
f.path() -> 'PathBuilder'
```

Make a new, empty path that you can reuse.

Chain its methods, each of which returns the builder: move_to(x, y), line_to(x, y), curve_to(cx1, cy1, cx2, cy2, x, y), quad_to(cx, cy, x, y), close(), rect(), ellipse(), circle() and polygon(). Draw it with draw_path(), or use it with clip(). Only closed paths are filled.

**Returns.** A path builder. It also has union(), intersection(), difference(), xor(), expand_stroke(), bounds(), contains(), translate(), scale(), rotate() and copy().

```py
import funground as f

f.size(400, 300)
f.background("white")
tri = f.path().move_to(0, 0).line_to(120, 0).line_to(60, -90).close()
f.translate(140, 200)
f.draw_path(tri)
```

See also: [`draw_path`](#fn-draw_path), [`clip`](#fn-clip), [`text_path`](text_and_fonts.md#fn-text_path), [`svg_paths`](images_and_svg.md#fn-svg_paths).

<a id="fn-draw_path"></a>
## `f.draw_path`

```py
f.draw_path(path: 'PathBuilder') -> 'None'
```

Draw a path made with path().

It is filled (if it is closed) and then stroked, with the current style and transform.

| Argument | Meaning |
|---|---|
| `path` | the path to draw. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.draw_path(f.path().circle(200, 150, 160))
```

See also: [`path`](#fn-path), [`clip`](#fn-clip), [`text_path`](text_and_fonts.md#fn-text_path).

<a id="fn-clip"></a>
## `f.clip`

```py
f.clip(path: 'PathBuilder') -> 'None'
```

Limit later drawing to the inside of a path.

The path is treated as closed and follows the current transform. The clip lasts until the enclosing pop() or the end of the saved_state() block, so put it inside one. background() ignores the clip.

| Argument | Meaning |
|---|---|
| `path` | a path made with path() or text_path(). |

```py
import funground as f

f.size(400, 300)
f.background("white")
with f.saved_state():
    f.clip(f.path().circle(200, 150, 200))    # draw only inside the circle
    f.fill("gold")
    f.rect(0, 0, f.width, f.height)
```

See also: [`no_clip`](#fn-no_clip), [`path`](#fn-path), [`saved_state`](transforms_and_the_state_stack.md#fn-saved_state).

<a id="fn-no_clip"></a>
## `f.no_clip`

```py
f.no_clip() -> 'None'
```

Remove clipping.

It lasts until the enclosing pop() or the end of the saved_state() block, which brings the previous clip back.

See also: [`clip`](#fn-clip), [`saved_state`](transforms_and_the_state_stack.md#fn-saved_state).
