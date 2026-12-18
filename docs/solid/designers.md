# Forms, patterns and pictures: the solid library for designers

> **Not yet released.** The names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026. Names added since, such as `svg_shape`, `sketch_shape`, `text_shape`, `stamp`, `lay_flat`, `mirror`, `row` and `ring`, are still provisional.

Code is a good tool for forms that follow a rule: a vase whose wall waves seven times and turns as it rises, a
coaster whose holes swell where the noise is high, a box family with one lid rule. Change a number and the form
changes everywhere. This page collects the ways to make forms, the ways to show them, and what a printer needs from
them.

![A twisted green vase with seven waves round its wall](images/twisted_vase.png)

## Forms

### From a profile: `revolve`

Draw half an outline, then spin it round the up axis, as on a potter's wheel. x is the distance from the axis and y
is the height:

```py
profile = [(0, 0), (22, 0), (26, 6), (18, 30), (12, 48), (16, 60),
           (14, 60), (10, 48), (16, 30), (23, 6), (0, 3)]
cup = solid.revolve(profile, sides=128)
```

![A profile on the left and the cup it spins into on the right](images/revolve.png)

The profile above has a wall: it goes up the outside and comes back down the inside. A profile that is only the
outside line makes a full, solid object. `degrees=180` spins only half way, which shows the inside.

### From an outline: `extrude`, with twist and taper

`extrude` lifts a flat shape. `twist` turns its top by some degrees, and `top_scale` makes the top bigger or
smaller. Hollow it by taking away a smaller copy lifted off the floor:

```py
outside = solid.extrude(outline(32, 4), 120, twist=90, top_scale=0.8)
inside = solid.extrude(outline(30, 4), 120, twist=90, top_scale=0.8)
vase = outside - inside.translate(0, 0, 3)             # a 3 mm floor
```

The whole program, with `outline()` making a circle with seven bumps, is
[`twisted_vase.py`](../../examples/make/solid/twisted_vase.py). The shape to extrude can be anything that makes an
outline:

| Shape | How |
|---|---|
| A list of points | `[(0, 0), (40, 0), (20, 30)]`: y counts upward, as on a graph |
| Text | `f.text_path("Hello", 0, 0)`: holes in letters stay holes |
| A drawn path | `p = f.path()`, then `p.circle(...)`, `p.rect(...)`, curves, booleans |
| An SVG file | `solid.svg_shape("logo.svg")`: a logo from your drawing program, at its true size in mm |
| A word at a true height | `solid.text_shape("Asha", 10)`: capitals exactly 10 mm tall, in any font and style |
| What a sketch drew | `solid.sketch_shape()`: circles, rectangles, shapes and letters drawn with `f.` commands |

### Along a path: `sweep`

`sweep` carries a flat shape along a path in space, the way icing is piped from a bag: a handle, a hook, a spring,
a rail, a bangle. The shape is its cross-section, any outline `extrude` takes, and its (0, 0) rides on the path. The
path is a list of points in mm, `(x, y, z)`, or `(x, y)` for a path on the bed. At each point the shape is set
square to the path, and it does not spin about the path as it goes, so a path drawn on the bed keeps the shape's
up as up and the part prints lying down.

```py
bar = [(-3, -2), (3, -2), (3, 2), (-3, 2)]           # 6 mm wide, 4 mm thick
hoop = [(30 * math.cos(math.radians(a)), 30 * math.sin(math.radians(a))) for a in range(0, 360, 5)]
bangle = solid.sweep(bar, hoop, closed=True)          # closed: the end joins the start, no seam
wire = [(1.5 * math.cos(math.radians(a)), 1.5 * math.sin(math.radians(a))) for a in range(0, 360, 20)]
spring = solid.sweep(wire, [(10 * math.cos(math.radians(a)), 10 * math.sin(math.radians(a)), a / 45)
                            for a in range(0, 1081, 10)])  # three turns, 8 mm apart
```

