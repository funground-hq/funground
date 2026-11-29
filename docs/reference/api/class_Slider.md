<a id="cls-Slider"></a>
# `Slider`

Part of the [API reference](../API.md).

```py
Slider(low, high, value=None, step=None, label=None) -> 'None'
```

A control that holds a number between a low and a high end. You drag it in the panel below the canvas.

You get one from f.create_slider(low, high, value, step, label). Make it in setup(). In draw(), read
it with slider.value(). It starts at value, or at low if you give none. If you give a step, the value
moves in jumps of that size from low. Whole numbers in give whole numbers out, when low and step are
both whole.

```py
import funground as f

f.size(400, 300)
size_slider = f.create_slider(10, 200, 50, label="size")

def draw():
    f.background("white")
    f.circle(200, 150, size_slider.value())

f.run()
```

<a id="cls-Slider-high"></a>
## `Slider.high`

```py
Slider.high  # property
```

The largest value the slider can have.

**Returns.** the high end, as given.

See also: [`low`](#cls-Slider-low), [`step`](#cls-Slider-step).

<a id="cls-Slider-label"></a>
## `Slider.label`

```py
Slider.label  # property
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

<a id="cls-Slider-low"></a>
## `Slider.low`

```py
Slider.low  # property
```

The smallest value the slider can have.

**Returns.** the low end, as given.

See also: [`high`](#cls-Slider-high), [`step`](#cls-Slider-step).

<a id="cls-Slider-step"></a>
## `Slider.step`

```py
Slider.step  # property
```

The size of each jump of the slider.

**Returns.** the step as given, or None when the slider moves smoothly.

See also: [`low`](#cls-Slider-low), [`high`](#cls-Slider-high).

<a id="cls-Slider-text"></a>
## `Slider.text`

```py
Slider.text() -> 'str'
```

The value as the panel shows it.

**Returns.** the value as text. A step of 0.1 gives one decimal place.

```py
import funground as f

f.size(400, 300)
s = f.create_slider(0, 1, 0.5, 0.1)
print(s.text())    # 0.5
```

See also: [`value`](#cls-Slider-value).

<a id="cls-Slider-value"></a>
## `Slider.value`

```py
Slider.value(v=<not given>)
```

Read the slider's number, or set it.

With no argument it reads the value. With a number it sets the value, which is kept between low and
high and rounded to the step. It changes in the panel too.

| Argument | Meaning |
|---|---|
| `v` | the new value. Leave it out to read the value. |

**Returns.** the value when you leave v out. None when you set it.

**Raises.**

- `TypeError`: if v is not a number.
- `ValueError`: if v is infinity or nan.

```py
import funground as f

f.size(400, 300)
s = f.create_slider(0, 1, 0.5)
print(s.value())    # 0.5
s.value(0.8)
print(s.value())    # 0.8
```

See also: [`text`](#cls-Slider-text), [`low`](#cls-Slider-low), [`high`](#cls-Slider-high).

<a id="cls-Slider-visible"></a>
## `Slider.visible`

```py
Slider.visible(flag=<not given>)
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

See also: [`value`](#cls-Slider-value), `checked`, [`create_slider`](interaction_and_controls.md#fn-create_slider).
