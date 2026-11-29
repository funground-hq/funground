<a id="cls-Color"></a>
# `Color`

Part of the [API reference](../API.md).

```py
Color(r: 'int', g: 'int', b: 'int', a: 'int' = 255, cmyk: 'tuple[float, float, float, float] | None' = None) -> None
```

A colour, as red, green, blue and alpha numbers.

You get one from f.color(), f.hsb(), f.hsl(), f.lerp_color() and f.get(x, y). You can give it to
fill(), stroke(), background() and every other command that takes a colour. A colour cannot be
changed.

Read its parts as c.red, c.green, c.blue and c.alpha (each a whole number from 0 to 255), c.hue (0 to
360) and c.saturation, c.brightness and c.lightness (each 0 to 100). The short names c.r, c.g, c.b and
c.a are the same as red, green, blue and alpha.

A colour made by f.cmyk() also remembers its ink amounts, in c.cmyk. A PDF then holds exactly those
amounts. Everywhere else the colour shows as the red, green and blue that match them.

```py
import funground as f

f.size(400, 300)
f.background("white")
c = f.color("tomato")
print(c.red, c.green, c.blue)    # 255 99 71
f.fill(c)
f.circle(200, 150, 160)
```

<a id="cls-Color-alpha"></a>
## `Color.alpha`

```py
Color.alpha  # property
```

How solid the colour is.

**Returns.** a whole number from 0 (see-through) to 255 (solid).

```py
import funground as f

print(f.color(255, 0, 0, 128).alpha)    # 128
```

