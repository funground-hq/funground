<a id="colour"></a>
# Colour

Part of the [API reference](../API.md).

<a id="fn-background"></a>
## `f.background`

```py
f.background(color: Color, *more: float) -> None
```

Fill the whole canvas with one colour.

It ignores the fill, the stroke, the transform and any clip. Call it near the start of draw() to clear the last frame. Leave it out when you want trails. Inside a ``with f.layer(...)`` block it clears that layer. Inside a function drawn by variations(), it paints that version's whole picture.

A colour can be written in these ways:

- A name: `f.background("gold")`.
- A hex string: `f.background("#F05A45")`.
- One number, a grey: `f.background(200)`. 0 is black and 255 is white.
- Two numbers, a grey and how see-through it is: `f.background(200, 128)`. 255 is solid and 0 is invisible.
- Three numbers, red, green and blue: `f.background(255, 99, 71)`.
- Four numbers, red, green, blue and how see-through: `f.background(255, 99, 71, 128)`.
- A tuple of three or four numbers: `f.background((255, 99, 71))`.
- A colour from `f.color()`: `f.background(f.color("tomato"))`.
- A gradient: `f.background(f.linear_gradient(0, 0, 400, 0, ["gold", "tomato"]))`.

The numbers follow the colour mode (see color_mode()). The examples above are for the start mode, where each number goes from 0 to 255. Only numbers can be followed by more numbers. A name, a hex string, a colour or a gradient followed by more numbers is an error.

| Argument | Meaning |
|---|---|
| `color` | the colour, written in any of the ways above. |

**Raises.**

- `ValueError`: the colour is not understood, or numbers follow a name or gradient.

```py
import funground as f

f.size(400, 300)
f.background(30, 30, 60)    # red, green, blue
f.fill("white")
f.circle(200, 150, 100)
```

