"""Joints, shapes, forces, layers, sensors, rays and the mouse, in funground's units."""
import os

os.environ.setdefault("FUNGROUND_HEADLESS", "1")

import pytest

from funground_physics import Hinge, World


def run(world, seconds):
    for _ in range(round(seconds * 60)):
        world.update(1 / 60)


def test_a_hinge_motor_turns_clockwise_for_a_positive_speed():
    world = World(gravity=0)
    wheel = world.box(100, 100, 60, 10)
    hinge = world.hinge(wheel, None, 100, 100, motor_speed=90, strength=100)
    assert isinstance(hinge, Hinge)
    run(world, 1)
    assert wheel.angle == pytest.approx(90, abs=3)
    assert hinge.angle == pytest.approx(90, abs=3)
    assert hinge.speed == pytest.approx(90, abs=2)
    assert hinge.motor_speed == pytest.approx(90)
    hinge.motor_speed = None
    assert hinge.motor_speed is None


def test_hinge_limits_stop_the_swing():
    world = World(gravity=9.8)
    arm = world.box(150, 100, 100, 10)                 # pinned at its left end, so it swings down
    hinge = world.hinge(arm, None, 100, 100, limits=(0, 30))
    run(world, 2)
    assert 25 <= arm.angle <= 31
    assert hinge.limits == pytest.approx((0, 30))


def test_a_pendulum_swings_about_its_pin():
    world = World(gravity=9.8)
    bob = world.ball(200, 100, 20)
    world.rod(bob, None, 200, 100, 100, 100)
    run(world, 0.6)
    assert bob.y > 100                                 # it has swung down
    assert ((bob.x - 100) ** 2 + (bob.y - 100) ** 2) ** 0.5 == pytest.approx(100, abs=1)


def test_a_spring_bounces_about_its_rest_length():
    world = World(gravity=0)
    weight = world.ball(200, 100, 20)
    spring = world.spring(weight, None, 200, 100, 100, 100, stiffness=2, damping=0, length=60)
    lengths = []
    for _ in range(90):
        world.update(1 / 60)
        lengths.append(spring.length)
    assert min(lengths) < 40 and max(lengths) > 90     # overshoots both ways
    assert spring.rest_length == pytest.approx(60)


def test_a_rope_only_stops_the_ends_moving_apart():
    world = World(gravity=9.8)
    bob = world.ball(100, 150, 20)
    rope = world.rope(bob, None, 100, 150, 100, 100, length=80)
    run(world, 1)
    assert bob.y == pytest.approx(180, abs=2)          # hangs at the rope's full length
    assert rope.kind == "rope"


def test_a_slider_keeps_to_its_track():
    world = World(gravity=9.8)
    block = world.box(100, 100, 30, 30)
    slider = world.slider(block, None, 100, 100, direction=0, motor_speed=60, strength=1000, limits=(-50, 50))
    run(world, 0.5)
    assert block.y == pytest.approx(100, abs=0.5) and block.angle == pytest.approx(0, abs=0.5)
    assert slider.position == pytest.approx(30, abs=2)
    run(world, 1)
    assert slider.position == pytest.approx(50, abs=1)


def test_a_car_with_driven_wheels_moves_right():
    world = World(gravity=9.8)
    world.line(0, 300, 2000, 300)
    body = world.box(200, 250, 120, 20)
    wheels = [world.ball(x, 275, 40, friction=0.9) for x in (160, 240)]
    for w in wheels:
        world.wheel(body, w, motor_speed=360, strength=40)
    run(world, 2)
    assert body.x > 300


def test_a_weld_moves_two_bodies_as_one():
    world = World(gravity=9.8)
    a = world.box(100, 100, 40, 40)
    b = world.box(140, 100, 40, 40)
    world.weld(b, a, 120, 100)
    world.line(0, 300, 400, 300)
    run(world, 2)
    assert b.x - a.x == pytest.approx(40, abs=1) and b.y == pytest.approx(a.y, abs=1)


def test_removing_a_body_removes_its_joints():
    world = World()
    a = world.ball(0, 0, 20)
    joint = world.hinge(a, None, 0, 0)
    a.remove()
    assert joint.removed and world.joints == [] and a.removed


def test_thrust_holds_a_body_against_gravity_whatever_its_mass():
    world = World(gravity=10, scale=50)
    light = world.ball(100, 100, 20, density=0.5)
    heavy = world.ball(200, 100, 20, density=8)
    for _ in range(60):
        light.thrust(0, -500)                          # 10 m/s² upwards = 500 px/s²
        heavy.thrust(0, -500)
        world.update(1 / 60)
    assert light.y == pytest.approx(100, abs=0.5) and heavy.y == pytest.approx(100, abs=0.5)
    world.update(1 / 60)                               # no thrust this frame: it falls again
    assert light.velocity[1] > 0


