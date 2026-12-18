# Models at scale: the solid library for architects

> **Not yet released.** The names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026.

A massing model, a sun study, a section through a house: each is a few boxes, a cut and a view. Written as code,
the model comes from a table of numbers, so a change to the brief is a change to one row. The same model gives the
drawings and the file for the printer.

![A sheet of four drawings of five blocks on a site: a clay view, a plan, a south elevation and three sun studies](images/massing_study.png)

## Scale first

The library works in millimetres of model, which is what the printer makes. Work in metres and convert once:

```py
SCALE = 500                       # 1:500

def mm(metres):
    return metres * 1000 / SCALE  # 1 m is 2 mm at 1:500
```

| Scale | 1 m is | A 3.5 m storey is | Smallest detail that prints (about 0.8 mm) |
|---|---|---|---|
| 1:1000 | 1 mm | 3.5 mm | 0.8 m: whole buildings only |
| 1:500 | 2 mm | 7 mm | 0.4 m: storeys, setbacks |
| 1:200 | 5 mm | 17.5 mm | 0.16 m: windows, balconies |
| 1:100 | 10 mm | 35 mm | 0.08 m: walls, slabs, stairs |

Decide what the model must show, then choose the scale that makes the smallest of those things at least 0.8 mm.

## Massing from a table

Each block is a row: where it stands, how big it is, how many floors:

```py
FLOOR = 3.5
#          x,  y,  width, depth (m), floors
BLOCKS = [(10, 10, 40, 18, 4),
          (60, 12, 22, 22, 16),
          (36, 48, 36, 22, 8)]

blocks = [solid.box(mm(w), mm(d), mm(n * FLOOR)).translate(mm(x), mm(y), 0) for x, y, w, d, n in BLOCKS]
area = sum(w * d * n for _x, _y, w, d, n in BLOCKS)       # floor area, in m2
```

y points north. [`massing_study.py`](../../examples/make/solid/massing_study.py) adds a site plate and a shallow
groove at every floor, so the printed model reads by storey. It prints the floor area and makes the sheet above.

## Plans, elevations and sections

A drawing is a view. `turn` is the compass turn of the camera and `tilt` how far it looks down:

| Drawing | View |
|---|---|
| Plan, north up | `turn=0, tilt=90, style="lines"` |
| South elevation (looking north) | `turn=0, tilt=0, style="lines"` |
| East elevation (looking west) | `turn=90, tilt=0` |
| Axonometric | `turn=-30, tilt=35`, no perspective (the usual) |
| Eye-level view | `tilt=5, perspective=50` |

Orthographic views (no `perspective`) keep sizes true across the drawing, as plans and elevations need.

A **section** is a slice through the building. In code it is a boolean: keep the building only where it overlaps a
big box, `building & cutter`, or take the box away, `building - cutter`. The cut faces show walls, slabs and roof in
their thickness:

```py
cutter = solid.box(1000, mm(WIDTH) / 2, 1000).translate(-500, 0, -500)    # everything south of the middle
back_half = building - cutter
picture = solid.render(back_half, 450, 380, turn=0, tilt=12, style="clay")
```

![A house with a pitched roof, and the same house cut through the middle showing two storeys](images/house_section.png)

[`house_section.py`](../../examples/make/solid/house_section.py) builds the house at 1:100: walls, a floor slab, a
partition with a door, windows and a hollow roof. It saves both halves, apart, to print, which is the classic way to
show a section model.

## Sun studies

`sun=(direction, height)` places the sun: the compass direction the light comes from (0 is north, 90 east) and its
height in degrees. The massing example has a short function that works them out for a latitude, a day of the year and
an hour:

```py
direction, height = sun(19.1, 172, 16)          # Mumbai, 21 June, 4 pm
picture = solid.render(model, 320, 240, turn=0, tilt=55, style="clay", sun=(direction, height))
```

The formula is the textbook one, with a simple approximation for the sun's yearly swing north and south (its
*declination*), good to about a degree: enough for a study. It knows nothing of time zones, summer time or the
*equation of time* (the sun running up to a quarter of an hour ahead of or behind the clock), so its hours are
solar time: noon is when the sun is highest. At noon on 21 June it gives 86 degrees up for Mumbai, as an almanac
does. For a planning
submission, check the shadows with a tool your authority accepts.

## Printing a site model

- **Base plate:** 1 to 2 mm under the whole site, so the blocks print as one piece. The massing example raises every
  block onto it.
- **Large sites:** a printer bed is often 200 to 250 mm square. Cut the site into tiles with `&` and a box per tile;
  print them flat and glue them.
- **White or grey filament** reads like a card model. Print slowly with fine layers (0.12 mm) for crisp storeys.
- **Sections:** save the two halves apart (`back.translate(0, 20, 0)`), so both cut faces lie on the bed or face up.

## What it is not

It is not BIM: there are no walls that know they are walls, no IFC, no materials or schedules. It does not import
Revit, Rhino or SketchUp models. It is for studies, teaching and printed models made from rules and tables: fast to
change, easy to explain, and the same code gives the drawings and the print.
