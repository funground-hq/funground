"""The 2D world: units, time, reset, events, and the provider boundary."""
import ast
import os
import pathlib

os.environ.setdefault("FUNGROUND_HEADLESS", "1")

import pytest

from funground_physics import World

PACKAGE = pathlib.Path(__file__).parent.parent / "funground_physics"


def falling_scene():
    world = World(gravity=9.8, scale=50)
    world.box(300, 390, 600, 20, fixed=True)
    balls = [world.ball(100 + i * 60, 50, 30, bounce=0.5) for i in range(6)]
    return world, balls


def test_a_ball_falls_as_gravity_says():
    world = World(gravity=10, scale=50)
    ball = world.ball(0, 0, 20)
    for _ in range(30):                             # 30 frames of 1/60 s
        world.update(1 / 60)
    fallen_m = ball.y / 50
    assert fallen_m == pytest.approx(0.5 * 10 * 0.5 ** 2, rel=0.05)   # y grows downwards
    assert ball.velocity[1] == pytest.approx(10 * 0.5 * 50, rel=0.02)


def test_positions_and_angles_round_trip_in_funground_units():
    world = World(gravity=0)
    box = world.box(120, 80, 40, 20, angle=30)
    assert (box.x, box.y, box.angle) == pytest.approx((120, 80, 30), abs=1e-4)
    box.move_to(10, 20, angle=-45)
    assert (box.x, box.y, box.angle) == pytest.approx((10, 20, -45), abs=1e-4)


def test_update_takes_fixed_steps_whatever_the_frame_time():
    world = World(gravity=9.8)
    assert world.update(1 / 120) == 0               # half a step waits for the next frame
    assert world.update(1 / 120) == 1
    assert world.update(1 / 20) == 3
    assert world.time == pytest.approx(4 / 60)


def test_a_long_pause_is_not_caught_up_all_at_once():
    world = World()
    assert world.update(10) == 8


def test_paused_world_does_not_move_but_steps_by_hand():
    world, balls = falling_scene()
    world.running = False
    world.update(1)
    assert world.time == 0 and balls[0].y == pytest.approx(50)
    world.step()
    assert world.time == pytest.approx(1 / 60) and balls[0].y > 50


def test_speed_scales_time():
    world = World()
    world.speed = 0.5
    for _ in range(60):
        world.update(1 / 60)
    assert world.time == pytest.approx(0.5, abs=1 / 60)


def test_reset_puts_everything_back():
    world, balls = falling_scene()
    start = [c for b in balls for c in (b.x, b.y)]
    for _ in range(120):
        world.step()
    world.reset()
    assert [c for b in balls for c in (b.x, b.y)] == pytest.approx(start)
    assert all(b.velocity == pytest.approx((0, 0)) for b in balls)
    assert world.time == 0


def test_the_same_scene_gives_the_same_result():
    hashes = []
    for _ in range(2):
        world, _balls = falling_scene()
        for _ in range(180):
            world.step()
        hashes.append(world.state_hash())
    assert hashes[0] == hashes[1]


def test_touches_report_the_bodies_that_met():
    world = World(gravity=9.8)
    floor = world.box(0, 100, 400, 20, fixed=True)
    ball = world.ball(0, 50, 20)
    met = []
    for _ in range(120):
        world.update(1 / 60)
        met += world.touches()
    assert any({a, b} == {floor, ball} for a, b in met)


def test_body_at_finds_the_body_under_a_point():
    world = World(gravity=0)
    ball = world.ball(100, 100, 40)
    assert world.body_at(105, 95) is ball
    assert world.body_at(200, 200) is None


def test_push_changes_speed_by_pixels_per_second():
    world = World(gravity=0)
    ball = world.ball(0, 0, 30, density=3)
    ball.push(100, -50)
    assert ball.velocity == pytest.approx((100, -50), rel=1e-4)


def test_remove_takes_a_body_out():
    world, balls = falling_scene()
    balls[0].remove()
    assert balls[0] not in world.bodies and len(world.bodies) == 6


