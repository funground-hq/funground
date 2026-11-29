<a id="randomness-and-noise"></a>
# Randomness and noise

Part of the [API reference](../API.md).

<a id="fn-random"></a>
## `f.random`

```py
f.random(low: 'float' = 1.0, high: 'float | None' = None) -> 'float'
```

Return a random number.

random(10) gives a number from 0 up to 10. random(5, 10) gives a number from 5 up to 10. random() gives a number from 0 up to 1. To pick one item of a list, use random_choice(). It uses its own generator and never touches Python's own random module.

| Argument | Meaning |
|---|---|
| `low` | with one argument, the top of the range (it starts at 0). With high as well, the bottom. |
| `high` | the top of the range. The default None means low is the top. |

**Returns.** A floating-point number.

```py
x = f.random(f.width)
d = f.random(10, 40)
```

See also: [`random_seed`](#fn-random_seed), [`random_choice`](#fn-random_choice), [`random_gaussian`](#fn-random_gaussian), [`noise`](#fn-noise).

<a id="fn-random_number"></a>
## `f.random_number`

```py
f.random_number(low: 'float' = 1.0, high: 'float | None' = None) -> 'float'
```

Return a random number: the same as random().

This name also works after from funground import *, where random is Python's random module (D-088). random_number(10) gives a number from 0 up to 10. random_number(5, 10) gives a number from 5 up to 10. random_number() gives a number from 0 up to 1. random_seed() makes it repeatable.

| Argument | Meaning |
|---|---|
| `low` | with one argument, the top of the range (it starts at 0). With high as well, the bottom. |
| `high` | the top of the range. The default None means low is the top. |

**Returns.** A floating-point number.

```py
x = f.random_number(f.width)
```

See also: [`random`](#fn-random), [`random_seed`](#fn-random_seed), [`random_choice`](#fn-random_choice), [`random_gaussian`](#fn-random_gaussian).

<a id="fn-random_choice"></a>
## `f.random_choice`

```py
f.random_choice(items: 'Any') -> 'Any'
```

Return one item picked at random.

It can be repeated with random_seed().

| Argument | Meaning |
|---|---|
| `items` | a list, a tuple, a string, or anything else that can be listed, such as f.COLORS. It must not be empty. |

**Returns.** One of the items. For a string, one letter.

**Raises.**

- `ValueError`: there are no items.

```py
f.fill(f.random_choice(["red", "gold", "skyblue"]))
f.fill(f.random_choice(f.COLORS))
```

See also: [`random`](#fn-random), [`random_seed`](#fn-random_seed).

<a id="fn-random_gaussian"></a>
## `f.random_gaussian`

```py
f.random_gaussian(mean: 'float' = 0.0, sd: 'float' = 1.0) -> 'float'
```

Return a random number from a bell curve.

Most values are near the mean. About two thirds are within one sd of it.

| Argument | Meaning |
|---|---|
| `mean` | the middle of the bell. The default is 0.0. |
| `sd` | the spread. The default is 1.0. It cannot be negative. |

**Returns.** A floating-point number.

**Raises.**

- `ValueError`: sd is negative.

```py
f.random_gaussian(200, 30)
```

See also: [`random`](#fn-random), [`random_seed`](#fn-random_seed).

<a id="fn-random_seed"></a>
## `f.random_seed`

```py
f.random_seed(seed: 'int | None' = None) -> 'None'
```

Make random() repeatable.

The same seed gives the same sequence. It also covers random_gaussian(), random_choice() and the random parts of sounds. Any whole number works, however large or negative, and f.keep() records it exactly as you gave it.

When you do not call random_seed(), funground picks a seed at the start of the run (a number below 1,000,000) and f.keep() records it, so f.random_seed(that number) gives the same random numbers again. A recorded seed makes funground's randomness repeatable; it does not make every sketch reproducible, because a sketch can also depend on the mouse, the clock, files or Python's own random module.

| Argument | Meaning |
|---|---|
| `seed` | a whole number. The default None starts from a different, unpredictable place each time, and records where. |

```py
f.random_seed(7)
```

See also: [`random`](#fn-random), [`noise_seed`](#fn-noise_seed).

<a id="fn-noise"></a>
## `f.noise`

```py
f.noise(x: 'float', y: 'float' = 0.0, z: 'float' = 0.0) -> 'float'
```

Return a smooth random number from 0 to 1.

Nearby inputs give nearby outputs, so it makes gentle wandering. Take small steps through the input, such as x * 0.01. noise_detail() changes how bumpy it is.

| Argument | Meaning |
|---|---|
| `x` | the place along a line. |
| `y` | a second direction. The default is 0.0. |
| `z` | a third direction, often used for time. The default is 0.0. |

**Returns.** A number from 0 to 1.

```py
y = f.height * f.noise(f.frame_count * 0.01)
```

See also: [`noise_seed`](#fn-noise_seed), [`noise_detail`](#fn-noise_detail), [`random`](#fn-random).

<a id="fn-noise_detail"></a>
## `f.noise_detail`

```py
f.noise_detail(octaves: 'int', falloff: 'float | None' = None) -> 'None'
```

Choose how much detail noise() has.

| Argument | Meaning |
|---|---|
| `octaves` | how many layers of detail to add. The default is 4. It must be 1 or more. Fewer is smoother and faster. |
| `falloff` | how much each layer fades, above 0 and below 1. The default None keeps the current one (0.5 at the start). |

**Raises.**

- `ValueError`: octaves is less than 1, or falloff is not between 0 and 1.

```py
f.noise_detail(2)
```

See also: [`noise`](#fn-noise), [`noise_seed`](#fn-noise_seed).

<a id="fn-noise_seed"></a>
## `f.noise_seed`

```py
f.noise_seed(seed: 'int') -> 'None'
```

Make noise() repeatable.

The same seed gives the same values as p5.js's noiseSeed. Any whole number works, and f.keep() records it exactly as you gave it. Without noise_seed(), funground picks one the first time noise() is used, and f.keep() records that.

| Argument | Meaning |
|---|---|
| `seed` | a whole number. |

```py
f.noise_seed(1)
```

See also: [`noise`](#fn-noise), [`random_seed`](#fn-random_seed).
