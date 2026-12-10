<a id="fill-and-stroke"></a>
# Fill and stroke

Part of the [API reference](../API.md).

<a id="fn-fill"></a>
## `f.fill`

```py
f.fill(color: Color, *more: float) -> None
```

Set the colour that shapes are filled with.

It applies to the shapes you draw after the call. The start is white. The choice is saved by push() and brought back by pop().

A colour can be written in these ways:

- A name: `f.fill("gold")`.
- A hex string: `f.fill("#F05A45")`.
- One number, a grey: `f.fill(200)`. 0 is black and 255 is white.
- Two numbers, a grey and how see-through it is: `f.fill(200, 128)`. 255 is solid and 0 is invisible.
- Three numbers, red, green and blue: `f.fill(255, 99, 71)`.
- Four numbers, red, green, blue and how see-through: `f.fill(255, 99, 71, 128)`.
- A tuple of three or four numbers: `f.fill((255, 99, 71))`.
- A colour from `f.color()`: `f.fill(f.color("tomato"))`.
- A gradient: `f.fill(f.linear_gradient(0, 0, 400, 0, ["gold", "tomato"]))`.

The numbers follow the colour mode (see color_mode()). The examples above are for the start mode, where each number goes from 0 to 255. Only numbers can be followed by more numbers. A name, a hex string, a colour or a gradient followed by more numbers is an error.

| Argument | Meaning |
|---|---|
| `color` | the colour, written in any of the ways above. |

**Raises.**

- `ValueError`: the colour is not understood, or numbers follow a name or gradient.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("gold")
f.circle(120, 150, 140)
f.fill(255, 99, 71, 128)    # red, green, blue and see-through
f.circle(220, 150, 140)
```

See also: [`no_fill`](#fn-no_fill), [`stroke`](#fn-stroke), [`color_mode`](colour.md#fn-color_mode), [`linear_gradient`](colour.md#fn-linear_gradient).

<a id="fn-no_fill"></a>
## `f.no_fill`

```py
f.no_fill() -> None
```

Do not fill shapes drawn after this.

Only their outlines are drawn. Use fill() to start filling again.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.no_fill()    # only the outline
f.circle(200, 150, 160)
```

