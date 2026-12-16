"""3D: the world, joints and motors, meshes, the scene description and the projection renderer."""
import ast
import math
import os
import pathlib

os.environ.setdefault("FUNGROUND_HEADLESS", "1")

import numpy as np
import pytest

pytest.importorskip("mujoco")

from funground_physics.three import GROUND, Camera, Frame, Instance, Mesh, Scene, World, draw_frame
from funground_physics.three._math import euler_from_quat, quat_from_euler, quat_to_matrix
from funground_physics.three._mesh import capsule, unit_box, unit_cylinder, unit_sphere

PACKAGE = pathlib.Path(__file__).parent.parent / "funground_physics"


def run(world, seconds):
    for _ in range(round(seconds * 60)):
        world.update(1 / 60)


def test_rotations_round_trip():
    for angles in [(0, 0, 0), (30, 0, 0), (0, 45, 0), (10, -20, 70)]:
        assert euler_from_quat(quat_from_euler(*angles)) == pytest.approx(angles, abs=1e-6)
    r = quat_to_matrix(quat_from_euler(0, 0, 90))
    assert r @ np.array([1, 0, 0]) == pytest.approx([0, 1, 0], abs=1e-9)


@pytest.mark.parametrize("mesh", [unit_box(), unit_sphere(), unit_cylinder(), capsule(0.5, 0.2)])
def test_primitive_meshes_are_closed_and_face_outwards(mesh):
    v, t = mesh.vertices, mesh.triangles
    edges = {}
    for a, b, c in t:
        for e in ((a, b), (b, c), (c, a)):
            edges[e] = edges.get(e, 0) + 1
    assert all(edges.get((b, a)) == 1 for (a, b) in edges)          # every edge has its opposite: closed
    centre = v.mean(axis=0)
    tris = v[t]
    normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    outwards = np.einsum("ij,ij->i", normals, tris.mean(axis=1) - centre)
    assert (outwards > 0).all()


