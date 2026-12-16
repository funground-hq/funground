"""Four environments to learn in, from easy to hard. All original to funground-physics.

    Balance   keep a pole upright on a cart by pushing the cart left and right        (discrete or continuous)
    Drone     fly a two-rotor drone to a target and hold it there                     (continuous or discrete)
    Reacher   move a two-joint arm so its tip touches a target                        (continuous)
    Crawler   a box with a two-joint arm learns to drag itself forwards               (continuous)

Observations are scaled to roughly -1..1, which is what simple learners (and neural networks) like best.
"""
from __future__ import annotations

import math

try:                                       # only draw_extras() needs FunGround (ADR-0024)
    import funground as f
except ImportError:
    f = None

from ._env import Environment
from ._spaces import Box, Discrete


def _norm_angle(degrees: float) -> float:
    """An angle in degrees brought to -180..180."""
    return (degrees + 180.0) % 360.0 - 180.0


class Balance(Environment):
    """Keep a pole standing on a cart. +1 for every step it stays up; over if it leans 30 degrees or the cart
    runs off its track. Actions: 0 push left, 1 do nothing, 2 push right (or, continuous, one number -1..1)."""

    name = "balance"
    max_steps = 500
    TRACK = 240                     # how far the cart may go either side of the middle, pixels
    PUSH = 900                      # the cart's acceleration at full push, pixels a second squared

    def __init__(self, continuous: bool = False) -> None:
        super().__init__()
        self.continuous = continuous
        self.action_space = (Box(-1, 1, 1, names=("push",)) if continuous
                             else Discrete(3, names=("left", "nothing", "right")))
        self.observation_space = Box(-5, 5, 4, names=("cart position", "cart speed", "pole angle", "pole spin"))

    def build(self, world) -> None:
        w, y = self.width, 300
        self.middle = w / 2
        world.line(20, y + 14, w - 20, y + 14)
        self.cart = world.box(self.middle, y, 70, 24, friction=0.0)
        self.cart.fill = "steelblue"
        world.slider(self.cart, None, self.middle, y, direction=0, limits=(-self.TRACK - 10, self.TRACK + 10))
        lean = self.random.uniform(-3, 3)
        top = y - 12
        length = 130
        a = math.radians(lean)
        self.pole = world.box(self.middle + math.sin(a) * length / 2, top - math.cos(a) * length / 2, 8, length,
                              angle=lean, density=0.5)
        self.pole.fill = "darkorange"
        self.hinge = world.hinge(self.pole, self.cart, self.middle, top)

    def act(self, action) -> None:
        push = action[0] if self.continuous else (action - 1)
        self.cart.thrust(push * self.PUSH, 0)

    def observe(self) -> list[float]:
        return [(self.cart.x - self.middle) / self.TRACK, self.cart.velocity[0] / 400,
                _norm_angle(self.pole.angle) / 30, self.pole.spin / 200]

    def reward(self) -> float:
        return 1.0

    def done(self) -> bool:
        return abs(_norm_angle(self.pole.angle)) > 30 or abs(self.cart.x - self.middle) > self.TRACK

    def draw_extras(self) -> None:
        f.stroke(0, 0, 0, 60)
        for side in (-1, 1):
            x = self.middle + side * self.TRACK
            f.line(x, 280, x, 330)