def test_bad_sizes_are_refused():
    world = World()
    with pytest.raises(ValueError):
        world.ball(0, 0, 0)
    with pytest.raises(ValueError):
        world.box(0, 0, 10, -1)
    with pytest.raises(ValueError):
        World(scale=0)


def test_draw_is_ordinary_funground_drawing(tmp_path):
    import funground as f
    f.size(600, 400)
    world, _balls = falling_scene()
    marker = []
    _balls[0].look = lambda body: marker.append(body) or f.rect(-5, -5, 10, 10)
    world.draw()
    f.save(str(tmp_path / "scene.png"))
    assert marker == [_balls[0]]
    assert (tmp_path / "scene.png").stat().st_size > 0


def test_only_the_adapter_imports_box2d():
    """The provider boundary: box2d is imported by _box2d.py and nowhere else."""
    importers = set()
    for path in PACKAGE.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = ([a.name for a in node.names] if isinstance(node, ast.Import)
                     else [node.module or ""] if isinstance(node, ast.ImportFrom) else [])
            if any(n == "box2d" or n.startswith("box2d.") for n in names):
                importers.add(path.name)
    assert importers == {"_box2d.py"}


def test_many_worlds_one_after_another():
    import gc
    from funground_physics.learn import Balance, run_episode
    gc.disable()                      # as when the cycle collector has not run (Pyodide runs it less often)
    try:
        env = Balance()
        for seed in range(200):       # more than Box2D's 128 worlds at once
            run_episode(env, lambda o: 1, seed=seed)
        for _ in range(200):          # made and dropped, never closed: the engine collects and retries
            world = World()
            world.ball(10, 10, 10)    # a body refers back to its world: only the cycle collector frees them
        assert not world.closed
    finally:
        gc.enable()


def test_too_many_live_worlds_is_a_clear_error():
    import pytest
    kept = []
    with pytest.raises(RuntimeError, match="128 worlds"):
        for _ in range(200):
            kept.append(World())
    for world in kept:
        world.close()
    assert World().closed is False


def test_thrust_given_before_a_hand_step_acts_for_that_step_only():
    # FP-22: thrust and twist did not clear after world.step(), so a loop of thrust + step piled them up.
    world = World(gravity=0)
    body = world.ball(100, 100, 20)
    for _ in range(30):
        body.thrust(60, 0)            # 60 px/s^2 for half a second: 30 px/s
        world.step()
    assert abs(body.velocity[0] - 30) < 1.5


def _steady_world(smooth):
    world = World(gravity=0)
    world.smooth = smooth
    body = world.ball(100, 100, 20)
    body.velocity = (600, 0)                 # 10 px a step at 60 steps a second
    return world, body


def test_smooth_drawing_moves_evenly_on_a_90_hz_screen():
    # FP-23: frames of 1/90 s take 0 or 1 steps; the drawn position should still advance evenly.
    for smooth in (True, False):
        world, body = _steady_world(smooth)
        drawn = []
        for _ in range(30):
            world.update(1 / 90)
            drawn.append(world.drawn_position(body)[0])
        moves = [b - a for a, b in zip(drawn[5:], drawn[6:])]
        even = max(moves) - min(moves) < 0.1 * (600 / 90)
        assert even == smooth                # smooth: even; not smooth: judders between 0 and 10 px


def test_smooth_drawing_never_changes_the_physics():
    hashes = []
    for smooth in (True, False):
        world, body = _steady_world(smooth)
        world.ball(300, 100, 30)
        for _ in range(50):
            world.update(1 / 90)
        hashes.append(world.state_hash())
    assert hashes[0] == hashes[1]


def test_a_body_moved_by_code_is_drawn_at_its_new_place_at_once():
    world, body = _steady_world(True)
    for _ in range(5):
        world.update(1 / 90)
    body.move_to(400, 300)
    x, y, _ = world.drawn_position(body)
    assert (round(x), round(y)) == (400, 300)