See also: [`fill`](#fn-fill), [`no_stroke`](#fn-no_stroke).

<a id="fn-stroke"></a>
## `f.stroke`

```py
f.stroke(color: Color, *more: float) -> None
```

Set the colour of outlines and lines.

It applies to what you draw after the call. The start is black. The choice is saved by push() and brought back by pop().

A colour can be written in these ways:

- A name: `f.stroke("gold")`.
- A hex string: `f.stroke("#F05A45")`.
- One number, a grey: `f.stroke(200)`. 0 is black and 255 is white.
- Two numbers, a grey and how see-through it is: `f.stroke(200, 128)`. 255 is solid and 0 is invisible.
- Three numbers, red, green and blue: `f.stroke(255, 99, 71)`.
- Four numbers, red, green, blue and how see-through: `f.stroke(255, 99, 71, 128)`.
- A tuple of three or four numbers: `f.stroke((255, 99, 71))`.
- A colour from `f.color()`: `f.stroke(f.color("tomato"))`.
- A gradient: `f.stroke(f.linear_gradient(0, 0, 400, 0, ["gold", "tomato"]))`.

The numbers follow the colour mode (see color_mode()). The examples above are for the start mode, where each number goes from 0 to 255. Only numbers can be followed by more numbers. A name, a hex string, a colour or a gradient followed by more numbers is an error.

| Argument | Meaning |
|---|---|
| `color` | the colour, written in any of the ways above. |

**Raises.**

- `ValueError`: the colour is not understood, or numbers follow a name or gradient.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.stroke("navy")
f.stroke_width(6)
f.circle(200, 150, 160)
```

See also: [`no_stroke`](#fn-no_stroke), [`stroke_width`](#fn-stroke_width), [`fill`](#fn-fill).

<a id="fn-no_stroke"></a>
## `f.no_stroke`

```py
f.no_stroke() -> None
```

Do not draw outlines or lines after this.

Use stroke() to start again.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("tomato")
f.no_stroke()    # no outline
f.circle(200, 150, 160)
```

See also: [`stroke`](#fn-stroke), [`no_fill`](#fn-no_fill).

<a id="fn-stroke_width"></a>
## `f.stroke_width`

```py
f.stroke_width(pixels: int) -> None
```

Set how thick outlines and lines are.

The stroke is centred on the edge of the shape: half of it lies outside and half inside. The start is 1. The choice is saved by push() and brought back by pop().

| Argument | Meaning |
|---|---|
| `pixels` | the thickness, in pixels. It must be 1 or more. Fractions such as 2.5 are kept. |

**Raises.**

- `ValueError`: pixels is less than 1.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.stroke_width(12)
f.line(60, 100, 340, 100)
f.stroke_width(3)
f.line(60, 200, 340, 200)
```

See also: [`stroke`](#fn-stroke), [`stroke_cap`](#fn-stroke_cap), [`stroke_join`](#fn-stroke_join), [`stroke_dash`](#fn-stroke_dash).

<a id="fn-stroke_cap"></a>
## `f.stroke_cap`

```py
f.stroke_cap(cap: CONSTANTS.CAP) -> None
```

Choose how the ends of lines look.

| Argument | Meaning |
|---|---|
| `cap` | "round" (the default), "square" (extends past the end by half the width) or "butt" (stops flat at the end). |

**The words for `cap`.**

| Word | What it does |
|---|---|
| `"round"` | Each end of a line is a half circle, so the line reaches half its width past its end points. The default. |
| `"square"` | Each end is squared off half the line's width past its end point. |
| `"butt"` | Each end is cut off flat exactly at its end point. |

**Raises.**

- `ValueError`: the cap is not one of those words.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.stroke_width(30)
f.stroke_cap("butt")    # flat ends; try "round" or "square"
f.line(100, 150, 300, 150)
```

See also: [`stroke_join`](#fn-stroke_join), [`stroke_width`](#fn-stroke_width).

<a id="fn-stroke_join"></a>
## `f.stroke_join`

```py
f.stroke_join(join: CONSTANTS.JOIN) -> None
```

Choose how corners of outlines look.

| Argument | Meaning |
|---|---|
| `join` | "round" (the default), "miter" (sharp) or "bevel" (cut off). |

**The words for `join`.**

| Word | What it does |
|---|---|
| `"round"` | Corners are rounded. The default. |
| `"miter"` | Corners come to a sharp point. A very sharp corner is cut flat instead, so the point does not shoot far out. |
| `"bevel"` | Corners are cut off flat. |

**Raises.**

- `ValueError`: the join is not one of those words.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.stroke_width(20)
f.stroke_join("miter")    # sharp corners; try "round" or "bevel"
f.no_fill()
f.triangle(80, 240, 320, 240, 200, 50)
```

See also: [`miter_limit`](#fn-miter_limit), [`stroke_cap`](#fn-stroke_cap), [`stroke_width`](#fn-stroke_width).

<a id="fn-miter_limit"></a>
## `f.miter_limit`

```py
f.miter_limit(limit: float) -> None
```

Set how far a sharp "miter" corner may stick out.

Past that limit the corner is cut off (bevelled). It matters only when stroke_join is "miter".

| Argument | Meaning |
|---|---|
| `limit` | the ratio of the point's length to the stroke width. The default is 10. It must be 1 or more. |

**Raises.**

- `ValueError`: limit is less than 1.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.stroke_width(14)
f.miter_limit(4)    # very sharp corners are cut off
f.no_fill()
f.triangle(80, 240, 320, 240, 200, 50)
```

See also: [`stroke_join`](#fn-stroke_join).

<a id="fn-stroke_dash"></a>
## `f.stroke_dash`

```py
f.stroke_dash(pattern: float | list[float], offset: float = 0) -> None
```

Draw outlines and lines as dashes.

Use no_dash() for solid lines again.

| Argument | Meaning |
|---|---|
| `pattern` | one length, or a list of lengths that alternate dash, gap, dash, gap and so on. Lengths are in pixels, 0 or more, and not all 0. |
| `offset` | how far into the pattern to start, in pixels. The default is 0. |

**Raises.**

- `ValueError`: the pattern is empty, has a negative length, or is all zeros.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.stroke_width(4)
f.stroke_dash([12, 4])    # 12 pixels drawn, 4 left out
f.line(40, 150, 360, 150)
```

See also: [`no_dash`](#fn-no_dash), [`stroke_width`](#fn-stroke_width).

<a id="fn-no_dash"></a>
## `f.no_dash`

```py
f.no_dash() -> None
```

Draw solid outlines and lines again.

See also: [`stroke_dash`](#fn-stroke_dash).

<a id="fn-shadow"></a>
## `f.shadow`

```py
f.shadow(x_offset: float, y_offset: float, blur: float = 5, color: Color = (0, 0, 0, 128)) -> None
```

Give everything drawn after this a soft shadow.

Stop it with no_shadow(). The choice is saved by push() and brought back by pop().

| Argument | Meaning |
|---|---|
| `x_offset`, `y_offset` | how far the shadow moves from the shape, in pixels. |
| `blur` | how soft the edge is, in pixels, 0 or more. The default is 5. |
| `color` | the shadow colour. The default is black at half strength. |

**Raises.**

- `ValueError`: blur is negative.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.shadow(4, 6, blur=8)    # across, down, softness
f.fill("tomato")
f.circle(200, 150, 140)
```

See also: [`no_shadow`](#fn-no_shadow), [`opacity`](#fn-opacity).

<a id="fn-no_shadow"></a>
## `f.no_shadow`

```py
f.no_shadow() -> None
```

Stop drawing shadows.

See also: [`shadow`](#fn-shadow).

<a id="fn-opacity"></a>
## `f.opacity`

```py
f.opacity(amount: float) -> None
```

Make everything drawn after this see-through.

The choice is saved by push() and brought back by pop().

| Argument | Meaning |
|---|---|
| `amount` | from 0 (invisible) to 255 (solid, the default). |

**Raises.**

- `ValueError`: amount is not a number from 0 to 255.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("navy")
f.circle(150, 150, 140)
f.opacity(128)    # from here on, half see-through
f.circle(250, 150, 140)
```

See also: [`blend_mode`](#fn-blend_mode), [`fill`](#fn-fill), [`tint`](#fn-tint).

<a id="fn-blend_mode"></a>
## `f.blend_mode`

```py
f.blend_mode(mode: CONSTANTS.BLEND) -> None
```

Choose how what you draw next mixes with what is already there.

"multiply" darkens like overlapping inks, "screen" lightens like overlapping lights, and so on: the table below says what each word does. The mode applies to shapes, lines, text and pictures drawn after it, until you choose another. The choice is saved by push() and brought back by pop(). The names are the usual ones in drawing programs (Photoshop, Illustrator, DrawBot's blendMode()); DrawBot's "colorDodge", "colorBurn", "softLight" and "hardLight" are "dodge", "burn", "soft_light" and "hard_light" here, and its "plusLighter" is "add".

| Argument | Meaning |
|---|---|
| `mode` | "normal" (the default), "multiply", "screen", "overlay", "darken", "lighten", "add", "difference", "exclusion", "dodge", "burn", "hard_light", "soft_light", "hue", "saturation", "color" or "luminosity". |

**The words for `mode`.**

| Word | What it does |
|---|---|
| `"normal"` | The new colour covers the old one (see-through only as far as its alpha or opacity() says). |
| `"multiply"` | Multiplies the colours, so the result is always darker: like overlapping inks or colour filters. White leaves the old colour unchanged; black gives black. |
| `"screen"` | The opposite of multiply: the result is always lighter, like two slide projectors on one screen. Black leaves the old colour unchanged; white gives white. |
| `"overlay"` | Multiply where the old colour is dark, screen where it is light: more contrast, keeping the old picture's highlights and shadows. |
| `"darken"` | Keeps the darker of the two colours, channel by channel (red, green and blue separately). |
| `"lighten"` | Keeps the lighter of the two colours, channel by channel. |
| `"add"` | Adds the colours, so overlaps glow and turn white quickly: light added to light. |
| `"difference"` | The difference between the colours: the same colours give black, white turns the old colour into its opposite (a negative). |
| `"exclusion"` | Like difference, with less contrast: white still inverts, mid-grey gives grey. |
| `"dodge"` | Brightens the old colour by the new one; bright new colours burn out to white (color dodge). Black changes nothing. |
| `"burn"` | Darkens the old colour by the new one, with more contrast (color burn). White changes nothing. |
| `"hard_light"` | Multiply where the new colour is dark, screen where it is light: like a harsh spotlight of the new colour. |
| `"soft_light"` | A gentler hard_light: like a soft, diffused light of the new colour. Mid-grey changes nothing. |
| `"hue"` | The new colour's hue with the old colour's saturation and lightness: recolours the old picture. |
| `"saturation"` | The new colour's saturation with the old colour's hue and lightness: makes the old picture more vivid or greyer. |
| `"color"` | The new colour's hue and saturation with the old colour's lightness: tints the old picture while keeping its shading. |
| `"luminosity"` | The new colour's lightness with the old colour's hue and saturation: the opposite of color. |

**Raises.**

- `ValueError`: the mode is not one of those words.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("cyan")
f.circle(150, 150, 140)
f.blend_mode("multiply")    # overlaps get darker
f.fill("yellow")
f.circle(250, 150, 140)
```

See also: [`opacity`](#fn-opacity), [`tint`](#fn-tint), [`erase`](#fn-erase).

<a id="fn-erase"></a>
## `f.erase`

```py
f.erase(fill_strength: float = 255, stroke_strength: float = 255) -> None
```

Make everything drawn after this remove what is under it, instead of painting.

Colours, gradients, tint, blend mode, opacity and shadow are ignored. Use it to cut holes in a picture from create_graphics(). Stop it with no_erase().

| Argument | Meaning |
|---|---|
| `fill_strength` | how much shape fills remove. 255 (the default) removes completely, making it see-through. 128 removes about half. 0 removes nothing. |
| `stroke_strength` | the same for outlines. |

**Raises.**

- `ValueError`: a strength is not a number from 0 to 255.

```py
import funground as f

f.size(400, 300)
f.background("tomato")
f.erase()    # drawing now rubs out
f.circle(200, 150, 140)
f.no_erase()
```

See also: [`no_erase`](#fn-no_erase), [`clear`](colour.md#fn-clear), [`create_graphics`](pictures_and_layers.md#fn-create_graphics).

<a id="fn-no_erase"></a>
## `f.no_erase`

```py
f.no_erase() -> None
```

Go back to painting.

See also: [`erase`](#fn-erase).

<a id="fn-tint"></a>
## `f.tint`

```py
f.tint(color: Any, *more: float) -> None
```

Colour every picture drawn with image() from now on.

Red, green and blue of each pixel are multiplied by the tint's, and the alpha is multiplied in. Shapes and text are not tinted. The choice is saved by push() and brought back by pop().

A colour can be written in these ways:

- A name: `f.tint("gold")`.
- A hex string: `f.tint("#F05A45")`.
- One number, a grey: `f.tint(200)`. 0 is black and 255 is white.
- Two numbers, a grey and how see-through it is: `f.tint(200, 128)`. 255 is solid and 0 is invisible.
- Three numbers, red, green and blue: `f.tint(255, 99, 71)`.
- Four numbers, red, green, blue and how see-through: `f.tint(255, 99, 71, 128)`.
- A tuple of three or four numbers: `f.tint((255, 99, 71))`.
- A colour from `f.color()`: `f.tint(f.color("tomato"))`.

The numbers follow the colour mode (see color_mode()). The examples above are for the start mode, where each number goes from 0 to 255. Only numbers can be followed by more numbers. A name, a hex string or a colour followed by more numbers is an error.

| Argument | Meaning |
|---|---|
| `color` | the colour, written in any of the ways above. A gradient is not allowed. |

```py
import funground as f

f.size(400, 300)
photo = f.load_image("photo.jpg")
f.tint("gold")    # colours the picture
f.image(photo, 0, 0)
```

See also: [`no_tint`](#fn-no_tint), [`image`](images_and_svg.md#fn-image), [`opacity`](#fn-opacity).

<a id="fn-no_tint"></a>
## `f.no_tint`

```py
f.no_tint() -> None
```

Stop tinting pictures.

See also: [`tint`](#fn-tint).
