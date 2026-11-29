<a id="cls-Control"></a>
# `Control`

Part of the [API reference](../API.md).

```py
Control(label: 'str | None') -> 'None'
```

What a slider, a checkbox and a button share: a label.

You do not make a Control yourself. Use f.create_slider(), f.create_checkbox() and f.create_button().
They sit in a panel below the canvas, in the order you made them. Make them in setup() and read them
in draw().

<a id="cls-Control-label"></a>
## `Control.label`

```py
Control.label  # property
```

The text shown beside the control.

**Returns.** the label, or "" when it has none.

```py
import funground as f

f.size(400, 300)
box = f.create_checkbox("Show grid")
print(box.label)    # Show grid
```

See also: [`create_slider`](interaction_and_controls.md#fn-create_slider), [`create_checkbox`](interaction_and_controls.md#fn-create_checkbox), [`create_button`](interaction_and_controls.md#fn-create_button).

<a id="cls-Control-visible"></a>
## `Control.visible`

```py
Control.visible(flag=<not given>)
```

Read whether the control is shown, or hide or show it.

A hidden control is not drawn and cannot be pressed, dragged or clicked. Its space in the panel stays
blank, so the panel keeps its height and nothing moves when you show it again. It keeps its value.
value(), checked() and clicked() still work while it is hidden. You can call visible() in draw().

| Argument | Meaning |
|---|---|
| `flag` | True to show the control, False to hide it. Leave it out to read. |

**Returns.** True or False when you leave flag out. None when you set it.

```py
import funground as f

f.size(400, 300)
size = f.create_slider(10, 100, 50)
size.visible(False)
print(size.visible())    # False
```

See also: `value`, `checked`, [`create_slider`](interaction_and_controls.md#fn-create_slider).
