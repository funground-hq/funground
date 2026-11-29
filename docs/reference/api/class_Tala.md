<a id="cls-Tala"></a>
# `Tala`

Part of the [API reference](../API.md).

```py
Tala(name: 'str', beats: 'int', vibhag: 'tuple[int, ...]', tali: 'tuple[int, ...]', khali: 'tuple[int, ...]', sam: 'int', bols: 'tuple[str, ...]', notes: 'str' = '', sources: 'tuple[str, ...]' = ()) -> None
```

One tala from funground's small table. It is read-only.

You get one from sangeet.tala_info(name). Beats are counted from 1, so the sam is beat 1.
str(tala) gives a short summary. Use sangeet.tala(name) to hear the theka.

| Attribute | Meaning |
|---|---|
| `name` | the tala's name. |
| `beats` | how many beats in one cycle. |
| `vibhag` | the divisions, as a tuple of beat counts such as (4, 4, 4, 4). |
| `tali` | the beat numbers that are claps. |
| `khali` | the beat numbers that are waves (the empty beats). |
| `sam` | the first beat, always 1. |
| `bols` | the theka, the drum syllables, one for each beat. |
| `notes` | where the sources differ, and other things to know. It may be empty. |
| `sources` | a tuple of texts that say where each fact was checked. |

```py
from funground import sangeet

teentaal = sangeet.tala_info("Teentaal")
print(teentaal.beats, teentaal.bols)
```
