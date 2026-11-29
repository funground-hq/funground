<a id="transforms-and-the-state-stack"></a>
# Transforms and the state stack

Part of the [API reference](../API.md).

<a id="fn-translate"></a>
## `f.translate`

```py
f.translate(dx: 'float', dy: 'float') -> 'None'
```

Move the origin.

Everything drawn after this is shifted by (dx, dy). Transforms add up, and they apply to shapes, text, paths and clips. Order matters: translate then rotate turns about the new origin. The stack is reset at the start of every draw().

| Argument | Meaning |
|---|---|
| `dx` | how far to move to the right, in pixels. |
| `dy` | how far to move down, in pixels. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.translate(f.width / 2, f.height / 2)    # (0, 0) is now the middle
f.circle(0, 0, 100)
```

See also: [`rotate`](#fn-rotate), [`scale`](#fn-scale), [`push`](#fn-push), [`pop`](#fn-pop).

<a id="fn-rotate"></a>
## `f.rotate`

```py
f.rotate(degrees: 'float') -> 'None'
```

Turn later drawing about the current origin.

Degrees are used. 90 is a quarter turn clockwise on the screen. Each call adds to the turns before it.

| Argument | Meaning |
|---|---|
| `degrees` | the angle, in degrees. Use radians() or degrees() to convert if you work in radians. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.translate(200, 150)
f.rotate(45)
f.rect(-80, -50, 160, 100)
```

See also: [`translate`](#fn-translate), [`scale`](#fn-scale), [`radians`](maths.md#fn-radians), [`push`](#fn-push).

<a id="fn-scale"></a>
## `f.scale`

```py
f.scale(sx: 'float', sy: 'float | None' = None) -> 'None'
```

Grow or shrink later drawing about the origin.

Each call multiplies the scale already in force.

| Argument | Meaning |
|---|---|
| `sx` | the factor sideways. 2 doubles, 0.5 halves. If sy is left out it is used both ways. |
| `sy` | the factor up and down. The default None means the same as sx. |

**Raises.**

- `ValueError`: a factor is 0.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.scale(2)    # everything after this is twice as big
f.rect(20, 20, 60, 40)
f.scale(1, 0.5)    # then half as tall again
f.rect(20, 80, 60, 40)
```

See also: [`translate`](#fn-translate), [`rotate`](#fn-rotate), [`push`](#fn-push).

<a id="fn-shear_x"></a>
## `f.shear_x`

```py
f.shear_x(degrees: 'float') -> 'None'
```

Slant later drawing sideways.

Each point moves along x by tan(degrees) times its y.

| Argument | Meaning |
|---|---|
| `degrees` | the slant, in degrees. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.shear_x(20)    # slants the drawing by 20 degrees
f.rect(100, 60, 120, 160)
```

See also: [`shear_y`](#fn-shear_y), [`apply_matrix`](#fn-apply_matrix).

<a id="fn-shear_y"></a>
## `f.shear_y`

```py
f.shear_y(degrees: 'float') -> 'None'
```

Slant later drawing up or down.

Each point moves along y by tan(degrees) times its x.

| Argument | Meaning |
|---|---|
| `degrees` | the slant, in degrees. |

See also: [`shear_x`](#fn-shear_x), [`apply_matrix`](#fn-apply_matrix).

<a id="fn-apply_matrix"></a>
## `f.apply_matrix`

```py
f.apply_matrix(a: 'float', b: 'float', c: 'float', d: 'float', e: 'float', f: 'float') -> 'None'
```

Multiply a whole transform into later drawing.

A point (x, y) goes to x' = a*x + c*y + e and y' = b*x + d*y + f.

| Argument | Meaning |
|---|---|
| `a`, `b`, `c`, `d` | the four numbers that stretch, turn and slant. a and d are the sideways and up-and-down scale. |
| `e`, `f` | how far to move along x and y, in pixels. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.apply_matrix(1, 0, 0.5, 1, 0, 0)    # a slant, written as six numbers
f.rect(100, 60, 120, 160)
```

See also: [`translate`](#fn-translate), [`rotate`](#fn-rotate), [`scale`](#fn-scale), [`shear_x`](#fn-shear_x), [`reset_matrix`](#fn-reset_matrix).

<a id="fn-reset_matrix"></a>
## `f.reset_matrix`

```py
f.reset_matrix() -> 'None'
```

Forget every translate, rotate, scale and shear so far.

It lasts until the enclosing pop().

See also: [`translate`](#fn-translate), [`push`](#fn-push), [`pop`](#fn-pop).

<a id="fn-push"></a>
## `f.push`

```py
f.push() -> 'None'
```

Save the current transform and style.

pop() brings them back. The style includes fill, stroke, stroke width, text settings, modes and clip. If you forget a pop(), funground pops for you at the end of draw() and prints a warning.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.push()
f.translate(200, 150)
f.rotate(30)
f.rect(-80, -40, 160, 80)
f.pop()    # the turn is undone
f.rect(20, 20, 60, 40)
```

See also: [`pop`](#fn-pop), [`saved_state`](#fn-saved_state).

<a id="fn-pop"></a>
## `f.pop`

```py
f.pop() -> 'None'
```

Restore the transform and style saved by the last push().

A pop() with nothing to restore prints a warning and is ignored.

See also: [`push`](#fn-push), [`saved_state`](#fn-saved_state).

<a id="fn-saved_state"></a>
## `f.saved_state`

```py
f.saved_state() -> 'AbstractContextManager[None]'
```

Return a ``with`` block that saves and restores the transform and style.

It does push() on entry and pop() on exit, even if the block raises an error.

**Returns.** A context manager. Use it as ``with f.saved_state():``.

```py
import funground as f

f.size(400, 300)
f.background("white")
with f.saved_state():    # the turn is undone at the end of the block
    f.translate(200, 150)
    f.rotate(30)
    f.rect(-80, -40, 160, 80)
f.rect(20, 20, 60, 40)
```

See also: [`push`](#fn-push), [`pop`](#fn-pop).