def test_twist_spins_a_body_up():
    world = World(gravity=0)
    wheel = world.ball(0, 0, 40)
    for _ in range(60):
        wheel.twist(180)
        world.update(1 / 60)
    assert wheel.spin == pytest.approx(180, rel=0.02)


def test_gravity_can_be_changed_and_read_back():
    world = World(gravity=9.8)
    assert world.gravity == pytest.approx((0, 9.8))
    ball = world.ball(0, 0, 20)
    run(world, 0.5)
    world.gravity = -9.8                               # upwards
    v_before = ball.velocity[1]
    run(world, 0.5)
    assert ball.velocity[1] < v_before
    world.gravity = (3, 0)
    assert world.gravity == pytest.approx((3, 0))


def test_material_and_body_settings():
    world = World()
    ball = world.ball(0, 0, 50, density=1)
    m1 = ball.mass
    ball.set_material(density=2, bounce=0.5, friction=0.1)
    assert ball.mass == pytest.approx(2 * m1)
    ball.gravity_scale = 0
    assert ball.gravity_scale == 0
    ball.drag = 0.5
    assert ball.drag == pytest.approx(0.5)


def test_floating_with_gravity_scale_zero():
    world = World(gravity=9.8)
    balloon = world.ball(0, 0, 20)
    balloon.gravity_scale = 0
    run(world, 1)
    assert balloon.y == pytest.approx(0)


def test_polygons_must_be_convex_and_small():
    world = World()
    tri = world.polygon(100, 100, [(0, -20), (20, 20), (-20, 20)])
    assert tri.contains(100, 110)
    with pytest.raises(ValueError):
        world.polygon(0, 0, [(0, 0), (10, 0)])
    with pytest.raises(ValueError):
        world.polygon(0, 0, [(0, 0), (40, 0), (10, 10), (0, 40)])     # dented
    with pytest.raises(ValueError):
        world.polygon(0, 0, [(10 * i, (i % 2) * 3 + i * i) for i in range(9)])


def test_compound_bodies_and_capsules():
    world = World(gravity=0)
    dumbbell = world.ball(100, 100, 30)
    dumbbell.add_ball(60, 0, 30).add_box(30, 0, 60, 8)
    assert dumbbell.contains(160, 100) and dumbbell.contains(130, 100)
    stick = world.capsule(300, 100, 80, 10, angle=90)
    assert stick.contains(300, 135) and not stick.contains(335, 100)


def test_ground_from_points_holds_a_ball():
    world = World(gravity=9.8)
    world.ground([(0, 200), (100, 250), (200, 260), (300, 250), (400, 200)])
    ball = world.ball(200, 100, 20)
    run(world, 3)
    assert 230 < ball.y < 255


def test_layers_let_bodies_pass_through_each_other():
    world = World(gravity=9.8)
    floor = world.box(100, 200, 400, 20, fixed=True, layer="floor")
    ghost = world.ball(100, 100, 20, layer="ghost")
    solid = world.ball(150, 100, 20)
    world.ignore("ghost", "floor")
    run(world, 2)
    assert ghost.y > 300 and solid.y < 200
    assert floor.layer == "floor"


def test_a_layer_can_ignore_itself():
    world = World(gravity=0)
    a = world.ball(0, 0, 40, layer="crowd")
    b = world.ball(10, 0, 40, layer="crowd")
    world.ignore("crowd")
    run(world, 0.5)
    assert a.x == pytest.approx(0) and b.x == pytest.approx(10)


def test_sensors_notice_without_blocking():
    world = World(gravity=9.8)
    goal = world.box(100, 200, 100, 20, fixed=True, sensor=True)
    ball = world.ball(100, 100, 20)
    entered = []
    world.on_sense = lambda sensor, visitor: entered.append((sensor, visitor))
    seen = []
    for _ in range(90):
        world.update(1 / 60)
        seen += world.sensed()
    assert (goal, ball) in entered and (goal, ball) in seen
    assert ball.y > 220                                # fell straight through


def test_on_touch_is_called_with_the_two_bodies():
    world = World(gravity=9.8)
    floor = world.line(0, 100, 200, 100)
    ball = world.ball(100, 50, 20)
    met = []
    world.on_touch = lambda a, b: met.append({a, b})
    run(world, 1)
    assert {floor, ball} in met
    assert floor in ball.touching()


def test_ray_finds_the_nearest_body():
    world = World(gravity=0)
    near = world.box(200, 100, 20, 20)
    far = world.box(300, 100, 20, 20)
    hit = world.ray(0, 100, 400, 100)
    assert hit.body is near and hit.x == pytest.approx(190, abs=0.5) and hit.distance == pytest.approx(190, abs=0.5)
    assert hit.normal == pytest.approx((-1, 0), abs=1e-3)
    assert [h.body for h in world.ray(0, 100, 400, 100, all=True)] == [near, far]
    assert world.ray(0, 300, 400, 300) is None


