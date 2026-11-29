<a id="the-sangeet-library"></a>
# The sangeet library

Part of the [API reference](../API.md).

```py
from funground import sangeet
```

New in 0.2 as a library; in 0.1 these were on `f`.

No name changed: `f.name` in 0.1 is `sangeet.name` now.

<a id="fn-sangeet-ragas"></a>
## `sangeet.ragas`

```py
sangeet.ragas() -> 'list[str]'
```

Return the names of the ragas in funground's small built-in table.

For example "Yaman" and "Bhupali".

**Returns.** A list of names.

See also: [`raga`](#fn-sangeet-raga), [`match_ragas`](#fn-sangeet-match_ragas), [`talas`](#fn-sangeet-talas).

<a id="fn-sangeet-raga"></a>
## `sangeet.raga`

```py
sangeet.raga(name: 'str') -> 'Raga'
```

Return one raga from the built-in table.

| Argument | Meaning |
|---|---|
| `name` | the raga's name. Capitals do not matter. |

**Returns.** A read-only record with name, thaat, swaras, aroha, avaroha and pakad (sargam strings for melody(sa=...)), vadi, samvadi, time, notes and sources.

**Raises.**

- `ValueError`: the name is not in the table. The message lists the table.

```py
from funground import sangeet, sound

yaman = sangeet.raga("Yaman")
tune = sound.melody(yaman.aroha, sa="D4")    # the notes going up, from Sa on D4
tune.play()
print(yaman.aroha)
```

See also: [`ragas`](#fn-sangeet-ragas), [`sound.melody`](the_sound_library.md#fn-sound-melody), [`match_ragas`](#fn-sangeet-match_ragas).

<a id="fn-sangeet-talas"></a>
## `sangeet.talas`

```py
sangeet.talas() -> 'list[str]'
```

Return the names of the talas in the built-in table.

They are Teentaal, Ektaal, Jhaptaal, Rupak, Dadra and Keherwa.

**Returns.** A list of names.

See also: [`tala_info`](#fn-sangeet-tala_info), [`tala`](#fn-sangeet-tala), [`ragas`](#fn-sangeet-ragas).

<a id="fn-sangeet-tala_info"></a>
## `sangeet.tala_info`

```py
sangeet.tala_info(name: 'str') -> 'Tala'
```

Return one tala from the built-in table.

| Argument | Meaning |
|---|---|
| `name` | the tala's name. Capitals do not matter. |

**Returns.** A read-only record with name, beats, vibhag (the divisions), tali (claps) and khali (waves) as beat numbers, sam (beat 1), bols (the theka, one bol a beat), notes and sources.

**Raises.**

- `ValueError`: the name is not in the table.

```py
from funground import sangeet

print(sangeet.tala_info("Rupak").khali)    # the beat with no clap
```

See also: [`talas`](#fn-sangeet-talas), [`tala`](#fn-sangeet-tala).

<a id="fn-sangeet-tala"></a>
## `sangeet.tala`

```py
sangeet.tala(name: 'str', tempo: 'float' = 80, cycles: 'int' = 1) -> 'Sound'
```

Make a sound of a tala's theka played with simple drum sounds.

The sam is accented, and the khali part is softer. The sound is exactly beats * 60 / tempo * cycles seconds long.

| Argument | Meaning |
|---|---|
| `name` | the tala's name, such as "Teentaal". See talas(). |
| `tempo` | beats a minute. The default is 80. |
| `cycles` | how many times round the tala. The default is 1. |

**Returns.** A Sound: play(), loop() and so on.

**Raises.**

- `ValueError`: the name is not in the table.

```py
from funground import sangeet

beat = sangeet.tala("Teentaal", tempo=100)
beat.loop()
print(beat.duration())
```

See also: [`talas`](#fn-sangeet-talas), [`tala_info`](#fn-sangeet-tala_info), [`sound.drone`](the_sound_library.md#fn-sound-drone).

<a id="fn-sangeet-match_ragas"></a>
## `sangeet.match_ragas`

```py
sangeet.match_ragas(histogram: 'Any') -> 'list[tuple[str, float]]'
```

Rank the table's ragas by how well their swaras fit a histogram.

It compares note sets only, so ragas with the same swaras score almost the same (for example Bhupali and Deshkar). It is a learning aid, not a judge.

| Argument | Meaning |
|---|---|
| `histogram` | twelve numbers, as from the swara_histogram(sa) method of a sound. |

**Returns.** A list of (name, score) pairs, best first, with scores from 0 to 1.

```py
from funground import sangeet, sound

song = sound.melody("D4 E4 F#4 G4 A4 B4 C#5 D5", tempo=120)
h = song.swara_histogram("D4")    # how much of the song is on each swara
print(sangeet.match_ragas(h)[0])    # the closest raga
```

See also: [`ragas`](#fn-sangeet-ragas), [`raga`](#fn-sangeet-raga).
