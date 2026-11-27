<a id="maths"></a>
# Maths

Part of the [API reference](../API.md).

<a id="fn-constrain"></a>
## `f.constrain`

```py
f.constrain(value: 'float', low: 'float', high: 'float') -> 'float'
```

Keep a number inside a minimum and a maximum.

| Argument | Meaning |
|---|---|
| `value` | the number to limit. |
| `low` | the smallest answer. |
| `high` | the largest answer. |

**Returns.** low if value is below it, high if value is above it, otherwise value.

```py
x = f.constrain(x, 20, f.width - 20)
```

See also: [`map_range`](#fn-map_range), [`lerp`](#fn-lerp).

<a id="fn-distance"></a>
## `f.distance`

```py
f.distance(x1: 'float', y1: 'float', x2: 'float', y2: 'float') -> 'float'
```

Return the straight-line distance between two points.

| Argument | Meaning |
|---|---|
| `x1`, `y1` | the first point. |
| `x2`, `y2` | the second point. |

**Returns.** The distance, in the same units as the points.

```py
d = f.distance(x, y, f.mouse_x, f.mouse_y)
```

See also: [`mag`](#fn-mag), [`constrain`](#fn-constrain).

<a id="fn-lerp"></a>
## `f.lerp`

```py
f.lerp(start: 'float', stop: 'float', amount: 'float') -> 'float'
```

Return the number that is part of the way from start to stop.

| Argument | Meaning |
|---|---|
| `start` | the first number. |
| `stop` | the second number. |
| `amount` | how far to go. 0 gives start, 1 gives stop, and 0.5 is halfway. It may go beyond 0 and 1. |

**Returns.** start + (stop - start) * amount.

```py
print(f.lerp(0, 100, 0.25))
```

See also: [`norm`](#fn-norm), [`map_range`](#fn-map_range), [`lerp_color`](colour.md#fn-lerp_color).

<a id="fn-map_range"></a>
## `f.map_range`

```py
f.map_range(value: 'float', start1: 'float', stop1: 'float', start2: 'float', stop2: 'float', clamp: 'bool' = False) -> 'float'
```

Re-scale a number from one range to another.

| Argument | Meaning |
|---|---|
| `value` | the number to convert. |
| `start1`, `stop1` | the range it is in now. |
| `start2`, `stop2` | the range to convert it to. |
| `clamp` | True keeps the answer inside the second range. The default False lets it go beyond. |

**Returns.** The converted number.

**Raises.**

- `ValueError`: start1 and stop1 are the same.

```py
grey = f.map_range(f.mouse_x, 0, f.width, 0, 255)
```

See also: [`lerp`](#fn-lerp), [`norm`](#fn-norm), [`constrain`](#fn-constrain).

<a id="fn-mag"></a>
## `f.mag`

```py
f.mag(x: 'float', y: 'float') -> 'float'
```

Return the length of the arrow (x, y).

That is the distance from (0, 0).

| Argument | Meaning |
|---|---|
| `x`, `y` | the sideways and up-and-down parts. |

**Returns.** The length. mag(3, 4) is 5.

```py
print(f.mag(3, 4))
```

See also: [`distance`](#fn-distance).

<a id="fn-norm"></a>
## `f.norm`

```py
f.norm(value: 'float', start: 'float', stop: 'float') -> 'float'
```

Return where a number sits between two others, as 0 to 1.

| Argument | Meaning |
|---|---|
| `value` | the number to place. |
| `start` | the number that gives 0. |
| `stop` | the number that gives 1. |

**Returns.** (value - start) / (stop - start).

**Raises.**

- `ValueError`: start and stop are the same.

```py
print(f.norm(25, 0, 100))
```

See also: [`lerp`](#fn-lerp), [`map_range`](#fn-map_range).

<a id="fn-degrees"></a>
## `f.degrees`

```py
f.degrees(radians: 'float') -> 'float'
```

Convert radians to degrees.

Use it, for example, to give rotate() an angle from math.atan2.

| Argument | Meaning |
|---|---|
| `radians` | an angle in radians. |

**Returns.** The angle in degrees.

```py
import math
f.rotate(f.degrees(math.atan2(1, 1)))
```

See also: [`radians`](#fn-radians), [`rotate`](transforms_and_the_state_stack.md#fn-rotate).

<a id="fn-radians"></a>
## `f.radians`

```py
f.radians(degrees: 'float') -> 'float'
```

Convert degrees to radians.

Use it with math.sin and math.cos. rotate() itself takes degrees.

| Argument | Meaning |
|---|---|
| `degrees` | an angle in degrees. |

**Returns.** The angle in radians.

```py
import math
y = math.sin(f.radians(45))
```

See also: [`degrees`](#fn-degrees), [`rotate`](transforms_and_the_state_stack.md#fn-rotate).
