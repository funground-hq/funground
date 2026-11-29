<a id="play"></a>
# Play

Part of the [API reference](../API.md).

<a id="fn-variations"></a>
## `f.variations`

```py
f.variations(fn: 'Callable[..., Any]', *, columns: 'int | None' = None, **values: 'Any') -> 'list'
```

Draw several versions of a drawing side by side, as a labelled contact sheet.

Write the drawing as a function with a parameter, then give a list of values to try. variations() calls the function once for each value, and draws each result in its own cell over f.ground.content, with a thin frame and a label such as "gap = 35".

With one parameter the versions go in one row while every cell stays readable: each picture at least 100 units wide, with its label fitting on one line under it. When they do not fit, they wrap into the grid that makes the cells largest (near-square on a square canvas). columns= chooses the number of columns yourself. With two parameters it tries every pair: one row for each value of the first, one column for each value of the second, so columns= is not allowed.

Each version is drawn as if on the whole canvas, then made smaller to fit its cell. Every cell is made smaller by the same amount and keeps the canvas's coordinates, so a change of size or position shows. Each cell shows only the canvas's rectangle: drawing outside the canvas is cut off in the sheet, but kept in the returned mark. Each version starts from the style you have when you call variations() and no transform, so one version's fill() cannot change the next. Each version also starts from the same random seed, so the versions differ only in the parameter. background() in the function paints only that version's cell; in the returned mark it is a rectangle the size of the canvas.

It works in a script, in setup(), and in draw(), where it draws the sheet again every frame.

| Argument | Meaning |
|---|---|
| `fn` | the function that draws one version. It is called with the parameters by name, such as fn(gap=35). |
| `columns` | with one parameter, how many columns the sheet has, a whole number above 0. The default None chooses: one row while it stays readable, otherwise a grid. A parameter of your function cannot be called columns. |
| `values` | one or two parameters, each with a list of values to try, such as gap=[10, 20, 35]. |

**Returns.** A list with one (values, mark) pair for each version, in order. values is a dictionary such as {"gap": 35}; mark is that version as a Mark, without its frame or label, so chosen.place(0, 0) draws it full size.

**Raises.**

- `TypeError`: fn cannot be called, a parameter is given one value instead of a list, or columns is not a whole number.
- `ValueError`: there is no parameter, more than two, a list is empty, columns is 0 or less or given with two parameters, or the cells do not fit in the canvas.

```py
import funground as f

f.size(400, 300)

def study(gap):
    f.background("white")
    for i in range(6):
        f.circle(60 + i * gap, 150, 20)

f.variations(study, gap=[10, 20, 35, 60])    # one picture for each gap
```

See also: [`keep`](#fn-keep), [`mark`](marks.md#fn-mark), [`random_seed`](randomness_and_noise.md#fn-random_seed).

<a id="fn-keep"></a>
## `f.keep`

```py
f.keep(note: 'str' = '', *, pdf: 'bool' = False, **settings: 'Any') -> 'str'
```

Save this version of your picture in a studio folder, with what made it.

The files go in a folder called studio next to your sketch file (or in the current folder when there is no file). They are numbered in order, after any already there: 001.png, 002.png and so on. Each kept version has a picture (.png), a copy of your sketch (.py), and a record (.json). The record holds your note, the settings you give, every control's value, the random and noise seeds, the size and margin, the page or frame, the date, the versions of funground and Python, the fonts used and the files read. It also lists what it could not keep, such as fonts installed on this computer. It prints one line saying where it saved. Grid guides from show() are not in the picture.

In a script it keeps the canvas as drawn so far, at once. In an animated sketch it keeps the next frame that is drawn: the frame being drawn when you call it from draw(), or the next one when you call it from key_pressed() or another event. The picture, the copy and the record are all written when that frame is complete, so the frame number, the controls, the seeds and the fonts in the record are that frame's. If no frame is drawn (after no_loop()), it keeps the frame on the screen.

The seeds make funground's random() and noise() repeatable: f.random_seed(n) and f.noise_seed(n) with the recorded numbers give the same values again. A recorded seed makes funground's randomness repeatable; it does not make every sketch reproducible. The record's lists of fonts, files read and what it could not keep say what else the picture depends on.

| Argument | Meaning |
|---|---|
| `note` | a few words about this version, such as "gap 35 reads as a rhythm". |
| `pdf` | True also saves a .pdf, a vector drawing that stays sharp when printed. The default is False. |
| `settings` | any values you want to remember with it, such as gap=35. |

**Returns.** The path of the files without their ending, such as "studio/007". In an animated sketch the files appear there when the frame is complete.

**Raises.**

- `RuntimeError`: it is used inside a ``with f.mark()`` block, or before f.size().
- `TypeError`: the note is not text.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.circle(200, 150, 100)
f.keep("a plain circle", size=100)    # notes what you tried
```

See also: [`variations`](#fn-variations), [`save`](saving.md#fn-save), [`random_seed`](randomness_and_noise.md#fn-random_seed).
