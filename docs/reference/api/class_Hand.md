<a id="cls-Hand"></a>
# `Hand`

Part of the [API reference](../API.md).

<p class="fg-since">Since 0.2.</p>

```py
Hand
```

One hand found by ``ml.hand()``.

It has 21 named points, each an ``f.Vector`` in the source's pixels: ``hand.wrist``, ``hand.thumb_tip``,
``hand.index_finger_tip`` and so on (the list is in ``ml.hand``). ``hand.points`` is a dict of every name and point, in
the model's order. ``hand.score`` is how sure the model is, from 0 to 1. A hand has no side in this version.

| Attribute | Meaning |
|---|---|
| `points` | a dict of every point name and its f.Vector, in the model's order. |
| `score` | how sure the model is, from 0 to 1. |
