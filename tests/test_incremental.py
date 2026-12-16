"""FP-61 (DD-004, ADR-0026): free bodies are added and removed by recompiling the kept spec, and that gives exactly
the same world as a full rebuild."""
import pytest

pytest.importorskip("mujoco")
from funground_physics.three import World  # noqa: E402


def scene(incremental: bool):
    world = World()
    world._incremental = incremental
    world.ground()
    bodies = [world.ball((i * 0.5 - 1, 0, 0.5 + 0.3 * i), 0.3, bounce=0.3) if i % 2 else
              world.box((i * 0.5 - 1, 0.3, 0.6 + 0.3 * i), (0.3, 0.25, 0.2), rotation=(10 * i, 0, 0))
              for i in range(6)]
    return world, bodies


def run(world, steps):
    for _ in range(steps):
        world.step()


def test_incremental_and_full_rebuilds_agree():
    fast, fast_bodies = scene(True)
    slow, slow_bodies = scene(False)
    run(fast, 40)
    run(slow, 40)
    assert fast.state_hash() == slow.state_hash()
    before = fast._builds["full"]
    for world, bodies in ((fast, fast_bodies), (slow, slow_bodies)):
        for k in range(3):
            bodies.append(world.ball((0.2 * k, -0.4, 2 + 0.4 * k), 0.25))
        world.capsule((0, 0.5, 2.5), (0.3, 0.5, 2.5), 0.2)
    run(fast, 25)
    run(slow, 25)
    assert fast.state_hash() == slow.state_hash()
    for world, bodies in ((fast, fast_bodies), (slow, slow_bodies)):
        bodies[1].remove()                    # an old body
        bodies[-1].remove()                   # a new one
        world.box((-0.5, -0.5, 1.5), (0.3, 0.3, 0.3), fixed=True)
    run(fast, 60)
    run(slow, 60)
    assert fast.state_hash() == slow.state_hash()
    assert fast._builds["full"] == before            # the adds and removes were all incremental
    assert fast._builds["incremental"] >= 2
    assert slow._builds["incremental"] == 0


def test_bodies_keep_moving_through_an_add():
    world, bodies = scene(True)
    run(world, 20)
    falling = bodies[-1]
    position, velocity = falling.position, falling.velocity
    world.ball((3, 3, 1), 0.3)
    assert falling.position == pytest.approx(position, abs=1e-12)
    assert falling.velocity == pytest.approx(velocity, abs=1e-12)
    assert world._builds["incremental"] == 1


def test_a_joint_forces_a_full_rebuild():
    world, bodies = scene(True)
    run(world, 5)
    full = world._builds["full"]
    world.hinge(bodies[0], None, (bodies[0].x, bodies[0].y, bodies[0].z), (0, 1, 0))
    run(world, 1)
    assert world._builds["full"] == full + 1
    bodies[2].add_ball((0.2, 0, 0), 0.1)            # a new part on an existing body
    run(world, 1)
    assert world._builds["full"] == full + 2


def test_removing_a_jointed_body_rebuilds_fully_and_works():
    world = World()
    world.ground()
    arm = world.box((0, 0, 1), (0.6, 0.1, 0.1))
    world.hinge(arm, None, (-0.3, 0, 1), (0, 1, 0), motor="speed", strength=5)
    ball = world.ball((1, 0, 1), 0.3)
    run(world, 10)
    full = world._builds["full"]
    arm.remove()
    run(world, 10)
    assert world._builds["full"] == full + 1
    assert ball.z < 1


def test_scripted_and_motor_joints_survive_an_incremental_add():
    world = World()
    world.ground()
    paddle = world.box((0, 0, 0.5), (0.5, 0.5, 0.1), scripted=True)
    arm = world.box((2, 0, 1), (0.6, 0.1, 0.1))
    elbow = world.hinge(arm, None, (1.7, 0, 1), (0, 1, 0), motor="speed", strength=50)
    elbow.target = 90
    run(world, 30)
    paddle.move_to((0.5, 0.2, 0.7))
    run(world, 2)
    speed = elbow.speed
    world.ball((-2, 0, 1), 0.3)
    run(world, 1)
    assert world._builds["incremental"] == 1
    assert paddle.position == pytest.approx((0.5, 0.2, 0.7), abs=1e-9)
    assert elbow.speed == pytest.approx(speed, rel=0.05)
