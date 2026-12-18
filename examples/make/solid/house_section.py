"""A house with a pitched roof, cut in half to show its rooms: a section model.

A section is a slice through a building. Here it is a boolean: the house, kept only where it overlaps a big box
(the & operator). The cut faces show the walls, floors and roof in thickness, the way a section drawing does.
It saves house_section.3mf (both halves, apart, to print) and house_section.png.
Guide: docs/solid/architects.md.
"""
import funground as f
from funground import solid

SCALE = 100                     # 1:100: one metre is 10 mm
LENGTH, WIDTH = 10.0, 7.0       # m
STOREY, WALL, SLAB = 2.8, 0.3, 0.25
ROOF_RISE = 2.6                 # m from the eaves to the ridge


def m(metres):
    return metres * 1000 / SCALE


def house():
    outside = solid.box(m(LENGTH), m(WIDTH), m(2 * STOREY))
    rooms = solid.box(m(LENGTH - 2 * WALL), m(WIDTH - 2 * WALL), m(2 * STOREY)).translate(m(WALL), m(WALL), m(SLAB))
    shell = outside - rooms
    floor = solid.box(m(LENGTH), m(WIDTH), m(SLAB)).translate(0, 0, m(STOREY))
    partition = solid.box(m(WALL / 2), m(WIDTH), m(2 * STOREY)).translate(m(LENGTH * 0.45), 0, 0)
    door = solid.box(m(1.0), m(WIDTH), m(2.1)).translate(m(LENGTH * 0.45) - m(0.5), m(1.0), m(SLAB))
    windows = [solid.box(m(1.4), m(WIDTH) + 2, m(1.3)).translate(m(x), -1, m(z))
               for x in (1.2, 3.8, 6.4) for z in (0.9, STOREY + 0.9)]
    gable = [(0, 0), (m(WIDTH) + 2 * m(0.4), 0), (m(WIDTH) / 2 + m(0.4), m(ROOF_RISE))]
    # the gable is drawn upright (x across the house, y up), lifted into a prism, then stood along the house:
    # turning 90 degrees about x makes its y point up, and 90 about z lays its length along x
    roof_solid = solid.extrude(gable, m(LENGTH) + 2 * m(0.3)).rotate(90, 0, 0).rotate(0, 0, 90)
    inner = [(m(0.4) + m(WALL), 0), (m(WIDTH) + m(0.4) - m(WALL), 0), (m(WIDTH) / 2 + m(0.4), m(ROOF_RISE - 0.45))]
    roof_hollow = solid.extrude(inner, m(LENGTH) - 2 * m(WALL)).rotate(90, 0, 0).rotate(0, 0, 90)
    roof = (roof_solid.translate(-m(0.3), -m(0.4), m(2 * STOREY))
            - roof_hollow.translate(m(WALL), -m(0.4), m(2 * STOREY)))
    building = shell + floor + partition + roof - door
    for w in windows:
        building = building - w
    return building


building = house()
big = 1000
front_half = building & solid.box(big, m(WIDTH) / 2, big).translate(-big / 2, -1e-3, -big / 2)
back_half = building - solid.box(big, m(WIDTH) / 2, big).translate(-big / 2, -1e-3, -big / 2)
(front_half + back_half.translate(0, 20, 0)).save("house_section.3mf")
print("Saved house_section.3mf:", [round(n) for n in building.size], "mm, printable:", building.is_printable())

f.size(900, 380)
f.background("white")
f.image(solid.render(building, 450, 380, turn=-30, tilt=25, perspective=35, style="clay"), 0, 0)
f.image(solid.render(back_half, 450, 380, turn=0, tilt=12, style="clay", sun=(150, 45)), 450, 0)
f.fill("dimgray")
f.text_size(14)
f.text_align("left", "top")
f.text("the house", 10, 10)
f.text("cut through the middle, seen from the cut", 460, 10)
f.save("house_section.png")
f.show()
