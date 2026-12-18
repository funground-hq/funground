# Your first printed object: a name tag

> **Not yet released.** The names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026.

You will make a name tag with raised letters and a hole for a key ring, look at it from every side, and save a
file you can print. It takes about twenty lines.

![Four steps of a name tag: a plate, a hole, letters, the finished picture](images/learn_steps.png)

## Before you start

Install the solid library, a separate package as the models library is. It brings funground and the geometry
engine, manifold3d, with it:

```sh
python -m pip install funground-solid
```

You need a slicer to print: PrusaSlicer, Cura, Bambu Studio and OrcaSlicer are free. If you have no printer, the
slicer still shows you how the print would go.

## Three things to know first

1. **Sizes are millimetres.** `solid.box(50, 22, 3)` is 5 cm long and 3 mm thick, which is what the printer makes.
2. **z is up.** x goes right, y goes away from you, z goes up from the printer's bed. A solid starts with its
   corner (box) or its middle (cylinder, sphere) at the origin, (0, 0, 0).
3. **A solid never changes.** `.translate()`, `+` and `-` give you a new solid. The old one is still there, so you can
   use a hole twice.

## Step 1: a plate

```py
from funground import solid

plate = solid.box(50, 22, 3)              # 50 wide, 22 deep, 3 tall
print(plate.size)                         # (50.0, 22.0, 3.0)
```

## Step 2: cut a hole

A hole is a solid you take away. Make a cylinder (a tube shape: height first, then diameter, the distance across,
as `f.circle` takes it and as calipers measure it) and subtract it:

```py
hole = solid.cylinder(5, 6).translate(5, 11, -1)    # 5 tall, 6 across, moved to the left end
plate = plate - hole
```

The hole starts 1 mm below the plate and is taller than it. If it started exactly at the bottom, the two faces
would sit on top of each other and the printer could get a paper-thin skin where you wanted a hole.

## Step 3: add letters

`f.text_path()` gives the outline of some text. `solid.extrude()` lifts an outline into a solid:

```py
import funground as f

f.text_size(12)                            # capitals about 8.7 mm tall (see below)
f.text_style("bold")                       # thick letters print better
f.text_align("center", "center")
letters = solid.extrude(f.text_path("Asha", 0, 0), 2)    # 2 mm tall
tag = plate + letters.translate(28, 11, 3)                  # stand them on the plate
```

`f.text_size(12)` sets the font's *em*, the height the font is designed in, which is taller than its letters: a capital comes out about 8.7 mm tall. When the letters' height matters, `solid.text_shape("Asha", 12, style="bold")` gives capitals exactly 12 mm tall, starting at x = 0 on the line y = 0, whatever the canvas's text settings are.

`+` joins solids into one. The letters stand on top of the plate (z = 3), so they touch it and print as one piece.

Each sign has a method with the same meaning, which your editor shows when you type a dot: `a.join(b)` is `a + b`,
`a.cut(b)` is `a - b`, and `a.common(b)` is `a & b`, the part the two share. `translate` moves a solid and `rotate`
turns it, as `f.translate` and `f.rotate` do in 2D, with one difference: in 3D each gives you a new solid and
changes nothing else. Two more help you place things: `letters.centered()` puts the middle of the letters at
x = 0, y = 0, and `part.on_bed()` lowers a part until its lowest point is on the printer's bed.

## Step 4: look at it

There are two ways. `solid.draw()` is quick enough to follow the mouse:

```py
def setup():
    f.size(600, 400)

def draw():
    f.background("white")
    f.fill("darkorange")
    solid.draw(tag, 300, 200, 400, turn=f.mouse_x)    # move the mouse to spin it

f.run()
```

`solid.render()` takes about half a second and gives a finished picture, with a sun, a shadow and smooth curves.
Put it on the canvas with `f.image()`, or save it:

```py
picture = solid.render(tag, 600, 400, color="darkorange")
picture.save("tag.png")
```

![The same tag drawn quickly on the left and rendered on the right](images/draw_and_render.png)

`turn` spins the object; `tilt` is how far you look down on it. Try `tilt=90` (from above) and `tilt=0` (from the
side):

![Six views of one block, from different turns and tilts](images/turn_and_tilt.png)

## Step 5: save it and print it

```py
print(tag.is_printable())        # True: closed, with a clear inside and outside
tag.save("tag.3mf")
```

Saving prints two lines that start `tag.3mf, not checked:`. They say what nobody has checked yet: whether it fits your printer's bed, whether its walls are thick enough and whether it overhangs (give `save("tag.3mf", printer=...)` to check those), and what only the slicer can show. A file is never quietly treated as checked.

Open `tag.3mf` in your slicer. It arrives at its real size, because 3MF files say they are in millimetres. Slice
it, look at the layers, and print. Everything is in
[`examples/make/solid/name_tag.py`](../../examples/make/solid/name_tag.py): press R in its window for a rendered
picture.

## When something goes wrong

| What you see | Why, and what to do |
|---|---|
| `The solid library is a separate install` | Run `python -m pip install funground-solid`. |
| The letters are mirrored or upside down | A drawn path is read as it looks on the canvas, seen from above. Typed points count y upward, as on a graph. |
| A hole has a thin skin over it | Make the hole taller than the thing it cuts, and start it below. |
| The slicer says the model has errors | Check `is_printable()`. Pieces that only touch at an edge or a point are a common cause: overlap them a little. |
| The print falls over or sags | Parts that hang in the air need support. Turn the object so its biggest flat face is on the bed. |

## Try next

- Change the plate into a stadium shape: a box with a cylinder at each end ([`name_tag.py`](../../examples/make/solid/name_tag.py)).
- Make a vase with `solid.revolve()`: see the [designers' page](designers.md).
- Make your house at 1:100 and cut it in half to see the rooms: see the [architects' page](architects.md).