The path is straight between its points, so give a curve plenty of them: every 5 or 6 degrees is smooth. A bend
tighter than the shape is wide would make the solid cross itself, and so would a path that comes back within the
shape's width of itself (a spring whose turns touch). `sweep` says which, and at which point, instead of making a
broken solid. `solid.mesh_resource(part).approximations` says how much thinner than the shape the solid is at its
sharpest bend. [`bag_hook.py`](../../examples/make/solid/bag_hook.py) makes a hook with a hanging loop, both
swept from one rounded bar.

### Between outlines: `blend`

`blend` turns one outline into another as it rises: a square foot that becomes a round rim, a star that becomes a
flower. Give it the outlines, any `extrude` takes but with no holes, and the height of each in mm:

```py
foot = [(-35, -35), (35, -35), (35, 35), (-35, 35)]
rim = [(44 * math.cos(math.radians(a)), 44 * math.sin(math.radians(a))) for a in range(0, 360, 5)]
pot = solid.blend([foot, rim], [0, 90])
```

Between two outlines the sides are straight; add an outline in between for a waist or a bulge. Points are matched
going round each outline anticlockwise from its right-hand side: by angle round its middle when every outline goes
once round its middle (a square, a star, a flower), else by the length round. So the square's corners meet the
circle at 45 degrees, and petals stay square to a circle. Outlines that would cross on the way up (an outline and
its mirror image) are an error that says between which two, and how high. For a hollow form, blend the inside too
and take it away. [`square_to_round_planter.py`](../../examples/make/solid/square_to_round_planter.py) does, with a
flower's waist on the way up and a drain hole.

### From a drawing: `svg_shape`

Draw the outline in the program you know (Inkscape, Illustrator, Figma, Affinity, CorelDRAW), save it as SVG, and
make it solid:

```py
logo = solid.svg_shape("logo.svg")           # at its true size in mm
badge = solid.extrude(logo, 3)
```

A file whose size is in mm, cm, inches or points comes in at exactly that size. A file in pixels does not say how
big it is: funground reads 96 pixels to the inch (72 for Illustrator, whose "pixels" are points) and warns with the
size it got. `solid.svg_shape("logo.svg", width=60)` sets the width in mm instead. What prints is what is dark on
the page: a white shape cuts a hole, a white background is ignored, and in an outline-only file (for a laser
cutter) an outline inside another is a hole. It was tested on files in the habits of eleven programs
(`solid/tests/svg/`).

### From a sketch: `sketch_shape`

Draw with funground's own commands, as every gallery sketch does, and `solid.sketch_shape()` takes what this
frame has drawn so far as one shape:

```py
f.fill("black")
f.circle(30, 30, 50)
f.fill("white")
f.circle(30, 30, 10)                        # white cuts: a hole
coaster = solid.extrude(solid.sketch_shape(), 4)
```

The rule is the same as for an SVG file: what is dark adds, white cuts. `background()` is the paper, whatever its
colour, so it is never part of the shape. As in every solid, a number is a millimetre: the circle above is 50 mm
across, as `f.path().circle(30, 30, 50)` would be. A drawing made for a 640-wide window comes out 640 mm wide, so
`width=` sets the size instead. A drawing sized with `f.mm()`, as for a PDF or a laser cutter, counts in points:
`unit="pt"` reads it at its true size. (That a number is a millimetre here is the default until the maintainer
answers Q-S1.) Give a picture, `solid.sketch_shape(picture)`, to take only what was drawn on a picture from
`f.create_graphics()` or a layer. A shape made with `begin_shape()` is filled only when it ends with
`end_shape(close=True)`. `examples/make/solid/sketch_to_solid.py` makes a flower button and a spinning top this way.

### Repeat and mirror: `row`, `ring`, `mirror`

Many forms are one part, repeated by a rule. `part.row(5, x=12)` makes five copies, each 12 mm further along; a row
of rows is a grid. `part.ring(24)` turns 24 copies evenly round the up axis, for teeth, spokes and petals; place
the part away from the axis first. `part.mirror("x")` reflects it, so `half + half.mirror("x")` is the same on both
sides. Each gives one solid.

