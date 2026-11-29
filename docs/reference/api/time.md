<a id="time"></a>
# Time

Part of the [API reference](../API.md).

<a id="fn-year"></a>
## `f.year`

```py
f.year() -> 'int'
```

Return the year, for example 2026.

See also: [`month`](#fn-month), [`day`](#fn-day).

<a id="fn-month"></a>
## `f.month`

```py
f.month() -> 'int'
```

Return the month, from 1 to 12.

See also: [`day`](#fn-day), [`year`](#fn-year).

<a id="fn-day"></a>
## `f.day`

```py
f.day() -> 'int'
```

Return the day of the month, from 1 to 31.

See also: [`month`](#fn-month), [`year`](#fn-year).

<a id="fn-hour"></a>
## `f.hour`

```py
f.hour() -> 'int'
```

Return the clock's hour, from 0 to 23.

```py
import funground as f

print(f.hour(), f.minute(), f.second())
```

See also: [`minute`](#fn-minute), [`second`](#fn-second).

<a id="fn-minute"></a>
## `f.minute`

```py
f.minute() -> 'int'
```

Return the clock's minutes, from 0 to 59.

See also: [`second`](#fn-second), [`hour`](#fn-hour).

<a id="fn-second"></a>
## `f.second`

```py
f.second() -> 'int'
```

Return the clock's seconds, from 0 to 59.

See also: [`minute`](#fn-minute), [`hour`](#fn-hour).

<a id="fn-millis"></a>
## `f.millis`

```py
f.millis() -> 'int'
```

Return the milliseconds since the sketch started running.

**Returns.** A whole number of thousandths of a second.

```py
import funground as f

print(f.millis() / 1000, "seconds since the sketch started")
```

See also: [`frame_rate`](sketch_and_loop.md#fn-frame_rate).
