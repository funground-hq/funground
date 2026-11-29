<a id="cls-Raga"></a>
# `Raga`

Part of the [API reference](../API.md).

```py
Raga(name: 'str', thaat: 'str', swaras: 'tuple[str, ...]', aroha: 'str', avaroha: 'str', pakad: 'str', vadi: 'str', samvadi: 'str', time: 'str', notes: 'str' = '', sources: 'tuple[str, ...]' = ()) -> None
```

One raga from funground's small table. It is read-only.

You get one from sangeet.raga(name). str(raga) gives a short summary. A raga is much more than its notes,
and the table gives a start, not the raga.

| Attribute | Meaning |
|---|---|
| `name` | the raga's name. |
| `thaat` | the parent scale it belongs to. |
| `swaras` | the notes it uses, as a tuple of letters such as ("S", "R", "G"). Small r, g, d and n are komal (flat). M is tivra (sharp) Ma. |
| `aroha` | the way up, as a sargam string that sound.melody(text, sa=...) can play. |
| `avaroha` | the way down, as a sargam string. |
| `pakad` | a phrase that marks the raga, as a sargam string. |
| `vadi` | the most important swara. |
| `samvadi` | the second most important swara. |
| `time` | the traditional time of day to perform it. |
| `notes` | where the sources differ, and other things to know. It may be empty. |
| `sources` | a tuple of texts that say where each fact was checked. |

```py
from funground import sangeet, sound

yaman = sangeet.raga("Yaman")
print(yaman.thaat, yaman.swaras)
sound.melody(yaman.aroha, sa="D4").play()
```