```py
tooth = solid.box(3, 5, 6).translate(-1.5, 21, 0)
gear = solid.cylinder(6, 44) + tooth.ring(24) - solid.cylinder(8, 5).translate(0, 0, -1)
plate = solid.box(70, 50, 3) - solid.cylinder(5, 4).translate(10, 10, -1).row(6, x=10).row(4, y=10)
```

`examples/make/solid/repeat_and_mirror.py` makes a gear blank, a peg plate and a bracket this way, each in under
ten lines.

### Hollow: `hollow`

A pot, a lamp shade or a box need only their skin. `part.hollow(1.6, open="top")` takes the inside away and leaves
walls at least 1.6 mm thick (at most about 2% more), with the top open and a floor of the same thickness. Leave
`open` out for a closed shell. A solid pot 90 mm tall weighs about 300 g of PLA; hollow with 1.6 mm walls, about
40 g. `examples/make/solid/pencil_pot.py` prints both. A wall of 1.2 mm or more (three lines of a 0.4 mm nozzle)
prints well; `solid.check()` says when a wall is thinner than the nozzle can make.

### On a solid: `stamp`

A drawing can also go *on* a solid, as a rubber stamp goes on paper: standing up from it, pressed into it, or cut
right through it. The drawing is a path (`solid.text_shape()`, `f.text_path()`, `f.path()`, `solid.svg_shape()`, `solid.sketch_shape()`) or a list of points, in
mm.

```py
f.text_size(8)
tag = solid.box(50, 20, 3)
tag = tag.stamp(f.text_path("Asha", 0, 0), 0.6)                   # raised 0.6 mm (the default is raised)
tag = tag.stamp(solid.svg_shape("leaf.svg", width=8), 1, "pressed", side="bottom")
tag = tag.stamp([(0, 0), (4, 0), (2, 3)], 1, "through", at=(20, 0))    # a triangular hole, 20 mm right of the middle
```

`side` is `"top"` (the default), `"bottom"`, `"front"`, `"back"`, `"left"` or `"right"`: one of the six faces of
the solid's box. The drawing reads as you would see it standing in front of that side, with its middle at the
side's middle; `at=(x, y)` moves it. If part of the drawing is past the solid's edge, a warning says how much.

The stamp follows the surface it lands on, so letters pressed into a dome stay 1 mm deep all over it. Two things
to know, which the mesh's lines also say (`solid.mesh_resource(part).approximations`):

- **The depth is measured straight in from the side.** On a slope the stamp is thinner than that, measured square
  to the surface. A raised stamp on a slope also comes to a knife edge along its downhill side, and the thin-wall
  check finds it. Raise on flats; press into slopes.
- **It marks every surface facing that side under the drawing**, not only the first: a drawing over a cup's mouth
  is pressed into its inner floor too. Keep a stamp over solid material.

[`pebble_stamp.py`](../../examples/make/solid/pebble_stamp.py) does all three: initials raised on the pebble's
flat top, a star cut through, and a wave pressed into its sloping side.

![A grey pebble from above and from the front: raised initials on its flat top, a star-shaped hole, and a wave pressed into its side](images/pebble_stamp.png)

### From a picture: `relief` and `lithophane`

A picture, a photo or a drawing made in code, can become a plate whose thickness follows how light each part is.

```py
tile = solid.relief("moon.png", 80, depth=3)          # 80 mm wide; light parts stand 3 mm higher than dark
window = solid.lithophane("cat.jpg", 100)             # thin where light, thick where dark
```

A **relief** stands up where the picture is light: under light from the side, the picture shows in its shadows.
`base` is how thick black is (1 mm unless you say). A **lithophane** works the other way round: it is thin where the
picture is light, so when you hold it up to a window or a lamp the thin parts glow and the picture appears. It is
0.8 mm where white and 3 mm where black unless you give `thinnest=` and `thickest=`. Print it in white. Both lie on
the bed with the picture's top at the back, and read the right way round seen from above. The picture can be a
file name or a picture from `f.load_image()` or `f.create_graphics()`; see-through parts count as white.

