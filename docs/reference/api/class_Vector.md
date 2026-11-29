<a id="cls-Vector"></a>
# `Vector`

Part of the [API reference](../API.md).

```py
Vector(x: 'float' = 0.0, y: 'float' = 0.0) -> 'None'
```

A 2D vector: two numbers, x and y, that you can add, scale, turn and measure.

Make one with f.Vector(3, 4). Read and change its parts as v.x and v.y. Use it for a position, a speed
or a push. Angles are in degrees, like every angle in funground. y grows downward, so 90 degrees points
down.

The methods add, sub, mult, div, normalize, limit, set_mag, set_heading, rotate, lerp and set change
the vector in place and give it back, so calls can be chained: position.add(velocity). The operators
+, -, * and / make a new vector instead, and leave the first one alone. A vector can be unpacked like a
pair, as in x, y = v, and compared with == against another vector or an (x, y) pair. It is changeable,
so it cannot be a dictionary key.

| Argument | Meaning |
|---|---|
| `x`, `y` | the two parts of the vector. Both are 0 at first. |

```py
import funground as f

v = f.Vector(3, 4)
print(v.mag())    # 5.0
v.add(1, 1).mult(2)    # now (8, 10)
w = v + f.Vector(1, 0)    # a new vector, v is not changed
print(v, w)
```

<a id="cls-Vector-add"></a>
## `Vector.add`

```py
Vector.add(x, y=None) -> 'Vector'
```

Add to the vector, in place.

| Argument | Meaning |
|---|---|
| `x`, `y` | either two numbers, or x can be a Vector or an (x, y) pair with y left out. |

**Returns.** this vector, changed.

**Raises.**

- `TypeError`: if the values are not numbers, a Vector or an (x, y) pair.

```py
import funground as f

f.size(400, 300)
position = f.Vector(100, 100)
velocity = f.Vector(2, 1)

def draw():
    f.background("white")
    position.add(velocity)    # move one step
    f.circle(position.x, position.y, 40)

f.run()
```