class Drone(Environment):
    """Fly a drone to the target and stay there. Two rotors, one at each end, each from 0 (off) to 1 (full).

    Reward each step: closer is better, tilting and spinning cost a little; crashing ends the episode with -10.
    Discrete actions: 0 both off, 1 left only, 2 right only, 3 both.
    """

    name = "drone"
    max_steps = 600
    LIFT = 1300                     # pixels a second squared with both rotors at full power: gravity is 490
    TURN = 900                      # degrees a second squared from one rotor alone

    def __init__(self, continuous: bool = True) -> None:
        super().__init__()
        self.continuous = continuous
        self.action_space = (Box(0, 1, 2, names=("left rotor", "right rotor")) if continuous
                             else Discrete(4, names=("off", "left", "right", "both")))
        self.observation_space = Box(-5, 5, 7, names=("target dx", "target dy", "speed x", "speed y",
                                                      "tilt sin", "tilt cos", "spin"))

    def build(self, world) -> None:
        w, h = self.width, self.height
        world.walls(w, h, top=False)
        self.drone = world.box(w / 2, h - 60, 70, 12, density=1.0)
        self.drone.add_box(-32, -8, 6, 10).add_box(32, -8, 6, 10)
        self.drone.fill = "slategray"
        self.target = (self.random.uniform(120, w - 120), self.random.uniform(80, h - 160))
        self.crashed = False
        self.rotors = (0.0, 0.0)

    def act(self, action) -> None:
        if self.continuous:
            left, right = action
        else:
            left, right = [(0, 0), (1, 0), (0, 1), (1, 1)][action]
        self.rotors = (left, right)
        ux, uy = self.drone.direction(-90)              # the drone's own "up"
        lift = (left + right) / 2 * self.LIFT
        self.drone.thrust(ux * lift, uy * lift)
        self.drone.twist((left - right) * self.TURN)

    def _offset(self) -> tuple[float, float]:
        return self.target[0] - self.drone.x, self.target[1] - self.drone.y

    def observe(self) -> list[float]:
        dx, dy = self._offset()
        vx, vy = self.drone.velocity
        a = math.radians(self.drone.angle)
        return [dx / 300, dy / 300, vx / 300, vy / 300, math.sin(a), math.cos(a), self.drone.spin / 360]

    def reward(self) -> float:
        if self.done():
            return -10.0
        dist = math.hypot(*self._offset())
        tilt = abs(_norm_angle(self.drone.angle)) / 90
        return 1.0 - dist / 300 - 0.3 * tilt - 0.05 * abs(self.drone.spin) / 360

    def done(self) -> bool:
        if self.drone.y > self.height - 40 and self.steps > 15 and self.drone.speed > 150:
            self.crashed = True
        tipped = abs(_norm_angle(self.drone.angle)) > 100
        gone = self.drone.y < -100
        return self.crashed or tipped or gone

    def info(self) -> dict:
        return {"distance": math.hypot(*self._offset())}

    def draw_extras(self) -> None:
        tx, ty = self.target
        f.no_fill()
        f.stroke("seagreen")
        f.stroke_width(2)
        f.circle(tx, ty, 30)
        f.line(tx - 8, ty, tx + 8, ty)
        f.line(tx, ty - 8, tx, ty + 8)
        for side, power in ((-1, self.rotors[0]), (1, self.rotors[1])):
            if power > 0.05:
                x, y = self.drone.point(side * 32, 0)
                dx, dy = self.drone.direction(90)
                f.stroke(255, 140, 0, 200)
                f.stroke_width(4)
                f.line(x, y, x + dx * 30 * power, y + dy * 30 * power)


class Reacher(Environment):
    """A two-joint arm, seen from above (no gravity), must touch a target with its tip.

    Actions: the speed of each joint's motor, -1..1 (full speed is 180 degrees a second). Reward: minus the
    distance from tip to target, and a little for using the motors.
    """

    name = "reacher"
    max_steps = 150
    gravity = 0
    UPPER, LOWER = 110, 90
    SPEED = 180

    def __init__(self) -> None:
        super().__init__()
        self.action_space = Box(-1, 1, 2, names=("shoulder", "elbow"))
        self.observation_space = Box(-5, 5, 8, names=("shoulder sin", "shoulder cos", "elbow sin", "elbow cos",
                                                      "shoulder speed", "elbow speed", "target dx", "target dy"))

    def build(self, world) -> None:
        cx, cy = self.width / 2, self.height / 2
        self.base = (cx, cy)
        start1 = self.random.uniform(-180, 180)
        start2 = self.random.uniform(-120, 120)
        a1 = math.radians(start1)
        elbow = (cx + math.cos(a1) * self.UPPER, cy + math.sin(a1) * self.UPPER)
        self.upper = world.capsule((cx + elbow[0]) / 2, (cy + elbow[1]) / 2, self.UPPER + 14, 14, angle=start1)
        a2 = math.radians(start1 + start2)
        tip = (elbow[0] + math.cos(a2) * self.LOWER, elbow[1] + math.sin(a2) * self.LOWER)
        self.lower = world.capsule((elbow[0] + tip[0]) / 2, (elbow[1] + tip[1]) / 2, self.LOWER + 12, 12,
                                   angle=start1 + start2)
        self.upper.fill, self.lower.fill = "steelblue", "lightsteelblue"
        world.ignore("default")                          # the two links pass over each other
        self.shoulder = world.hinge(self.upper, None, cx, cy, motor_speed=0, strength=400)
        self.elbow = world.hinge(self.lower, self.upper, *elbow, motor_speed=0, strength=200)
        reach = self.random.uniform(60, self.UPPER + self.LOWER - 10)
        aim = self.random.uniform(0, 2 * math.pi)
        self.target = (cx + math.cos(aim) * reach, cy + math.sin(aim) * reach)
        self.effort = 0.0

    def tip(self) -> tuple[float, float]:
        return self.lower.point(self.LOWER / 2, 0)

    def act(self, action) -> None:
        self.shoulder.motor_speed = action[0] * self.SPEED
        self.elbow.motor_speed = action[1] * self.SPEED
        self.effort = action[0] ** 2 + action[1] ** 2

    def observe(self) -> list[float]:
        a1 = math.radians(self.upper.angle)
        a2 = math.radians(self.elbow.angle)
        tx, ty = self.tip()
        return [math.sin(a1), math.cos(a1), math.sin(a2), math.cos(a2),
                self.upper.spin / self.SPEED, self.elbow.speed / self.SPEED,
                (self.target[0] - tx) / 200, (self.target[1] - ty) / 200]

    def reward(self) -> float:
        tx, ty = self.tip()
        return -math.dist((tx, ty), self.target) / 200 - 0.01 * self.effort

    def info(self) -> dict:
        return {"distance": math.dist(self.tip(), self.target)}

    def draw_extras(self) -> None:
        f.no_stroke()
        f.fill("crimson")
        f.circle(*self.target, 16)
        f.fill("black")
        f.circle(*self.base, 10)


