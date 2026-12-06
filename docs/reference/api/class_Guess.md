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
``guess.drawing``, for ``ml.doodle()`` and ``ml.doodle_shape()``, is what the model looked at: the drawing made 28 x 28
pixels, dark ink on white, as a picture to show with ``f.image()``. It is None for ``ml.guess()`` and for each Guess
in ``next``.

| Attribute | Meaning |
|---|---|
| `name` | the name you taught. |
| `score` | how sure it is, from 0 to 1. It is not how often the guess is right. |
| `next` | the next guesses when you ask for more than one, the nearest first. Each is a Guess with no guesses of its own. |
| `drawing` | for ml.doodle() and ml.doodle_shape(), the 28 x 28 picture the model looked at; otherwise None. |