See also: [`clear`](#fn-clear), [`fill`](fill_and_stroke.md#fn-fill), [`color_mode`](#fn-color_mode).

<a id="fn-clear"></a>
## `f.clear`

```py
f.clear() -> None
```

Make the whole canvas transparent.

A PNG saved afterwards keeps the transparency. The window shows it as black.

See also: [`background`](#fn-background), [`erase`](fill_and_stroke.md#fn-erase), [`save`](saving.md#fn-save).

<a id="fn-color"></a>
## `f.color`

```py
f.color(*values: Any) -> Color
```

Make a colour that you can read and reuse.

You can pass it to fill(), stroke(), background() and so on. It has these parts: red, green, blue and alpha (each 0 to 255), hue (0 to 360), and saturation, brightness and lightness (each 0 to 100). Numbers follow the colour mode. A tuple always means red, green, blue. Use hsb() or hsl() to give a hue.

| Argument | Meaning |
|---|---|
| `values` | one colour (a name, a hex string, a tuple or another colour), or one grey number, or a grey and alpha, or three or four numbers (red, green, blue and optional alpha). |

**Returns.** A colour with parts such as .red, .green, .blue, .alpha, .hue, .saturation, .brightness and .lightness.

**Raises.**

- `ValueError`: there are no values, or more than four, or the colour is not understood.

```py
import funground as f

c = f.color("tomato")
print(c.red, c.hue)
```

See also: [`hsb`](#fn-hsb), [`hsl`](#fn-hsl), [`lerp_color`](#fn-lerp_color), [`color_mode`](#fn-color_mode).

<a id="fn-color_mode"></a>
## `f.color_mode`

```py
f.color_mode(mode: CONSTANTS.COLOR_MODE, max1: float | None = None, max2: float | None = None, max3: float | None = None, max_alpha: float | None = None) -> None
```

Choose how numbers become a colour.

It affects colours given as numbers. Names, hex strings and colour objects are not affected. Each mode remembers its own ranges. The choice is saved by push() and brought back by pop().

| Argument | Meaning |
|---|---|
| `mode` | "rgb" (the default; ranges 255), "hsb" or "hsl" (ranges 360, 100, 100, and opacity 0 to 1). |
| `max1` | with only this one, it sets the top of all four ranges. With max2 and max3 as well, it is the top of the first (red or hue). |
| `max2` | the top of the second range (green or saturation). |
| `max3` | the top of the third range (blue, brightness or lightness). |
| `max_alpha` | the top of the opacity range. Leave it out to keep the opacity range. |

**Raises.**

- `ValueError`: the mode is unknown, a range is not a number above 0, or exactly two ranges are given.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.color_mode("hsb", 360, 100, 100)    # hue, saturation, brightness
f.fill(200, 80, 90)
f.circle(200, 150, 160)
```

See also: [`color`](#fn-color), [`hsb`](#fn-hsb), [`hsl`](#fn-hsl), [`fill`](fill_and_stroke.md#fn-fill).

<a id="fn-hsb"></a>
## `f.hsb`

```py
f.hsb(hue: float, saturation: float, brightness: float, alpha: float = 255) -> Color
```

Make a colour from hue, saturation and brightness.

The ranges are always these, whatever the colour mode is.

| Argument | Meaning |
|---|---|
| `hue` | the colour wheel position, 0 to 360. It wraps round. |
| `saturation` | how strong the colour is, 0 to 100. |
| `brightness` | how light it is, 0 to 100. |
| `alpha` | the opacity, 0 (invisible) to 255 (solid). The default is 255. |

**Returns.** A colour, as from color().

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill(f.hsb(200, 80, 90))
f.circle(200, 150, 160)
```

See also: [`hsl`](#fn-hsl), [`color`](#fn-color), [`color_mode`](#fn-color_mode).

<a id="fn-hsl"></a>
## `f.hsl`

```py
f.hsl(hue: float, saturation: float, lightness: float, alpha: float = 255) -> Color
```

Make a colour from hue, saturation and lightness.

The ranges are always these, whatever the colour mode is.

| Argument | Meaning |
|---|---|
| `hue` | the colour wheel position, 0 to 360. It wraps round. |
| `saturation` | how strong the colour is, 0 to 100. |
| `lightness` | how light it is, 0 to 100. |
| `alpha` | the opacity, 0 (invisible) to 255 (solid). The default is 255. |

**Returns.** A colour, as from color().

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill(f.hsl(30, 90, 60))
f.circle(200, 150, 160)
```

See also: [`hsb`](#fn-hsb), [`color`](#fn-color), [`color_mode`](#fn-color_mode).

<a id="fn-cmyk"></a>
## `f.cmyk`

```py
f.cmyk(cyan: float, magenta: float, yellow: float, black: float, alpha: float = 255) -> Color
```

Make a colour from printing inks: cyan, magenta, yellow and black.

Use it where you want an exact print colour. A PDF you save holds exactly these ink amounts, so a print shop gets your numbers, not a guess. On the screen, in a PNG and in an SVG the colour is shown as the nearest red, green and blue. That is an approximation: a screen cannot show ink. The ranges are always these, whatever the colour mode is.

| Argument | Meaning |
|---|---|
| `cyan` | the cyan ink, 0 to 100. |
| `magenta` | the magenta ink, 0 to 100. |
| `yellow` | the yellow ink, 0 to 100. |
| `black` | the black ink, 0 to 100. |
| `alpha` | the opacity, 0 (invisible) to 255 (solid). The default is 255. |

**Returns.** A colour, as from color(). Its .cmyk part holds the four ink amounts.

**Raises.**

- `ValueError`: an ink is not a number from 0 to 100, or the alpha is not from 0 to 255.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill(f.cmyk(0, 80, 100, 0))    # for print: cyan, magenta, yellow, black
f.circle(200, 150, 160)
f.save("poster.pdf")
```

See also: [`hsb`](#fn-hsb), [`color`](#fn-color), [`save`](saving.md#fn-save), [`lerp_color`](#fn-lerp_color).

<a id="fn-lerp_color"></a>
## `f.lerp_color`

```py
f.lerp_color(c1: Color, c2: Color, amount: float) -> Color
```

Return a colour part of the way between two colours.

It mixes red, green, blue and alpha.

| Argument | Meaning |
|---|---|
| `c1` | the first colour, in any form that fill() takes. |
| `c2` | the second colour. |
| `amount` | from 0 to 1. 0 gives c1, 1 gives c2 and 0.5 is halfway. |

**Returns.** A colour, as from color().

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill(f.lerp_color("red", "blue", 0.5))    # halfway between
f.circle(200, 150, 160)
```

See also: [`color`](#fn-color), [`lerp`](maths.md#fn-lerp), [`linear_gradient`](#fn-linear_gradient).

<a id="fn-linear_gradient"></a>
## `f.linear_gradient`

```py
f.linear_gradient(x1: float, y1: float, x2: float, y2: float, colors: Any, stops: Any = None) -> Gradient
```

Make a gradient: colours blended along a line.

Use it like a colour in fill(), stroke() or background().

| Argument | Meaning |
|---|---|
| `x1`, `y1` | where the line starts (the first colour). |
| `x2`, `y2` | where the line ends (the last colour). |
| `colors` | a list of colours, in any form that fill() takes. |
| `stops` | where each colour sits along the line, from 0 to 1. The default None spaces them evenly. |

**Returns.** A gradient. Give it to fill(), stroke() or background().

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill(f.linear_gradient(100, 0, 300, 0, ["red", "blue"]))
f.rect(100, 60, 200, 180)
```

See also: [`radial_gradient`](#fn-radial_gradient), [`fill`](fill_and_stroke.md#fn-fill), [`lerp_color`](#fn-lerp_color).

<a id="fn-radial_gradient"></a>
## `f.radial_gradient`

```py
f.radial_gradient(x: float, y: float, radius: float, colors: Any, stops: Any = None) -> Gradient
```

Make a gradient: colours blended outward from a point.

The first colour is at the centre. Use it like a colour in fill(), stroke() or background().

| Argument | Meaning |
|---|---|
| `x`, `y` | the centre. |
| `radius` | the distance where the last colour is reached, in pixels. |
| `colors` | a list of colours, in any form that fill() takes. |
| `stops` | where each colour sits, from 0 (centre) to 1 (the radius). The default None spaces them evenly. |

**Returns.** A gradient. Give it to fill(), stroke() or background().

```py
import funground as f

f.size(400, 300)
f.background(f.radial_gradient(200, 150, 250, ["white", "navy"]))
```

See also: [`linear_gradient`](#fn-linear_gradient), [`fill`](fill_and_stroke.md#fn-fill).
