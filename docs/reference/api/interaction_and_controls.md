<a id="interaction-and-controls"></a>
# Interaction and controls

Part of the [API reference](../API.md).

<a id="fn-key_down"></a>
## `f.key_down`

```py
f.key_down(key: 'CONSTANTS.KEY | str | int') -> 'bool'
```

Return whether a key is held down right now.

Escape also closes the sketch. With no window, no key is ever down.

| Argument | Meaning |
|---|---|
| `key` | "left", "right", "up", "down", "space", "enter", "escape", or a single character such as "a" or "7". Capitals do not matter. A whole number is passed to the window system as its own key code, for keys with no name here. |

**The words for `key`.**

| Word | What it does |
|---|---|
| `"left"` | The left arrow key. |
| `"right"` | The right arrow key. |
| `"up"` | The up arrow key. |
| `"down"` | The down arrow key. |
| `"space"` | The space bar. |
| `"enter"` | The Enter (Return) key. |
| `"escape"` | The Esc key. On the desktop it also closes the sketch's window. |

**Returns.** True while the key is held.

**Raises.**

- `ValueError`: the name is not one of those.

```py
import funground as f

f.size(400, 300)
x = 200

def draw():
    global x
    f.background("white")
    if f.key_down("left"):
        x -= 3
    f.circle(x, 150, 60)

f.run()
```

See also: `is_key_pressed`, `key`, `key_code`.

<a id="fn-cursor"></a>
## `f.cursor`

```py
f.cursor(kind: 'CONSTANTS.CURSOR' = 'arrow') -> 'None'
```

Choose the shape of the mouse pointer over the canvas.

| Argument | Meaning |
|---|---|
| `kind` | "arrow" (the default), "cross", "hand", "move", "text" or "wait". |

**The words for `kind`.**

| Word | What it does |
|---|---|
| `"arrow"` | The usual pointer. The default. |
| `"cross"` | A thin cross, for aiming at a point. |
| `"hand"` | A pointing hand, as over a link: something can be clicked. |
| `"move"` | Four arrows: something can be dragged. |
| `"text"` | The I-beam: text can be typed or selected. |
| `"wait"` | The busy pointer (an hourglass or a spinning circle). |

**Raises.**

- `ValueError`: the kind is not one of those names.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.rect(100, 100, 200, 100)
f.cursor("hand")    # the pointer becomes a hand
```

See also: [`no_cursor`](#fn-no_cursor).

<a id="fn-no_cursor"></a>
## `f.no_cursor`

```py
f.no_cursor() -> 'None'
```

Hide the mouse pointer over the canvas.

Use cursor() to show it again.

See also: [`cursor`](#fn-cursor).

<a id="fn-create_button"></a>
## `f.create_button`

```py
f.create_button(label: 'str') -> 'Button'
```

Make a button in the panel below the canvas.

Make it in setup(), and read it in draw().

| Argument | Meaning |
|---|---|
| `label` | the text on the button. |

**Returns.** A Button. button.clicked() is True once for each click since it was last asked.

```py
import funground as f

f.size(400, 300)
reset = f.create_button("reset")

def draw():
    if f.frame_count == 1 or reset.clicked():
        f.background("white")
    f.circle(f.mouse_x, f.mouse_y, 20)

f.run()
```

See also: [`create_slider`](#fn-create_slider), [`create_checkbox`](#fn-create_checkbox).

<a id="fn-create_checkbox"></a>
## `f.create_checkbox`

```py
f.create_checkbox(label: 'str', checked: 'bool' = False) -> 'Checkbox'
```

Make a tick box in the panel below the canvas.

Make it in setup(), and read it in draw().

| Argument | Meaning |
|---|---|
| `label` | the text beside the box. |
| `checked` | whether it starts ticked. The default is False. |

**Returns.** A Checkbox. box.checked() reads it. box.checked(True) sets it.

```py
import funground as f

f.size(400, 300)
grid = f.create_checkbox("grid", True)

def draw():
    f.background("white")
    if grid.checked():
        f.line(0, 0, f.width, f.height)
    f.circle(200, 150, 100)

f.run()
```

See also: [`create_slider`](#fn-create_slider), [`create_button`](#fn-create_button).

<a id="fn-create_slider"></a>
## `f.create_slider`

```py
f.create_slider(low: 'float', high: 'float', value: 'float | None' = None, step: 'float | None' = None, label: 'str | None' = None) -> 'Slider'
```

Make a slider in a panel below the canvas.

Make it in setup() (or at the top of the file) and keep it in a variable. Read it in draw(). The panel is not part of the picture: it is not in f.width or f.height, saves, or get(). Making a control inside draw(), or in a script, is a RuntimeError. Without a window the slider keeps its value.

| Argument | Meaning |
|---|---|
| `low`, `high` | the smallest and largest value. low must be below high. |
| `value` | where the slider starts. The default None starts at low. |
| `step` | the size of each move. The default None moves smoothly. It must be above 0. |
| `label` | the text beside the slider. The default None has no label. |

**Returns.** A Slider. slider.value() reads the value. slider.value(v) sets it.

**Raises.**

- `ValueError`: low is not below high, or step is 0 or less.

```py
import funground as f

f.size(400, 300)
size = f.create_slider(10, 100, 40, step=5, label="size")

def draw():
    f.background("white")
    f.circle(200, 150, size.value())

f.run()
```

See also: [`create_checkbox`](#fn-create_checkbox), [`create_button`](#fn-create_button).
