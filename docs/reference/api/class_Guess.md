<a id="cls-Guess"></a>
# `Guess`

Part of the [API reference](../API.md).

<p class="fg-since">Since 0.2.</p>

```py
Guess
```

The name given by ``ml.guess()``, the thing taught that a picture is nearest to, or by ``ml.doodle()``, the thing a drawing is likeliest to be.

``guess.name`` is the name you taught (or, for ``ml.doodle()``, one of the 15 things it knows). ``guess.score`` (0 to 1) says how sure it is: 1 is fairly sure, 0.5 is a guess between
two. It is not how often the guess is right. ``guess.next`` is the next guesses when you ask for more than one (``k``), the
nearest first; each is a Guess too, with its own name and score and no guesses of its own. ``str(guess)`` is the name.

| Attribute | Meaning |
|---|---|
| `name` | the name you taught. |
| `score` | how sure it is, from 0 to 1. It is not how often the guess is right. |
| `next` | the next guesses when you ask for more than one, the nearest first. Each is a Guess with no guesses of its own. |
