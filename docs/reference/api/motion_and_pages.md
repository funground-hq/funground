<a id="motion-and-pages"></a>
# Motion and pages

Part of the [API reference](../API.md).

<a id="fn-frame_duration"></a>
## `f.frame_duration`

```py
f.frame_duration(seconds: 'float') -> 'None'
```

Set how long each page is shown in a saved GIF or MP4.

This is for scripts. It applies to this page and the pages after it, until you call it again. The start is 0.1 seconds. Then save("x.gif") or save("x.mp4") writes every page as a frame, all of the same size.

| Argument | Meaning |
|---|---|
| `seconds` | how long to show the page. It must be above 0. |

**Raises.**

- `ValueError`: seconds is 0 or less.

```py
f.frame_duration(0.2)
```

See also: [`new_page`](#fn-new_page), [`save`](saving.md#fn-save), [`save_gif`](saving.md#fn-save_gif).

<a id="fn-new_page"></a>
## `f.new_page`

```py
f.new_page(width: 'int | CONSTANTS.PAGE | str | None' = None, height: 'int | None' = None) -> 'None'
```

End this page and start a blank one.

This is for scripts (a file with no draw()). Colours, text settings and other styles carry over. The transform starts afresh. After a few pages, save("x.pdf") writes every page. PNG and SVG write x_1.png, x_2.png and so on. In a window, the arrow keys turn the pages.

| Argument | Meaning |
|---|---|
| `width` | a page width in points, or a page name such as "A4" (see page_size). Leave it out to keep the size. |
| `height` | the page height in points. Leave it out when width is a name or None. |

**Raises.**

- `RuntimeError`: an animated sketch has one canvas, so it cannot start a new page.
- `ValueError`: a page name was given together with a height, or the name is unknown.

```py
f.new_page("A5")
```

See also: [`page_count`](#fn-page_count), [`page_size`](#fn-page_size), [`save`](saving.md#fn-save).

<a id="fn-page_size"></a>
## `f.page_size`

```py
f.page_size(name: 'CONSTANTS.PAGE | str', landscape: 'bool' = False) -> 'tuple[int, int]'
```

Return the size of a named page, in points.

Add "Landscape" to the name, or give landscape=True, to turn the page on its side.

| Argument | Meaning |
|---|---|
| `name` | "A3", "A4", "A5", "B5", "Letter", "Legal", "Tabloid" or "Square". Capitals do not matter. "A4Landscape" is also allowed. |
| `landscape` | True turns the page on its side. The default False keeps it upright. |

**Returns.** A (width, height) tuple of whole numbers. page_size("A4") is (595, 842).

**Raises.**

- `ValueError`: the name is not one of the page names.

```py
f.size(*f.page_size("A4"))
```

See also: [`new_page`](#fn-new_page), [`size`](sketch_and_loop.md#fn-size).

<a id="fn-page_count"></a>
## `f.page_count`

```py
f.page_count() -> 'int'
```

Return how many pages the document has so far.

**Returns.** A whole number, 1 or more.

```py
print(f.page_count())
```

See also: [`new_page`](#fn-new_page).
