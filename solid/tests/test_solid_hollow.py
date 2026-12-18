"""Hollow: a shell with walls of a given thickness, closed or open on one face (FS-S-034, card SOL-7 split 1)."""
from __future__ import annotations

import pytest

import funground_solid as solid
from funground.core_contracts.honest import untraced
from funground_solid import _engine

WALL = 2
MOST = 1.02            # at most 2% thicker than asked: a 16-sided ball made big enough to hold a true one


def test_a_closed_shell_keeps_its_outside_and_takes_its_inside():
    box = solid.box(40, 30, 20)
    shell = box.hollow(WALL)
    assert _engine.bounds(shell) == pytest.approx(_engine.bounds(box))
    inside = box.volume - shell.volume
    assert (40 - 2 * WALL * MOST) * (30 - 2 * WALL * MOST) * (20 - 2 * WALL * MOST) <= inside
    assert inside <= (40 - 2 * WALL) * (30 - 2 * WALL) * (20 - 2 * WALL)
    assert shell.is_printable()


def test_no_wall_is_thinner_than_asked():
    """Probe just inside the asked wall from each face: all plastic, never air."""
    shell = solid.box(40, 30, 20).hollow(WALL)
    just_inside = WALL * 0.98
    for probe in (solid.box(1, 1, 1).translate(20, 15, just_inside - 1),      # the floor
                  solid.box(1, 1, 1).translate(20, 15, 20 - just_inside),      # the lid
                  solid.box(1, 1, 1).translate(just_inside - 1, 15, 10),       # a side
                  solid.box(1, 1, 1).translate(40 - just_inside, 15, 10)):
        assert (shell & probe).volume == pytest.approx(probe.volume, rel=1e-6)


def test_open_at_the_top_keeps_the_height_and_the_rim():
    box = solid.box(40, 30, 20)
    cup = box.hollow(WALL, open="top")
    assert _engine.bounds(cup) == pytest.approx(_engine.bounds(box))
    rim = solid.box(40, 30, 0.5).translate(0, 0, 19.5)                           # the top 0.5 mm: only the walls
    ring = (40 * 30 - (40 - 2 * WALL) * (30 - 2 * WALL)) * 0.5
    assert (cup & rim).volume == pytest.approx(ring, rel=0.03)
    floor = solid.box(40, 30, WALL * 0.98)
    assert (cup & floor).volume == pytest.approx(floor.volume, rel=1e-6)    # a floor all the way across


def test_open_at_the_bottom_leaves_the_lid():
    shell = solid.box(40, 30, 20).hollow(WALL, open="bottom")
    ring = (40 * 30 - (40 - 2 * WALL) * (30 - 2 * WALL)) * 0.5
    assert (shell & solid.box(40, 30, 0.5)).volume == pytest.approx(ring, rel=0.03)    # the bottom is only walls
    lid = solid.box(40, 30, WALL * 0.98).translate(0, 0, 20 - WALL * 0.98)
    assert (shell & lid).volume == pytest.approx(lid.volume, rel=1e-6)


def test_a_twisted_shape_hollows_and_prints():
    block = solid.extrude([(0, 0), (30, 0), (30, 20), (0, 20)], 40, twist=60)
    pot = block.hollow(1.5, open="top")
    assert pot.is_printable() and 0 < pot.volume < 0.4 * block.volume


def test_the_mesh_says_how_thick_the_walls_are():
    lines = solid.mesh_resource(solid.box(40, 30, 20).hollow(WALL)).approximations
    (hollow,) = [line for line in lines if line.text.startswith("hollow:")]
    assert "2 to 2.04 mm thick" in hollow.text and untraced(hollow) == []


def test_a_wall_too_thick_for_the_solid_says_so():
    with pytest.raises(ValueError, match="nowhere more than twice 2 mm thick"):
        solid.box(3, 30, 30).hollow(2).volume


@pytest.mark.parametrize("wall", [0, -1])
def test_wall_must_be_more_than_0(wall):
    with pytest.raises(ValueError, match="wall must be more than 0"):
        solid.box(10, 10, 10).hollow(wall)


def test_open_is_top_bottom_or_none():
    with pytest.raises(ValueError, match='"top" or "bottom"'):
        solid.box(10, 10, 10).hollow(1, open="side")
