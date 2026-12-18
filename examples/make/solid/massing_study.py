"""A massing study at 1:500: a site, five blocks from a table, four drawings and a model to print.

Each block is a row in BLOCKS: where it stands and how big it is in metres, and how many floors. The sketch
builds the blocks at the model's scale, then makes a sheet of four pictures: a clay view, a plan, the south
elevation and the shadows at three times on one day. It saves massing_study.png and massing_study.3mf, ready to
print as a site model. y points north.
Guide: docs/solid/architects.md.
"""
import math

import funground as f
from funground import solid

SCALE = 500                # 1:500: one metre is 2 mm
FLOOR = 3.5                # m, floor to floor
SITE = (120, 80)           # m, east-west and north-south
LATITUDE = 19.1            # degrees north, for the sun
DAY = 172                  # day of the year: 21 June

#          x,  y (m, from the site's south-west corner), width, depth (m), floors
BLOCKS = [(10, 10, 40, 18, 4),
          (10, 28, 16, 40, 6),
          (60, 12, 22, 22, 16),
          (88, 10, 24, 56, 3),
          (36, 48, 36, 22, 8)]


def mm(metres):
    return metres * 1000 / SCALE


def block(x, y, width, depth, floors):
    height = floors * FLOOR
    mass = solid.box(mm(width), mm(depth), mm(height)).translate(mm(x), mm(y), mm(1))
    for level in range(1, floors):                        # a shallow groove at each floor: the model reads by storey
        cut = mm(level * FLOOR)
        band = (solid.box(mm(width) + 2, mm(depth) + 2, 0.3).translate(mm(x) - 1, mm(y) - 1, mm(1) + cut - 0.15)
                - solid.box(mm(width) - 0.6, mm(depth) - 0.6, 1).translate(mm(x) + 0.3, mm(y) + 0.3, mm(1) + cut - 0.5))
        mass = mass - band
    return mass


def sun(latitude, day, hour):
    """Where the sun is, as (compass direction, height) in degrees: a good enough formula for a study."""
    tilt = 23.44 * math.sin(math.radians(360 / 365 * (284 + day)))
    hour_angle = math.radians(15 * (hour - 12))
    lat, dec = math.radians(latitude), math.radians(tilt)
    height = math.asin(math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(hour_angle))
    from_south = math.atan2(math.sin(hour_angle),
                            math.cos(hour_angle) * math.sin(lat) - math.tan(dec) * math.cos(lat))
    return (math.degrees(from_south) + 180) % 360, math.degrees(height)


site = solid.box(mm(SITE[0]), mm(SITE[1]), mm(1))
blocks = [block(*row) for row in BLOCKS]
model = site + sum(blocks[1:], blocks[0])
model.save("massing_study.3mf")
area = sum(w * d * n for _x, _y, w, d, n in BLOCKS)
print(f"Saved massing_study.3mf: {[round(n) for n in model.size]} mm; floor area {area:,} m2")

W = 960                                                   # the sheet: three rows
f.size(W, 340 + 220 + 260)
f.background("white")
f.text_size(14)
f.text_align("left", "top")
f.image(solid.render([site] + blocks, W // 2, 340, turn=-35, tilt=35, style="clay"), 0, 0)
f.image(solid.render(model, W // 2, 340, turn=0, tilt=90, style="lines"), W // 2, 0)   # turn=0: north is up
f.image(solid.render(model, W, 220, turn=0, tilt=0, style="lines"), 0, 340)            # looking north
f.fill("dimgray")
f.text("clay view", 10, 10)
f.text("plan, north up", W // 2 + 10, 10)
f.text("south elevation", 10, 350)
for i, hour in enumerate((9, 12, 16)):
    direction, height = sun(LATITUDE, DAY, hour)
    picture = solid.render(model, W // 3, 240, turn=0, tilt=55, style="clay", sun=(direction, height))
    f.image(picture, i * (W // 3), 560)
    f.fill("dimgray")
    f.text(f"{hour}:00, sun {direction:.0f}° round, {height:.0f}° up", i * (W // 3) + 10, 570)
f.save("massing_study.png")
f.show()