See also: [`sub`](#cls-Vector-sub), [`mult`](#cls-Vector-mult).

<a id="cls-Vector-angle_between"></a>
## `Vector.angle_between`

```py
Vector.angle_between(other) -> 'float'
```

The angle that turns this vector's direction onto another's.

| Argument | Meaning |
|---|---|
| `other` | a Vector or an (x, y) pair. Neither vector may be zero. |

**Returns.** the signed angle in degrees.

**Raises.**

- `ValueError`: if either vector is zero.

```py
import funground as f

print(f.Vector(1, 0).angle_between(f.Vector(0, 1)))    # 90.0
```

See also: [`heading`](#cls-Vector-heading), [`dot`](#cls-Vector-dot), [`cross`](#cls-Vector-cross).

<a id="cls-Vector-copy"></a>
## `Vector.copy`

```py
Vector.copy() -> 'Vector'
```

Make a new vector with the same x and y.

Changing the copy does not change the original.

**Returns.** a new Vector.

```py
import funground as f

a = f.Vector(1, 2)
b = a.copy()
b.add(5, 5)    # a is still (1, 2)
print(a, b)
```

See also: [`set`](#cls-Vector-set).

<a id="cls-Vector-cross"></a>
## `Vector.cross`

```py
Vector.cross(other) -> 'float'
```

The 2D cross product of this vector and another.

It is positive when the other vector is clockwise from this one on the screen.

| Argument | Meaning |
|---|---|
| `other` | a Vector or an (x, y) pair. |

**Returns.** a number.

```py
import funground as f

print(f.Vector(1, 0).cross(f.Vector(0, 1)))    # 1.0
```

See also: [`dot`](#cls-Vector-dot), [`angle_between`](#cls-Vector-angle_between).

<a id="cls-Vector-dist"></a>
## `Vector.dist`

```py
Vector.dist(other) -> 'float'
```

The distance from this point to another.

| Argument | Meaning |
|---|---|
| `other` | a Vector or an (x, y) pair. |

**Returns.** the distance, as a number that is 0 or more.

```py
import funground as f

position = f.Vector(10, 10)
target = f.Vector(12, 11)
if position.dist(target) < 5:
    print("arrived")
```

See also: [`mag`](#cls-Vector-mag), [`sub`](#cls-Vector-sub).

<a id="cls-Vector-div"></a>
## `Vector.div`

```py
Vector.div(n: 'float') -> 'Vector'
```

Divide both parts by a number, in place.

| Argument | Meaning |
|---|---|
| `n` | the number to divide by. |

**Returns.** this vector, changed.

**Raises.**

- `ZeroDivisionError`: if n is 0.

```py
import funground as f

v = f.Vector(10, 20).div(2)
print(v)    # (5, 10)
```

See also: [`mult`](#cls-Vector-mult).

<a id="cls-Vector-dot"></a>
## `Vector.dot`

```py
Vector.dot(other) -> 'float'
```

The dot product of this vector and another.

It is x * other.x + y * other.y. It is 0 when the two are at right angles.

| Argument | Meaning |
|---|---|
| `other` | a Vector or an (x, y) pair. |

**Returns.** a number.

```py
import funground as f

print(f.Vector(1, 0).dot(f.Vector(0, 1)))    # 0.0
```

See also: [`cross`](#cls-Vector-cross), [`angle_between`](#cls-Vector-angle_between).

<a id="cls-Vector-from_angle"></a>
## `Vector.from_angle`

```py
Vector.from_angle(angle: 'float', length: 'float' = 1.0) -> 'Vector'
```

Make a vector that points at an angle.

0 degrees points right and 90 degrees points down, as on the screen.

| Argument | Meaning |
|---|---|
| `angle` | the direction in degrees. |
| `length` | how long the vector is. It is 1 at first. |

**Returns.** a new Vector.

```py
import funground as f

v = f.Vector.from_angle(90, 10)    # ten pixels long, pointing down
print(v)
```

See also: [`heading`](#cls-Vector-heading), [`random_2d`](#cls-Vector-random_2d).

<a id="cls-Vector-heading"></a>
## `Vector.heading`

```py
Vector.heading() -> 'float'
```

The direction the vector points in.

**Returns.** the angle in degrees, from -180 to 180. 0 is right and 90 is down.

```py
import funground as f

print(f.Vector(0, 1).heading())    # 90.0
```

See also: [`set_heading`](#cls-Vector-set_heading), [`angle_between`](#cls-Vector-angle_between), [`from_angle`](#cls-Vector-from_angle).

<a id="cls-Vector-lerp"></a>
## `Vector.lerp`

```py
Vector.lerp(target, amount: 'float') -> 'Vector'
```

Move part of the way towards another vector, in place.

| Argument | Meaning |
|---|---|
| `target` | the vector to move towards, or an (x, y) pair. |
| `amount` | how much of the way to go, from 0 (stay) to 1 (arrive). Numbers outside 0 to 1 go past. |

**Returns.** this vector, changed.

```py
import funground as f

f.size(400, 300)
position = f.Vector(0, 0)

def draw():
    f.background("white")
    position.lerp(f.Vector(f.mouse_x, f.mouse_y), 0.1)    # follow the mouse
    f.circle(position.x + 20, position.y + 20, 40)

f.run()
```

See also: [`add`](#cls-Vector-add), [`dist`](#cls-Vector-dist).

<a id="cls-Vector-limit"></a>
## `Vector.limit`

```py
Vector.limit(maximum: 'float') -> 'Vector'
```

Shorten the vector, in place, if it is longer than a maximum length.

A vector that is already short enough is not changed.

| Argument | Meaning |
|---|---|
| `maximum` | the longest the vector may be. |

**Returns.** this vector, changed.

```py
import funground as f

velocity = f.Vector(6, 0)
acceleration = f.Vector(5, 5)
velocity.add(acceleration).limit(8)    # never longer than 8
print(velocity.mag())    # 8.0
```

See also: [`set_mag`](#cls-Vector-set_mag), [`normalize`](#cls-Vector-normalize).

<a id="cls-Vector-mag"></a>
## `Vector.mag`

```py
Vector.mag() -> 'float'
```

The length of the vector.

**Returns.** the length, as a number that is 0 or more.

```py
import funground as f

print(f.Vector(3, 4).mag())    # 5.0
```

See also: [`mag_sq`](#cls-Vector-mag_sq), [`set_mag`](#cls-Vector-set_mag), [`normalize`](#cls-Vector-normalize).

<a id="cls-Vector-mag_sq"></a>
## `Vector.mag_sq`

```py
Vector.mag_sq() -> 'float'
```

The length of the vector, squared.

It is quicker than mag(), because it needs no square root. Use it to compare lengths.

**Returns.** x * x + y * y.

```py
import funground as f

print(f.Vector(3, 4).mag_sq())    # 25.0
```

See also: [`mag`](#cls-Vector-mag).

<a id="cls-Vector-mult"></a>
## `Vector.mult`

```py
Vector.mult(n: 'float') -> 'Vector'
```

Multiply both parts by a number, in place.

| Argument | Meaning |
|---|---|
| `n` | the number to multiply by. A negative number turns the vector round. |

**Returns.** this vector, changed.

```py
import funground as f

velocity = f.Vector(10, 0)
velocity.mult(0.99)    # slow down a little
print(velocity)
```

See also: [`div`](#cls-Vector-div), [`set_mag`](#cls-Vector-set_mag), [`limit`](#cls-Vector-limit).

<a id="cls-Vector-normalize"></a>
## `Vector.normalize`

```py
Vector.normalize() -> 'Vector'
```

Make the length 1, keeping the direction, in place.

A zero vector stays zero.

**Returns.** this vector, changed.

```py
import funground as f

direction = f.Vector(3, 4).normalize()    # length 1
print(direction)    # (0.6, 0.8)
```

See also: [`set_mag`](#cls-Vector-set_mag), [`limit`](#cls-Vector-limit), [`mag`](#cls-Vector-mag).

<a id="cls-Vector-random_2d"></a>
## `Vector.random_2d`

```py
Vector.random_2d() -> 'Vector'
```

Make a vector of length 1 that points in a random direction.

f.random_seed() makes the choice repeatable.

**Returns.** a new Vector of length 1.

```py
import funground as f

push = f.Vector.random_2d().mult(5)    # 5 pixels long, in a random direction
print(push.mag())
```

See also: [`from_angle`](#cls-Vector-from_angle), [`set_mag`](#cls-Vector-set_mag).

<a id="cls-Vector-rotate"></a>
## `Vector.rotate`

```py
Vector.rotate(angle: 'float') -> 'Vector'
```

Turn the vector by an angle, in place.

A positive angle turns clockwise on the screen, like f.rotate().

| Argument | Meaning |
|---|---|
| `angle` | how far to turn, in degrees. |

**Returns.** this vector, changed.

```py
import funground as f

v = f.Vector(1, 0).rotate(90)    # about (0, 1)
print(v)
```

See also: [`set_heading`](#cls-Vector-set_heading), [`heading`](#cls-Vector-heading).

<a id="cls-Vector-set"></a>
## `Vector.set`

```py
Vector.set(x, y=None) -> 'Vector'
```

Give the vector new x and y values, in place.

| Argument | Meaning |
|---|---|
| `x`, `y` | either two numbers, or x can be a Vector or an (x, y) pair with y left out. |

**Returns.** this vector, changed.

**Raises.**

- `TypeError`: if the values are not numbers, a Vector or an (x, y) pair.

```py
import funground as f

v = f.Vector(1, 2)
v.set(10, 20)
v.set((3, 4))
print(v)
```

See also: [`copy`](#cls-Vector-copy), [`add`](#cls-Vector-add).

<a id="cls-Vector-set_heading"></a>
## `Vector.set_heading`

```py
Vector.set_heading(angle: 'float') -> 'Vector'
```

Turn the vector to point at an angle, in place, keeping its length.

| Argument | Meaning |
|---|---|
| `angle` | the new direction in degrees. 0 is right and 90 is down. |

**Returns.** this vector, changed.

```py
import funground as f

v = f.Vector(5, 0).set_heading(90)    # about (0, 5)
print(v)
```

See also: [`heading`](#cls-Vector-heading), [`rotate`](#cls-Vector-rotate).

<a id="cls-Vector-set_mag"></a>
## `Vector.set_mag`

```py
Vector.set_mag(length: 'float') -> 'Vector'
```

Give the vector a new length, in place, keeping its direction.

A zero vector stays zero, because it has no direction.

| Argument | Meaning |
|---|---|
| `length` | the new length. |

**Returns.** this vector, changed.

```py
import funground as f

v = f.Vector(3, 4).set_mag(10)    # (6, 8)
print(v)
```

See also: [`mag`](#cls-Vector-mag), [`normalize`](#cls-Vector-normalize), [`limit`](#cls-Vector-limit).

<a id="cls-Vector-sub"></a>
## `Vector.sub`

```py
Vector.sub(x, y=None) -> 'Vector'
```

Take away from the vector, in place.

| Argument | Meaning |
|---|---|
| `x`, `y` | either two numbers, or x can be a Vector or an (x, y) pair with y left out. |

**Returns.** this vector, changed.

**Raises.**

- `TypeError`: if the values are not numbers, a Vector or an (x, y) pair.

```py
import funground as f

f.size(400, 300)
position = f.Vector(200, 150)

def draw():
    f.background("white")
    to_mouse = f.Vector(f.mouse_x, f.mouse_y).sub(position)    # from position to the mouse
    f.line(position.x, position.y, position.x + to_mouse.x, position.y + to_mouse.y)
    f.circle(position.x, position.y, 20)

f.run()
```

See also: [`add`](#cls-Vector-add), [`dist`](#cls-Vector-dist).