class Crawler(Environment):
    """A box with a two-joint arm on its front must drag itself to the right. Nothing tells it how: it only
    gets a reward for each pixel it moves right. Actions: the two motors' speeds, -1..1."""

    name = "crawler"
    max_steps = 400
    SPEED = 240

    def __init__(self) -> None:
        super().__init__()
        self.action_space = Box(-1, 1, 2, names=("shoulder", "elbow"))
        self.observation_space = Box(-5, 5, 7, names=("shoulder sin", "shoulder cos", "elbow sin", "elbow cos",
                                                      "speed x", "speed y", "tilt"))

    def build(self, world) -> None:
        self.width = 900
        ground = self.height - 40
        world.line(-2000, ground, 20000, ground, friction=1.0)
        x = 150
        self.body = world.box(x, ground - 20, 90, 36, friction=0.3, density=1.0)
        self.body.fill = "teal"
        sx, sy = x + 40, ground - 34
        self.upper = world.capsule(sx + 35, sy, 80, 12, friction=1.0, density=0.5)
        self.lower = world.capsule(sx + 105, sy, 70, 10, friction=1.0, density=0.5)
        self.upper.fill, self.lower.fill = "cadetblue", "powderblue"
        self.shoulder = world.hinge(self.upper, self.body, sx, sy, motor_speed=0, strength=150, limits=(-90, 60))
        self.elbow = world.hinge(self.lower, self.upper, sx + 70, sy, motor_speed=0, strength=100, limits=(-10, 150))
        self.start_x = self.body.x
        self.last_x = self.body.x

    def act(self, action) -> None:
        self.shoulder.motor_speed = action[0] * self.SPEED
        self.elbow.motor_speed = action[1] * self.SPEED

    def observe(self) -> list[float]:
        a1, a2 = math.radians(self.shoulder.angle), math.radians(self.elbow.angle)
        vx, vy = self.body.velocity
        return [math.sin(a1), math.cos(a1), math.sin(a2), math.cos(a2), vx / 200, vy / 200,
                _norm_angle(self.body.angle) / 90]

    def reward(self) -> float:
        moved = self.body.x - self.last_x
        self.last_x = self.body.x
        return moved / 10

    def done(self) -> bool:
        return abs(_norm_angle(self.body.angle)) > 120

    def info(self) -> dict:
        return {"distance": self.body.x - self.start_x}

    def draw_extras(self) -> None:
        f.fill(0, 0, 0, 120)
        f.no_stroke()
        for mark in range(0, 3000, 100):
            f.rect(mark, self.height - 40, 2, 8)


