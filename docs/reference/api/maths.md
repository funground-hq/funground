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
import funground as f

x = f.constrain(500, 20, 380)    # no less than 20, no more than 380
print(x)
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
import funground as f

print(f.distance(0, 0, 30, 40))    # 50.0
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
import funground as f

print(f.lerp(0, 100, 0.25))    # a quarter of the way: 25.0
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
import funground as f

grey = f.map_range(150, 0, 300, 0, 255)    # 150 of 300 becomes about 127 of 255
print(grey)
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
import funground as f

print(f.mag(3, 4))    # 5.0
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
import funground as f

print(f.norm(25, 0, 100))    # 0.25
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
import funground as f

print(f.degrees(math.atan2(1, 1)))    # 45.0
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
import funground as f

print(math.sin(f.radians(30)))    # about 0.5
```

See also: [`degrees`](#fn-degrees), [`rotate`](transforms_and_the_state_stack.md#fn-rotate).
