<a id="cls-Heard"></a>
# `Heard`

Part of the [API reference](../API.md).

<p class="fg-since">Since 0.2.</p>

```py
Heard
```

The name of a sound, given by ``ml.sound()``.

``heard.name`` is the sound's name in English, for example ``"Dog"`` or ``"Speech"``. ``heard.score`` (0 to 1) is how sure the
model is of that name. ``heard.next`` is up to four more guesses, the likeliest first; each is a Heard too, with its own name
and score, no guesses of its own, and ``is_new`` False. ``heard.is_new`` is True in the frame an answer first shows up, and False
in the frames after. ``str(heard)`` is the name. The name is often a broad one, and it can be wrong.

| Attribute | Meaning |
|---|---|
| `name` | the sound's name in English, for example "Dog" or "Speech". |
| `score` | how sure the model is of that name, from 0 to 1. |
| `next` | up to four more guesses, the likeliest first. Each is a Heard with no guesses of its own. |
| `is_new` | True in the frame an answer first shows up, and False in the frames after. |