What it assumes, in the mesh's lines (`solid.mesh_resource(part).approximations`):

- **The picture becomes points** at most 0.2 mm apart (never more than it has pixels), with straight slopes between.
  0.2 mm is about half the width of a 0.4 mm nozzle's line, already finer than it prints.
- **Lightness is CIE L\*,** how light a colour looks to the eye, from black (0) to white (100), not the plain mean of
  red, green and blue: a pure green counts lighter than a pure blue.
- **The light model is a straight line.** A lithophane takes light to fade evenly with thickness. Real plastic dims
  it faster in the first millimetre, and by how much depends on the filament and its colour. 0.8 to 3 mm is a
  common range for white PLA, **but funground has not printed one to check**: print a small one with your filament
  and your light first, and change `thinnest` and `thickest` to suit.

[`moon_lithophane.py`](../../examples/make/solid/moon_lithophane.py) draws a moon over hills in code and makes a
lithophane of it, with a frame that keeps it flat.

![A drawing of a crescent moon over two rows of hills, and the white framed lithophane made from it](images/moon_lithophane.png)

### From a rule: loops and noise

A loop places many small solids; `sum()` joins them, and one cut takes them all away at once:

```py
holes = []
for row in range(-5, 6):
    for col in range(-5, 6):
        x, y = (col + 0.5 * (row % 2)) * 9, row * 7.8        # a honeycomb grid
        r = 1 + 3 * f.noise(x * 0.03, y * 0.03)              # big where the noise is high
        holes.append(solid.cylinder(6, 2 * r, sides=6).translate(x, y, -1))
coaster = solid.cylinder(4, 100) - sum(holes[1:], holes[0])
```

![A coaster with hexagonal holes, in clay on the left and as a line drawing from above on the right](images/noise_coaster.png)

`f.noise_seed()` picks the pattern: each seed gives another coaster with the same rule
([`noise_coaster.py`](../../examples/make/solid/noise_coaster.py)).

### From a family: functions

Put the rule in a function and call it for every size.
[`parametric_box.py`](../../examples/make/solid/parametric_box.py) makes a rounded box and a lid that fits from
three numbers. The gap between the lid's lip and the box wall (the *clearance*) is one constant, measured once on
your printer.

![A blue rounded box and a yellow lid with a lip, side by side](images/parametric_box.png)

## Pictures

`solid.render()` makes a finished picture: put it on the canvas with `f.image()` or save it as a PNG.

### Three styles

![Three linked rings in the shaded, clay and lines styles](images/styles.png)

| Style | Looks like | Use it for |
|---|---|---|
| `"shaded"` | A photo of the print, with colour and a little shine | Product shots and sharing |
| `"clay"` | A white study model with outlines | Judging form without colour; presentations |
| `"lines"` | A line drawing, black on white | Diagrams, instructions and laser engraving |

### Light, shadow and lens

![An arch under the usual sun, a low western sun, and a wide lens](images/lighting.png)

- `sun=(direction, height)` in degrees: the compass direction the light comes from (0 north, 90 east) and how high
  the sun is. Leave it out and the sun stays over your left shoulder however you turn the object.
- `shadow=False` takes the floor shadow and the cast shadows away.
- `perspective=40` looks through a camera lens that sees 40 degrees across. `0` (the usual) keeps parallel lines
  parallel.
- `background="white"` fills the background. Without it the picture is see-through except for the object and its
  shadow, so you can place it on any canvas.

### Colour and several objects

Give a list of solids and a list of colours, one each. They share one picture, light and shadow:

```py
picture = solid.render([box, lid], 640, 400, color=["cornflowerblue", "gold"], background="white")
```

Without `color=`, a solid takes the current fill colour (`f.fill("teal")`).

## Designing for a printer

