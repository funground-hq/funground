"""FP-31 and ADR-0024: the 3D IR as wire messages, and the 3D core without FunGround."""
import json
import subprocess
import sys

import numpy as np
import pytest

pytest.importorskip("mujoco")

from funground_physics.three import Instance, Shadow, WireSender, World, from_wire, to_wire  # noqa: E402


def falling_world(bodies=20):
    world = World()
    world.ground(size=6, tiles=12)
    for i in range(bodies):
        x, y = (i % 5) - 2, (i // 5) - 2
        if i % 2:
            world.ball((x, y, 1 + i * 0.1), 0.4, color="tomato")
        else:
            world.box((x, y, 1 + i * 0.1), (0.3, 0.3, 0.3), color="steelblue")
    for _ in range(20):
        world.update(1 / 60)
    return world


def test_wire_sends_each_mesh_once():
    world = falling_world(6)
    sender = WireSender()
    first = sender.messages(world)
    world.update(1 / 60)
    second = sender.messages(world)
    meshes_first = [m for m in first if m["type"] == "mesh"]
    assert len(meshes_first) == len({m["key"] for m in meshes_first}) >= 3       # floor tiles, sphere, box
    assert [m["type"] for m in second] == ["frame"]                              # nothing resent
    assert second[0]["n"] == 1


def test_wire_round_trips_a_frame():
    world = falling_world(6)
    frame, scene = world.frame()
    messages = json.loads(json.dumps(to_wire(frame, scene, set(), n=3, time=world.time)))   # through real JSON
    meshes = {}
    back = from_wire(messages, meshes)
    for kind in (Instance, Shadow):
        a, b = frame.of(kind), back.of(kind)
        assert len(a) == len(b)
        for x, y in zip(a, b):
            for field in x.__slots__:
                xv, yv = getattr(x, field), getattr(y, field)
                if isinstance(xv, (tuple, float)):
                    assert np.allclose(xv, yv, rtol=1e-6, atol=1e-6)              # float32 on the wire
                else:
                    assert xv == yv
    for key, mesh in meshes.items():
        assert np.allclose(mesh.vertices, scene.meshes[key].vertices, atol=1e-6)
        assert (mesh.triangles == scene.meshes[key].triangles).all()


def test_wire_frame_is_small():
    world = falling_world(20)
    sender = WireSender()
    sender.messages(world)                     # the first frame carries the meshes
    world.update(1 / 60)
    frame_bytes = len(json.dumps(sender.messages(world)[0]))
    assert frame_bytes < 4096, frame_bytes


def test_a_newer_wire_version_is_refused():
    with pytest.raises(ValueError):
        from_wire([{"v": 99, "type": "frame"}], {})


def test_physics_and_learning_run_without_funground():
    # ADR-0024: hide FunGround, then use 2D, learning and 3D: build, step, train, colour and serialise.
    code = """
import sys
sys.modules["funground"] = None                       # import funground now raises ImportError
from funground_physics import World as World2D
from funground_physics.learn import Balance, cross_entropy
w2 = World2D()
w2.walls(600, 400)
b2 = w2.ball(300, 50, 30)
for _ in range(60):
    w2.update(1 / 60)
assert b2.y > 100
cross_entropy(Balance(), generations=1, population=4)
from funground_physics.three import World, WireSender
world = World()
world.ground()
ball = world.ball((0, 0, 1), 0.5, color="light blue")
world.box((1, 0, 1), (0.3, 0.3, 0.3), color=(255, 99, 71))
for _ in range(60):
    world.update(1 / 60)
assert ball.z < 0.3
assert ball.color[:3] == (173 / 255, 216 / 255, 230 / 255)
messages = WireSender().messages(world)
try:
    world.update()
except TypeError as e:
    assert "seconds" in str(e)
else:
    raise AssertionError("update() without seconds should explain itself")
print("ok", len(messages))
"""
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stderr[-1500:]
    assert result.stdout.startswith("ok")


def test_the_colour_fallback_matches_funground():
    f = pytest.importorskip("funground")
    from funground_physics.three._colornames import NAMED_COLORS
    from funground_physics.three._colors import parse
    for name in NAMED_COLORS:
        c = f.color(name)
        assert parse(name) == (c.r / 255, c.g / 255, c.b / 255, c.a / 255), name
    for value in ((255, 99, 71), (10, 20), (1, 2, 3, 4), "#AABBCC80", "0xff6347", "Light Blue", f.hsb(200, 60, 90)):
        c = f.color(*value) if isinstance(value, tuple) else f.color(value)
        assert parse(value) == (c.r / 255, c.g / 255, c.b / 255, c.a / 255), value


def test_3d_loads_without_box2d():
    # A 3D-only page (the browser demo) should not have to download Box2D and cffi.
    code = ("import sys; sys.modules['box2d'] = None\n"
            "from funground_physics import three\n"
            "w = three.World(); w.ground(); w.ball((0, 0, 1), 0.5); w.update(1 / 60)\n"
            "assert three.WireSender().messages(w)\n"
            "import funground_physics\n"
            "try:\n    funground_physics.World\nexcept ImportError:\n    print('ok')\n")
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    assert result.stdout.strip().endswith("ok"), result.stderr


def _assorted_worlds():
    plain = World()
    plain.ball((0, 0, 1), 0.4)
    yield "no ground", plain

    rich = World()
    rich.ground(size=6)
    a = rich.box((0, 0, 1), (0.5, 0.4, 0.3), color="steelblue")
    b = rich.ball((1, 0, 1.5), 0.3, color="tomato")
    rich.capsule((-1, 0, 1), (-0.5, 0, 1.2), 0.2)
    rich.cylinder((0, 1, 0.5), (0, 1, 1), 0.3, fixed=True)
    rich.hinge(b, a, (0.5, 0, 1.2), (0, 1, 0))
    rich.show_joints = True
    hidden = rich.ball((2, 2, 1), 0.3)
    hidden.visible = False
    a.outline = True
    yield "joints, fixed, hidden, outline", rich

    dark = World()
    dark.ground()
    dark.shadows = False
    dark.box((0, 0, 1), (0.3, 0.3, 0.3))
    dark.background = "midnightblue"
    yield "no shadows, a background", dark


def test_the_fast_path_sends_the_same_messages():
    # FP-63: WireSender builds the messages from arrays; they must equal to_wire() of the IR, byte for byte.
    for name, world in _assorted_worlds():
        sender, slow_sent = WireSender(), set()
        for k in range(12):
            world.update(1 / 60 * (0.5 if k % 3 else 1.5))       # uneven frames: blended poses (ADR-0021)
            frame, scene = world.frame()
            background = None if world.background is None else from_wire_background(world)
            slow = to_wire(frame, scene, slow_sent, n=sender.n, time=world.time, background=background)
            fast = sender.messages(world)
            assert json.dumps(fast) == json.dumps(slow), name


def from_wire_background(world):
    from funground_physics.three._wire import _background
    return _background(world.background)


def test_the_frame_is_unchanged_by_the_fast_path():
    # frame() is now made from the same arrays: every op as before, shadows right after their instance.
    world = World()
    world.ground()
    ball = world.ball((0, 0, 1), 0.4)
    world.box((1, 0, 0.5), (0.4, 0.4, 0.4), fixed=True)
    world.update(1 / 60)
    kinds = [type(op).__name__ for op in world.frame()[0].ops]
    assert kinds[:4] == ["Camera", "Light", "Instance", "Instance"]           # camera, light, the floor's tiles
    assert kinds[4:6] == ["Instance", "Shadow"]                                # the ball and its shadow
    assert kinds[6:] == ["Instance"]                                           # the fixed box: no shadow
    inst = [i for i in world.frame()[0].of(Instance) if i.id == ball.id][0]
    assert inst.position == pytest.approx(world.drawn_position(ball), abs=1e-9)   # blended (ADR-0021)