def test_bodies_in_a_rectangle():
    world = World(gravity=0)
    a = world.ball(50, 50, 20)
    world.ball(300, 300, 20)
    assert world.bodies_in(0, 0, 100, 100) == [a]


def test_drag_with_the_mouse():
    world = World(gravity=0)
    ball = world.ball(100, 100, 30)
    assert world.drag(100, 100, True) is ball
    for _ in range(60):
        world.drag(200, 150, True)
        world.update(1 / 60)
    assert ball.x == pytest.approx(200, abs=5) and ball.y == pytest.approx(150, abs=5)
    assert world.drag(200, 150, False) is None
    assert world.drag(500, 500, True) is None          # nothing there


def test_snapshot_and_restore():
    world = World(gravity=9.8)
    ball = world.ball(0, 0, 20)
    run(world, 0.5)
    saved = world.snapshot()
    y, v = ball.y, ball.velocity
    run(world, 0.5)
    world.restore(saved)
    assert ball.y == pytest.approx(y) and ball.velocity == pytest.approx(v)


def test_explode_pushes_bodies_away():
    world = World(gravity=0)
    left = world.ball(80, 100, 20)
    right = world.ball(120, 100, 20)
    world.explode(100, 100, 100, strength=1)
    run(world, 0.1)
    assert left.velocity[0] < 0 < right.velocity[0]


def test_scripted_bodies_move_only_as_told():
    world = World(gravity=9.8)
    platform = world.box(100, 200, 80, 10, scripted=True)
    platform.velocity = (50, 0)
    run(world, 1)
    assert platform.x == pytest.approx(150, abs=1) and platform.y == pytest.approx(200)
    with pytest.raises(ValueError):
        world.box(0, 0, 10, 10, fixed=True, scripted=True)


def test_body_properties_round_trip():
    world = World(gravity=0)
    b = world.box(10, 20, 30, 40)
    b.x, b.y, b.angle = 50, 60, 45
    assert (b.x, b.y, b.angle) == pytest.approx((50, 60, 45), abs=1e-4)
    b.spin = 90
    assert b.spin == pytest.approx(90)
    fx, fy = b.direction()
    assert (fx, fy) == pytest.approx((0.7071, 0.7071), abs=1e-3)      # 45 degrees clockwise: right and down
    assert b.point(10, 0) == pytest.approx((50 + 7.071, 60 + 7.071), abs=1e-2)


def test_drawing_everything_runs(tmp_path):
    import funground as f
    f.size(400, 300)
    world = World()
    world.walls(400, 300)
    a = world.ball(100, 100, 30)
    b = world.box(200, 100, 40, 20, rounded=4)
    world.polygon(300, 100, [(0, -20), (20, 20), (-20, 20)])
    world.capsule(150, 200, 60, 12)
    world.ground([(0, 250), (100, 260), (200, 250), (300, 270)])
    world.box(250, 200, 40, 40, fixed=True, sensor=True)
    world.hinge(a, b, 150, 100)
    world.spring(a, None, 100, 100, 100, 30)
    world.rope(b, None, 200, 100, 200, 30)
    world.draw()
    f.save(str(tmp_path / "all.png"))
    assert (tmp_path / "all.png").stat().st_size > 0


def test_a_closed_ground_loop_keeps_bodies_in_or_out():
    world = World(gravity=9.8)
    world.ground([(0, 0), (300, 0), (300, 300), (0, 300)], loop=True)            # a box to stay inside
    inner = world.ball(150, 150, 20)
    world.ground([(500, 200), (600, 200), (600, 260), (500, 260)], loop=True, inside=False)   # a block
    outer = world.ball(550, 100, 20)
    run(world, 3)
    assert 270 < inner.y < 300 and 170 < outer.y < 200


def test_flipped_ground_is_a_ceiling():
    world = World(gravity=-9.8)                       # falls upwards
    world.ground([(0, 100), (100, 100), (200, 100), (300, 100)], flip=True)
    ball = world.ball(150, 200, 20)
    run(world, 2)
    assert ball.y == pytest.approx(110, abs=2)


def test_a_hinge_counts_its_angle_from_where_it_started():
    world = World(gravity=0)
    bar = world.box(130, 113, 62, 12, angle=25)
    hinge = world.hinge(bar, None, 102, 100, limits=(-50, 0))
    for _ in range(30):
        world.step()
    assert abs(hinge.angle) < 1 and abs(bar.angle - 25) < 1


def test_a_weld_keeps_the_angle_between_turned_bodies():
    world = World(gravity=0)
    a = world.box(300, 100, 20, 20, angle=30)
    b = world.box(320, 100, 20, 20, angle=-10)
    world.weld(a, b, 310, 100)
    for _ in range(30):
        world.step()
    assert abs((a.angle - b.angle) - 40) < 0.5
