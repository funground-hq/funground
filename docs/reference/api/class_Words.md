<a id="cls-Words"></a>
# `Words`

Part of the [API reference](../API.md).

<p class="fg-since">Since 0.2.</p>

```py
Words
```

The words heard by ``ml.words()``.

``words.text`` is what was said, with the model's own capitals and punctuation, and is never empty. ``words.score`` (0 to 1)
is how sure the model is. ``words.is_new`` is True in the frame the answer first shows up, and False in the frames after, so
``if words and words.is_new:`` does something once for each thing said. ``str(words)`` is the text.

| Attribute | Meaning |
|---|---|
| `text` | what was said, with the model's own capitals and punctuation. It is never empty. |
| `score` | how sure the model is, from 0 to 1. |
| `is_new` | True in the frame the answer first shows up, and False in the frames after. |