| Rule of thumb | Why |
|---|---|
| Walls at least 1.2 mm (three lines of a 0.4 mm nozzle) | Thinner walls print weak or not at all |
| Overhangs no more than 45 degrees from upright | Each layer must sit mostly on the one below; steeper needs support |
| 0.2 to 0.4 mm clearance between parts that fit together | Plastic spreads a little; measure once with a test piece |
| Biggest flat face down | It sticks to the bed and needs no support |
| Holes and cuts overlap the thing they cut | Faces that only touch leave thin skins and slicer errors |
| Check `is_printable()` before saving | It is False when the mesh is not closed |

### Check it against your printer

Name your printer, and funground checks the part before you save it. Each check says one of three things: **ok**,
**PROBLEM** (with the number, the limit, and where the limit comes from), or **not checked**, so a check that did
not run is never counted as passed.

```py
tag = solid.box(300, 20, 3)
print(solid.check(tag, "Prusa MINI+"))
```

```
on Prusa MINI+, in PLA:
  PROBLEM     too big for the bed: 300 x 20 x 3 mm, and Prusa MINI+'s bed is 180 x 180 x 180 mm (typical for this printer, not yet checked: check yours). Make it smaller with .scale(), or print it in parts
  ok          no wall thinner than 0.8 mm (two widths of a 0.4 mm nozzle), slicing it up, across and along, at most 2 mm apart
  ok          no face leans out more than 45° past upright, except on the bed: it prints without supports
  ok          Prusa MINI+'s nozzle reaches 280 °C (typical for this printer, not yet checked: check yours); PLA prints at 190 to 220 °C (a common spool)
  not checked how the slicer fills it, bridges, and whether the first layer sticks: the slicer's preview shows these
```

`solid.printers()` lists the printers funground knows. Yours is not there? Give its numbers:
`solid.printer(bed=(220, 220, 250), nozzle=0.4)`. Materials are `"PLA"` (the default), `"PETG"`, `"ABS"`, `"ASA"`
and `"TPU"`; ABS and ASA warp in an open printer, and the check says so. `tag.save("tag.3mf", printer="Prusa MINI+")`
runs the same checks and warns about each problem, then saves anyway: you decide.

**Thin walls** are found the way a slicer sees them: funground slices the part up, across and along, and in each
slice shrinks every wall by half the limit and grows it back. A wall thinner than the limit vanishes and does not
come back. A ball's top layers and a cone's tip are narrow in one direction only and print fine, so a spot counts
only where two directions agree. The sentence says how thin the thinnest wall is, and between which heights.

**Overhangs** are faces that lean out more than 45 degrees past upright (a flat ceiling leans 90), anywhere but on
the bed. Each layer is laid on the one below, and such a face has too little underneath. The sentence gives their
area, the steepest lean and between which heights; often the fix is to turn the part so they face up. A slicer can
bridge a short flat span between two walls without support, so a window's top or a floor between walls may print
anyway: the check cannot tell a bridge from an overhang, and says so.

**Lay it flat.** `part.lay_flat()` gives a copy turned onto the side that prints best: the least support, then the
most area on the bed (it sticks better), then the lowest. It tries the six faces of the part's box and the biggest
flat faces it could rest on. When another side would need less support, the overhang sentence says so and names
`.lay_flat()`; when no side helps, as for a ball, it says "supports needed".

```py
tee = solid.box(10, 10, 20).translate(10, 0, 0) + solid.box(30, 10, 4).translate(0, 0, 20)
print(solid.check(tee))                 # PROBLEM ... On another side it needs none: .lay_flat() turns it
print(solid.check(tee.lay_flat()))      # ok      no face leans out more than 45° past upright ...
```

A printer's numbers are typical for it, as its maker publishes them, but not yet checked against the makers' pages:
check yours. A material's are typical of a common spool, and your spool's
label may differ.

You can measure overhangs from the mesh. On the twisted vase, the steepest underside of the outer wall leans 13
degrees past upright, well inside 45, so it prints with no support. A deeper wave or a bigger twist makes it
steeper.