See also: [`rgba`](#cls-Color-rgba).

<a id="cls-Color-blue"></a>
## `Color.blue`

```py
Color.blue  # property
```

How much blue the colour has.

**Returns.** a whole number from 0 to 255.

```py
import funground as f

print(f.color("tomato").blue)
```

See also: [`red`](#cls-Color-red), [`green`](#cls-Color-green).

<a id="cls-Color-brightness"></a>
## `Color.brightness`

```py
Color.brightness  # property
```

How bright the colour is, in the HSB way of measuring.

**Returns.** a number from 0 (black) to 100 (full brightness).

```py
import funground as f

print(f.color("red").brightness)    # 100.0
```

See also: [`hue`](#cls-Color-hue), [`saturation`](#cls-Color-saturation), [`lightness`](#cls-Color-lightness).

<a id="cls-Color-from_cmyk"></a>
## `Color.from_cmyk`

```py
Color.from_cmyk(c: 'float', m: 'float', y: 'float', k: 'float', a: 'float' = 255) -> "'Color'"
```

Make a colour from ink amounts: cyan, magenta, yellow and black.

f.cmyk() does the same, and is the one to use in a sketch.

| Argument | Meaning |
|---|---|
| `c` | the cyan ink, from 0 to 100. |
| `m` | the magenta ink, from 0 to 100. |
| `y` | the yellow ink, from 0 to 100. |
| `k` | the black ink, from 0 to 100. |
| `a` | the alpha, from 0 to 255. It is 255 at first. |

**Returns.** a new Color that remembers the ink amounts in its cmyk part. Its red, green and blue are the simple match: red = 255 x (1 - cyan) x (1 - black), and the same for green and blue.

**Raises.**

- `ValueError`: if an ink amount is not a number from 0 to 100, or the alpha is not from 0 to 255.

See also: [`from_hsb`](#cls-Color-from_hsb), [`cmyk`](colour.md#fn-cmyk).

<a id="cls-Color-from_hsb"></a>
## `Color.from_hsb`

```py
Color.from_hsb(h: 'float', s: 'float', b: 'float', a: 'float' = 255) -> "'Color'"
```

Make a colour from hue, saturation and brightness.

f.hsb() does the same, and is the one to use in a sketch.

| Argument | Meaning |
|---|---|
| `h` | the hue in degrees. It wraps round, so 370 is the same as 10. |
| `s` | the saturation, from 0 to 100. Numbers outside are cut off. |
| `b` | the brightness, from 0 to 100. Numbers outside are cut off. |
| `a` | the alpha, from 0 to 255. It is 255 at first. |

**Returns.** a new Color.

**Raises.**

- `ValueError`: if a value is not a number.

See also: [`from_hsl`](#cls-Color-from_hsl), [`hue`](#cls-Color-hue).

<a id="cls-Color-from_hsl"></a>
## `Color.from_hsl`

```py
Color.from_hsl(h: 'float', s: 'float', l: 'float', a: 'float' = 255) -> "'Color'"
```

Make a colour from hue, saturation and lightness.

f.hsl() does the same, and is the one to use in a sketch.

| Argument | Meaning |
|---|---|
| `h` | the hue in degrees. It wraps round, so 370 is the same as 10. |
| `s` | the saturation, from 0 to 100. Numbers outside are cut off. |
| `l` | the lightness, from 0 to 100. Numbers outside are cut off. |
| `a` | the alpha, from 0 to 255. It is 255 at first. |

**Returns.** a new Color.

**Raises.**

- `ValueError`: if a value is not a number.

See also: [`from_hsb`](#cls-Color-from_hsb), [`lightness`](#cls-Color-lightness).

<a id="cls-Color-green"></a>
## `Color.green`

```py
Color.green  # property
```

How much green the colour has.

**Returns.** a whole number from 0 to 255.

```py
import funground as f

print(f.color("tomato").green)
```

See also: [`red`](#cls-Color-red), [`blue`](#cls-Color-blue).

<a id="cls-Color-hue"></a>
## `Color.hue`

```py
Color.hue  # property
```

The hue of the colour: its place on the colour wheel.

**Returns.** a number from 0 to 360. Red is 0, green is 120 and blue is 240.

```py
import funground as f

print(f.color("blue").hue)    # 240.0
```

See also: [`saturation`](#cls-Color-saturation), [`brightness`](#cls-Color-brightness), [`lightness`](#cls-Color-lightness).

<a id="cls-Color-lerp"></a>
## `Color.lerp`

```py
Color.lerp(other: "'Color'", amount: 'float') -> "'Color'"
```

Make a colour that is part of the way from this colour to another.

f.lerp_color() does the same. It mixes red, green, blue and alpha.

| Argument | Meaning |
|---|---|
| `other` | the Color to mix towards. |
| `amount` | how much of the way to go, from 0 (this colour) to 1 (the other). Numbers outside are cut off. |

**Returns.** a new Color. If both colours came from f.cmyk(), the result is a cmyk colour too, with mixed inks.

```py
import funground as f

f.size(400, 300)
f.background("white")
mid = f.color("red").lerp(f.color("blue"), 0.5)    # halfway between
f.fill(mid)
f.circle(200, 150, 160)
```

See also: [`from_hsb`](#cls-Color-from_hsb).

<a id="cls-Color-lightness"></a>
## `Color.lightness`

```py
Color.lightness  # property
```

How light the colour is, in the HSL way of measuring.

**Returns.** a number from 0 (black) to 100 (white). A pure colour such as red is 50.

```py
import funground as f

print(f.color("red").lightness)    # 50.0
```

See also: [`brightness`](#cls-Color-brightness), [`hue`](#cls-Color-hue).

<a id="cls-Color-parse"></a>
## `Color.parse`

```py
Color.parse(value: 'ColorLike') -> "'Color'"
```

Read a colour from any of the forms that funground accepts.

Every command that takes a colour uses it. You do not need to call it.

| Argument | Meaning |
|---|---|
| `value` | a name like "tomato", a hex string like "#FF6347", a tuple of 2, 3 or 4 numbers, one grey number, or another Color. |

**Returns.** a Color. If you give a Color, you get the same one back.

**Raises.**

- `ValueError`: if the colour is not understood, or a part is not from 0 to 255.
- `TypeError`: if the value is True or False.

See also: [`from_hsb`](#cls-Color-from_hsb), [`from_hsl`](#cls-Color-from_hsl).

<a id="cls-Color-red"></a>
## `Color.red`

```py
Color.red  # property
```

How much red the colour has.

**Returns.** a whole number from 0 to 255.

```py
import funground as f

print(f.color("tomato").red)
```

See also: [`green`](#cls-Color-green), [`blue`](#cls-Color-blue).

<a id="cls-Color-rgb"></a>
## `Color.rgb`

```py
Color.rgb  # property
```

The red, green and blue parts together.

**Returns.** a tuple (red, green, blue), each a whole number from 0 to 255.

```py
import funground as f

r, g, b = f.color("tomato").rgb
print(r, g, b)
```

See also: [`rgba`](#cls-Color-rgba).

<a id="cls-Color-rgba"></a>
## `Color.rgba`

```py
Color.rgba  # property
```

The red, green, blue and alpha parts together.

**Returns.** a tuple (red, green, blue, alpha), each a whole number from 0 to 255.

```py
import funground as f

print(f.color("tomato").rgba)    # (255, 99, 71, 255)
```

See also: [`rgb`](#cls-Color-rgb).

<a id="cls-Color-saturation"></a>
## `Color.saturation`

```py
Color.saturation  # property
```

How strong the colour is, in the HSB way of measuring.

**Returns.** a number from 0 (grey) to 100 (the strongest colour).

```py
import funground as f

print(f.color("red").saturation)    # 100.0
```

See also: [`hue`](#cls-Color-hue), [`brightness`](#cls-Color-brightness).
