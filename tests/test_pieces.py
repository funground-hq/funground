"""FP-40 (DD-003, ADR-0025): dented solids collide as they look, through convex pieces."""
import subprocess
import sys

import numpy as np
import pytest

pytest.importorskip("mujoco")
from funground_physics.three import GROUND, Instance, Mesh, World, convex_pieces  # noqa: E402
from funground_physics.three._pieces import box_pieces  # noqa: E402

OUT, IN, HEIGHT, FLOOR = 0.25, 0.2, 0.4, 0.05     # a square cup: outer and inner half-widths, height, floor


def square_cup(a=OUT, b=IN, h=HEIGHT, f=FLOOR) -> Mesh:
    """A closed square cup made by hand, so these tests need no Manifold."""
    square = [(-1, -1), (1, -1), (1, 1), (-1, 1)]       # counter-clockwise seen from above
    rings = [[(a * x, a * y, 0) for x, y in square], [(a * x, a * y, h) for x, y in square],
             [(b * x, b * y, h) for x, y in square], [(b * x, b * y, f) for x, y in square]]
    vertices = [v for ring in rings for v in ring]
    ob, ot, it, fl = (list(range(4 * k, 4 * k + 4)) for k in range(4))
    quads = [ob[::-1]]                                   # bottom, facing down
    for i in range(4):
        j = (i + 1) % 4
        quads += [[ob[i], ob[j], ot[j], ot[i]],          # outside wall
                  [ot[i], ot[j], it[j], it[i]],          # rim
                  [it[i], it[j], fl[j], fl[i]]]          # inside wall, facing in
    quads.append(fl)                                     # the inside floor, facing up
    triangles = [t for a_, b_, c, d in quads for t in ((a_, b_, c), (a_, c, d))]
    return Mesh(vertices, triangles)


def inside_square_cup(p) -> bool:
    x, y, z = p
    in_outer = abs(x) <= OUT and abs(y) <= OUT and 0 <= z <= HEIGHT
    in_hollow = abs(x) < IN and abs(y) < IN and z > FLOOR
    return in_outer and not in_hollow


def run(world, seconds):
    for _ in range(round(seconds * 60)):
        world.update(1 / 60)


def test_pieces_cover_the_solid():
    pieces = box_pieces(square_cup())
    volume = sum(float(np.prod(size)) for _, size in pieces)
    solid = (2 * OUT) ** 2 * HEIGHT - (2 * IN) ** 2 * (HEIGHT - FLOOR)
    assert volume == pytest.approx(solid, rel=0.15)
    assert all(inside_square_cup(centre) for centre, _ in pieces)
    assert 1 < len(pieces) <= 64


def test_pieces_are_deterministic_and_respect_the_limit():
    a, b = box_pieces(square_cup()), box_pieces(square_cup())
    assert [(tuple(c), tuple(s)) for c, s in a] == [(tuple(c), tuple(s)) for c, s in b]
    assert len(box_pieces(square_cup(), most=6)) <= 6


def drop_ball_into(collide):
    world = World()
    world.ground()
    world.mesh((0, 0, 0), square_cup(), collide=collide, fixed=True, color="steelblue")
    ball = world.ball((0, 0, 0.8), 0.15, color="tomato")
    run(world, 2)
    return ball


def test_ball_stays_in_a_cup():
    inside = drop_ball_into("pieces")
    assert inside.z < HEIGHT                                   # it fell in, below the rim
    assert abs(inside.x) < IN and abs(inside.y) < IN
    assert inside.z == pytest.approx(FLOOR + 0.075, abs=0.03)  # resting on the floor of the cup
    on_top = drop_ball_into("hull")                            # the default, unchanged: the cup is "full"
    assert on_top.z > HEIGHT


def test_the_cup_is_drawn_whole_and_its_pieces_are_hidden():
    world = World()
    cup = world.mesh((0, 0, 0.5), square_cup(), collide="pieces")
    frame, scene = world.frame()
    mine = [i for i in frame.of(Instance) if i.id == cup.id]
    assert len(mine) == 1
    assert len(scene.meshes[mine[0].mesh]) == len(square_cup())      # the real shape, not a piece
    assert cup.mass == pytest.approx(1000 * ((2 * OUT) ** 2 * HEIGHT - (2 * IN) ** 2 * (HEIGHT - FLOOR)), rel=0.15)


def test_a_free_cup_falls_and_lands_on_its_pieces():
    world = World()
    world.ground()
    cup = world.mesh((0, 0, 0.5), square_cup(), collide="pieces")
    run(world, 1.5)
    assert cup.z == pytest.approx(0, abs=0.02)
    assert GROUND in cup.touching()


def test_my_own_pieces():
    # The cup as five convex pieces given by hand: the floor and four walls.
    def box(lo, hi):
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        corners = np.array([[x, y, z] for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])])
        return Mesh(corners, [(0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 4), (1, 5, 4),
                              (2, 6, 3), (3, 6, 7), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5)])
    pieces = [box((-OUT, -OUT, 0), (OUT, OUT, FLOOR)),
              box((-OUT, -OUT, FLOOR), (-IN, OUT, HEIGHT)), box((IN, -OUT, FLOOR), (OUT, OUT, HEIGHT)),
              box((-IN, -OUT, FLOOR), (IN, -IN, HEIGHT)), box((-IN, IN, FLOOR), (IN, OUT, HEIGHT))]
    ball = drop_ball_into(pieces)
    assert ball.z < HEIGHT and abs(ball.x) < IN


def test_convex_pieces_gives_meshes():
    pieces = convex_pieces(square_cup())
    assert pieces and all(isinstance(p, Mesh) and len(p) == 12 for p in pieces)
    with pytest.raises(ValueError):
        convex_pieces(square_cup(), method="magic")


def test_coacd_on_request():
    pytest.importorskip("coacd")
    pieces = convex_pieces(square_cup(), method="coacd")
    assert len(pieces) >= 2


def test_a_round_manifold_cup_holds_a_ball():
    m3 = pytest.importorskip("manifold3d")
    cup = m3.Manifold.cylinder(0.4, 0.25, 0.25, 32) - m3.Manifold.cylinder(0.4, 0.2, 0.2, 32).translate((0, 0, 0.05))
    world = World()
    world.ground()
    world.mesh((0, 0, 0), cup, collide="pieces", fixed=True)
    ball = world.ball((0.02, 0, 0.8), 0.15)
    run(world, 2)
    assert ball.z < 0.4 and np.hypot(ball.x, ball.y) < 0.2


def test_pieces_need_only_numpy():
    code = ("import sys\n"
            "for name in ('manifold3d', 'coacd', 'scipy', 'trimesh', 'funground'):\n    sys.modules[name] = None\n"
            "from funground_physics.three._pieces import box_pieces\n"
            "from funground_physics.three import Mesh\n"
            "print(len(box_pieces(Mesh([(0,0,0),(1,0,0),(0,1,0),(0,0,1)], [(0,2,1),(0,1,3),(0,3,2),(1,2,3)]))))\n")
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    assert result.returncode == 0 and int(result.stdout.split()[-1]) >= 1, result.stderr