ENVIRONMENTS = {"balance": Balance, "drone": Drone, "reacher": Reacher, "crawler": Crawler}


def make(name: str, **options) -> Environment:
    """An environment by name: "balance", "drone", "reacher" or "crawler"."""
    try:
        return ENVIRONMENTS[name](**options)
    except KeyError:
        raise ValueError(f"no environment called {name!r}; there are {', '.join(ENVIRONMENTS)}") from None


class Reach3D(Environment):
    """A three-joint arm in 3D (it turns at its base, lifts at its shoulder, bends at its elbow) must touch a
    floating target with its tip. Actions: the three motors' speeds, -1..1. Reward: minus the distance, in metres.
    Needs the 3D extra (MuJoCo)."""

    name = "reach3d"
    max_steps = 200
    width, height = 640, 480
    SPEED = 120

    def __init__(self) -> None:
        super().__init__()
        self.action_space = Box(-1, 1, 3, names=("base", "shoulder", "elbow"))
        self.observation_space = Box(-5, 5, 9, names=("base", "shoulder", "elbow", "base speed", "shoulder speed",
                                                      "elbow speed", "turn to target", "reach to target",
                                                      "climb to target"))

    def make_world(self):
        from ..three import World as World3D
        return World3D(gravity=9.8)

    def build(self, world) -> None:
        world.ground(size=6, tiles=12)
        world.view.target, world.view.distance, world.view.above = (0, 0, 0.6), 3.2, 30
        world.shadows = True
        self.post = world.cylinder((0, 0, 0), (0, 0, 0.3), 0.18, fixed=True, color="dimgray")
        self.turret = world.cylinder((0, 0, 0.3), (0, 0, 0.4), 0.16, color="slategray")
        self.upper = world.capsule((0, 0, 0.45), (0.5, 0, 0.45), 0.07, color="steelblue")
        self.lower = world.capsule((0.5, 0, 0.45), (0.9, 0, 0.45), 0.06, color="lightsteelblue")
        self.base = world.hinge(self.turret, None, (0, 0, 0.35), (0, 0, 1), motor="speed", strength=40)
        self.shoulder = world.hinge(self.upper, self.turret, (0, 0, 0.45), (0, 1, 0), motor="speed", strength=40,
                                    limits=(-100, 60))
        self.elbow = world.hinge(self.lower, self.upper, (0.5, 0, 0.45), (0, 1, 0), motor="speed", strength=25,
                                 limits=(-150, 150))
        r = self.random
        aim, reach, height = r.uniform(-math.pi, math.pi), r.uniform(0.45, 0.85), r.uniform(0.2, 1.1)
        self.target = (math.cos(aim) * reach, math.sin(aim) * reach, height)
        self.marker = world.ball(self.target, 0.1, scripted=True, color="crimson")

    def tip(self) -> tuple[float, float, float]:
        x, y, z = self.lower.position
        dx, dy, dz = self.lower.up                   # a capsule's own z axis runs along it
        return x + dx * 0.2, y + dy * 0.2, z + dz * 0.2

    def act(self, action) -> None:
        self.base.target = action[0] * self.SPEED
        self.shoulder.target = action[1] * self.SPEED
        self.elbow.target = action[2] * self.SPEED

    def observe(self) -> list[float]:
        # The target is described the way the arm "feels" it, not in world x/y/z: how far to turn (a wrapped angle),
        # how much further to reach out, and how much higher to climb. In these terms a simple linear policy can act:
        # each motor mostly answers one of the three numbers.
        tx, ty, tz = self.tip()
        gx, gy, gz = self.target
        turn = math.atan2(gy, gx) - math.atan2(ty, tx)
        turn = (turn + math.pi) % (2 * math.pi) - math.pi
        return [math.radians(self.base.angle) / math.pi, math.radians(self.shoulder.angle) / math.pi,
                math.radians(self.elbow.angle) / math.pi, self.base.speed / self.SPEED,
                self.shoulder.speed / self.SPEED, self.elbow.speed / self.SPEED,
                turn / math.pi, math.hypot(gx, gy) - math.hypot(tx, ty), gz - tz]

    def reward(self) -> float:
        return -math.dist(self.tip(), self.target)

    def info(self) -> dict:
        return {"distance": math.dist(self.tip(), self.target)}


ENVIRONMENTS["reach3d"] = Reach3D