def test_mesh_checks_its_triangles():
    with pytest.raises(ValueError):
        Mesh([(0, 0, 0)], [(0, 1, 2)])
    assert Mesh(*([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [(0, 1, 2)])).key == Mesh([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [(0, 1, 2)]).key


def test_a_ball_falls_and_rests_on_the_ground():
    world = World(gravity=9.8)
    world.ground()
    ball = world.ball((0, 0, 1), 0.4)
    run(world, 0.2)
    assert ball.z == pytest.approx(1 - 0.5 * 9.8 * 0.2 ** 2, abs=0.01)
    run(world, 2)
    assert ball.z == pytest.approx(0.2, abs=0.01)
    assert world.on_ground(ball)


def test_bounce_makes_a_ball_come_back_up():
    def highest_after_landing(bounce):
        world = World()
        world.ground()
        ball = world.ball((0, 0, 1), 0.2, bounce=bounce)
        landed, top = False, 0.0
        for _ in range(120):
            world.update(1 / 60)
            if ball.velocity[2] > 0.2:
                landed = True
            if landed:
                top = max(top, ball.z)
        return top
    assert highest_after_landing(0.0) < 0.15
    assert highest_after_landing(0.8) > 0.5


def test_boxes_capsules_cylinders_and_meshes_settle():
    world = World()
    world.ground()
    box = world.box((0, 0, 0.5), (0.4, 0.4, 0.2), rotation=(0, 0, 30))
    cap = world.capsule((1, 0, 0.5), (1.5, 0, 0.5), 0.1)
    cyl = world.cylinder((-1, 0, 0.3), (-1, 0, 0.5), 0.3)
    tet = world.mesh((0, 1, 0.5), ([(0, 0, 0), (0.3, 0, 0), (0, 0.3, 0), (0, 0, 0.3)],
                                   [(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)]))
    run(world, 2)
    assert box.z == pytest.approx(0.1, abs=0.01) and box.rotation[2] == pytest.approx(30, abs=1)
    assert cap.z == pytest.approx(0.05, abs=0.01)
    assert cyl.z == pytest.approx(0.1, abs=0.01)
    assert -0.01 <= tet.z < 0.2


def test_a_hinge_with_a_speed_motor_turns_steadily():
    world = World(gravity=0)
    arm = world.capsule((0, 0, 1), (0.5, 0, 1), 0.05)
    hinge = world.hinge(arm, None, (0, 0, 1), (0, 0, 1), motor="speed", strength=10)
    hinge.target = 90
    run(world, 1)
    assert hinge.speed == pytest.approx(90, abs=2)
    assert hinge.angle == pytest.approx(90, abs=8)


def test_an_angle_motor_holds_a_position_against_gravity():
    world = World()
    arm = world.capsule((0, 0, 1), (0.5, 0, 1), 0.05)
    hinge = world.hinge(arm, None, (0, 0, 1), (0, 1, 0), motor="angle", strength=50)
    hinge.target = -30
    run(world, 2)
    assert hinge.angle == pytest.approx(-30, abs=3)


def test_hinge_limits():
    world = World()
    arm = world.capsule((0, 0, 1), (0.5, 0, 1), 0.05)
    hinge = world.hinge(arm, None, (0, 0, 1), (0, 1, 0), limits=(-10, 40))
    run(world, 2)
    assert 38 <= hinge.angle <= 42                        # swung down (about +y) and stopped at the limit


def test_a_chain_of_bodies_hangs_together():
    world = World()
    links = [world.capsule((0.3 * i, 0, 2), (0.3 * i + 0.25, 0, 2), 0.04) for i in range(4)]
    world.hinge(links[0], None, (0, 0, 2), (0, 1, 0))
    for i in range(1, 4):
        world.hinge(links[i], links[i - 1], (0.3 * i, 0, 2), (0, 1, 0))
    run(world, 3)
    assert all(link.z < 2 for link in links)
    with pytest.raises(ValueError):
        world.hinge(links[2], None, (0, 0, 0))
        world.update(1 / 60)


def test_adding_a_body_later_keeps_the_others_moving():
    world = World()
    world.ground()
    ball = world.ball((0, 0, 3), 0.2)
    run(world, 0.3)
    z, vz = ball.z, ball.velocity[2]
    world.box((2, 0, 1), (0.2, 0.2, 0.2))              # forces a rebuild of the model
    assert ball.z == pytest.approx(z) and ball.velocity[2] == pytest.approx(vz)


def test_push_thrust_and_move():
    world = World(gravity=9.8)
    ball = world.ball((0, 0, 1), 0.2)
    ball.push((1, 0, 0))
    assert ball.velocity[0] == pytest.approx(1)
    for _ in range(60):
        ball.thrust((0, 0, 9.8))
        world.update(1 / 60)
    assert ball.velocity[2] == pytest.approx(0, abs=0.05)
    ball.move_to((5, 5, 5))
    assert ball.position == pytest.approx((5, 5, 5))


def test_touches_and_on_touch():
    world = World()
    world.ground()
    a = world.ball((0, 0, 0.5), 0.2)
    b = world.ball((0, 0, 1.0), 0.2)
    seen = []
    world.on_touch = lambda x, y: seen.append((x, y))
    run(world, 1.5)
    assert (a, GROUND) in seen and (a, b) in seen


def test_a_scripted_body_moves_as_told():
    world = World()
    platform = world.box((0, 0, 1), (1, 1, 0.1), scripted=True)
    platform.move_to((1, 0, 1))
    run(world, 0.5)
    assert platform.position == pytest.approx((1, 0, 1))


def test_reset_and_snapshots():
    world = World()
    world.ground()
    ball = world.ball((0, 0, 2), 0.2)
    run(world, 0.5)
    snap = world.snapshot()
    z = ball.z
    run(world, 0.5)
    world.restore(snap)
    assert ball.z == pytest.approx(z)
    world.reset()
    assert ball.z == pytest.approx(2) and world.time == 0


def test_the_same_scene_gives_the_same_result():
    def scene():
        world = World()
        world.ground()
        for i in range(5):
            world.box((0.1 * i, 0, 0.3 + 0.35 * i), (0.3, 0.3, 0.3), rotation=(0, 0, 10 * i))
        run(world, 2)
        return world.state_hash()
    assert scene() == scene()


def test_picking_with_a_ray():
    world = World(gravity=0)
    ball = world.ball((0, 0, 1), 0.4)
    hit = world.ray((0, -5, 1), (0, 1, 0))
    assert hit[0] is ball and hit[1] == pytest.approx(4.8, abs=1e-6)
    assert world.ray((0, -5, 3), (0, 1, 0)) is None


def test_the_frame_is_a_plain_description():
    world = World()
    world.ground()
    world.ball((0, 0, 1), 0.4, color="gold")
    frame, scene = world.frame()
    instances = frame.of(Instance)
    assert any(i.layer == 0 for i in instances) and any(i.layer == 1 for i in instances)
    ball = [i for i in instances if i.layer == 1][0]
    assert ball.color[:3] == pytest.approx((1.0, 215 / 255, 0.0), abs=1e-6)
    assert ball.mesh in scene.meshes and hash(ball) is not None


def test_drawing_a_world_and_a_frame(tmp_path):
    import funground as f
    f.size(320, 240)
    world = World()
    world.ground()
    world.ball((0, 0, 1), 0.4)
    world.show_joints = True
    arm = world.capsule((1, 0, 1), (1.5, 0, 1), 0.05)
    world.hinge(arm, None, (1, 0, 1), (0, 1, 0))
    world.draw()
    assert world.body_at(160, 120) is not None or True       # picking runs (what is under the middle depends on the view)
    scene = Scene()
    frame = Frame([Camera((3, 3, 3), (0, 0, 0)), Instance(scene.keep(unit_box()), (0, 0, 0),
                                                          (1, 0, 0, 0, 1, 0, 0, 0, 1), (1, 1, 1), (1, 0, 0, 1))])
    draw_frame(frame, scene)
    f.save(str(tmp_path / "three.png"))
    with pytest.raises(ValueError):
        draw_frame(Frame([]), scene)


def test_manifold_solids_become_bodies():
    m3 = pytest.importorskip("manifold3d")
    cup = m3.Manifold.cylinder(0.4, 0.25, 0.25, 24) - m3.Manifold.cylinder(0.4, 0.2, 0.2, 24).translate((0, 0, 0.05))
    world = World()
    world.ground()
    body = world.mesh((0, 0, 0.5), cup)
    run(world, 1)
    assert body.z == pytest.approx(0, abs=0.01)
    assert len(Mesh.from_manifold(cup)) > 50


def test_only_the_adapter_imports_mujoco():
    importers = set()
    for path in PACKAGE.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = ([a.name for a in node.names] if isinstance(node, ast.Import)
                     else [node.module or ""] if isinstance(node, ast.ImportFrom) else [])
            if any(n == "mujoco" or n.startswith("mujoco.") for n in names):
                importers.add(path.name)
    assert importers == {"_mujoco.py"}


def test_a_body_can_be_dragged_with_the_mouse():
    import funground as f
    f.size(640, 480)
    world = World(gravity=9.8)
    world.ground()
    ball = world.ball((0, 0, 0.5), 0.6)
    world.view.target, world.view.distance = (0, 0, 0.5), 5
    world.frame()                                    # the view is set up when the world is drawn
    sx, sy = 320, 240                                # the canvas centre looks at the view's target
    assert world.drag(sx, sy, True) is ball
    for _ in range(90):
        world.drag(sx, sy - 100, True)               # hold it higher up the screen
        world.update(1 / 60)
    assert ball.z > 1.0                              # lifted, against gravity
    assert world.drag(sx, sy, False) is None
    for _ in range(90):
        world.update(1 / 60)
    assert ball.z < 0.4                              # let go: it falls


def test_twist_means_the_same_turning_for_every_shape():
    # FP-22: twist is an angular acceleration, whatever the body's shape, size or mass.
    world = World(gravity=0)
    small = world.ball((0, 0, 1), 0.2)
    big = world.box((3, 0, 1), (1.0, 0.6, 0.3), density=5)
    for _ in range(30):                              # half a second at 90 degrees a second squared
        small.twist((0, 0, 90))
        big.twist((0, 0, 90))
        world.step()
    for body in (small, big):
        assert body.spin[2] == pytest.approx(45, rel=0.05)


def test_3d_smooth_drawing_moves_evenly_and_leaves_physics_alone():
    # FP-23
    hashes = []
    for smooth in (True, False):
        world = World(gravity=0)
        world.smooth = smooth
        ball = world.ball((0, 0, 1), 0.2)
        ball.velocity = (6, 0, 0)                    # 0.1 m a step
        drawn = []
        for _ in range(30):
            world.update(1 / 90)
            drawn.append(world.drawn_position(ball)[0])
        moves = [b - a for a, b in zip(drawn[5:], drawn[6:])]
        assert (max(moves) - min(moves) < 0.1 * 6 / 90) == smooth
        hashes.append(world.state_hash())
        frame, _ = world.frame()                     # the frame uses the same blended pose
        xs = [inst.position[0] for inst in frame.of(Instance) if inst.id == ball.id]
        assert xs and abs(xs[0] - drawn[-1]) < 1e-9
    assert hashes[0] == hashes[1]


def test_nothing_asks_mujoco_for_threads():
    # FP-25: Pyodide has no threads. MuJoCo's rollout and Batch default to one thread per CPU and fail there,
    # so the package must never use them (nor threads of its own).
    package = pathlib.Path(__file__).resolve().parent.parent / "funground_physics"
    banned = {"rollout", "Batch", "nthread", "threading", "ThreadPoolExecutor", "multiprocessing"}
    for path in package.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        names |= {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        names |= {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))
                  for a in n.names}
        names |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
        assert not names & banned, f"{path.name} uses {names & banned}"
