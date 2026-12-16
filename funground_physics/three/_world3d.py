"""The 3D world a learner uses: balls, boxes, capsules, meshes (from Manifold too), joints and motors.

Units: metres, kilograms, seconds, degrees; z is up and the ground is at z = 0 (as in MuJoCo and in 3D printing).
A position is (x, y, z); a rotation is (around x, around y, around z) in degrees.

The world keeps its own description of bodies, parts and joints, and `_mujoco.py` builds the engine's model from
it (MuJoCo wants every body in a tree, built at once; a learner adds things in any order). Drawing goes through
the 3D scene description (`_scene.py`) and the projection renderer (`_render.py`), so it is ordinary funground
drawing, on every platform funground runs on.
"""
from __future__ import annotations

import itertools
import math
from collections.abc import Callable, Sequence

import numpy as np

try:                                   # only drawing, input and the frame clock need FunGround (ADR-0024)
    import funground as f
except ImportError:
    f = None

from . import _colors, _mujoco as engine
from ._math import euler_from_quat, quat_between, quat_from_euler, quat_rotate, quat_to_matrix
from .._exact import norm as _exact_norm
from ._mesh import Mesh, capsule as capsule_mesh, tiles, unit_box, unit_cylinder, unit_sphere
from ._render import View, draw_frame
from ._scene import Camera, Frame, Instance, Light, Scene, Segment, Shadow

MAX_STEPS_PER_UPDATE = 8
_ids = itertools.count(1)


def rgba(color) -> tuple[float, float, float, float]:
    """Any funground colour ("tomato", "#F05A45", (255, 99, 71), f.hsb(...)) as four numbers 0..1."""
    if f is None:
        return _colors.parse(color)
    c = f.color(*color) if isinstance(color, tuple) else f.color(color)
    return c.r / 255, c.g / 255, c.b / 255, c.a / 255


def _as_mesh(shape) -> Mesh:
    if isinstance(shape, Mesh):
        return shape
    return Mesh(*shape) if isinstance(shape, tuple) else Mesh.from_manifold(shape)


class Part:
    """One shape of a body, in the body's own frame."""

    __slots__ = ("kind", "size", "position", "quat", "color", "density", "friction", "bounce", "mesh", "collide",
                 "visible")

    def __init__(self, kind, size, position=(0, 0, 0), quat=(1, 0, 0, 0), color="tomato", density=1.0,
                 friction=0.8, bounce=0.0, mesh: Mesh | None = None, collide: bool = True,
                 visible: bool = True) -> None:
        self.kind = kind
        self.size = tuple(float(s) for s in size)
        self.position = tuple(float(p) for p in position)
        self.quat = tuple(float(q) for q in quat)
        self.color = rgba(color)
        self.density = density
        self.friction = friction
        self.bounce = bounce
        self.mesh = mesh
        self.collide = collide              # False: drawn only, no collisions and no mass
        self.visible = visible              # False: collides and has mass, but is not drawn (a dented solid's pieces)


class Body:
    """A thing in the 3D world. Made by the world (world.ball, world.box, ...)."""

    def __init__(self, world: "World", kind: str, position, quat) -> None:
        self._world = world
        self.id = next(_ids)
        self.kind = kind                    # "free", "fixed" or "scripted"
        self.parts: list[Part] = []
        self._start_pos = np.asarray(position, dtype=float)
        self._start_quat = np.asarray(quat, dtype=float)
        self._force = np.zeros(3)
        self._torque_accel = np.zeros(3)
        self.data = None
        self.name = ""
        self.visible = True
        self.outline = False

    def _add(self, part: Part) -> "Body":
        self.parts.append(part)
        self._world._changed(self)
        return self

    def add_ball(self, position, diameter: float, **material) -> "Body":
        """Another ball, at `position` in the body's own frame: bodies can be made of several shapes."""
        return self._add(Part("ball", (diameter,), position, **material))

    def add_box(self, position, size, rotation=(0, 0, 0), **material) -> "Body":
        return self._add(Part("box", size, position, quat_from_euler(*rotation), **material))

    # ---- where it is
    @property
    def built(self):
        return self._world._ensure()

    @property
    def position(self) -> tuple[float, float, float]:
        return tuple(float(v) for v in engine.body_pose(self.built, self)[0])

    @property
    def quaternion(self) -> tuple[float, float, float, float]:
        return tuple(float(v) for v in engine.body_pose(self.built, self)[1])

    @property
    def rotation(self) -> tuple[float, float, float]:
        """(around x, around y, around z) in degrees."""
        return euler_from_quat(engine.body_pose(self.built, self)[1])

    @property
    def x(self) -> float:
        return self.position[0]

    @property
    def y(self) -> float:
        return self.position[1]

    @property
    def z(self) -> float:
        return self.position[2]

    @property
    def up(self) -> tuple[float, float, float]:
        """The body's own z axis in the world: (0, 0, 1) while it stands as it was made."""
        return tuple(float(v) for v in quat_rotate(engine.body_pose(self.built, self)[1], (0, 0, 1)))

    def direction(self, local=(1, 0, 0)) -> tuple[float, float, float]:
        """A direction given in the body's own frame, in the world now (its 'forward' is (1, 0, 0))."""
        return tuple(float(v) for v in quat_rotate(engine.body_pose(self.built, self)[1], local))

    def move_to(self, position, rotation=None) -> None:
        """Jump to a position (and rotation, in degrees). Only for bodies not joined to anything."""
        b = self.built
        quat = engine.body_pose(b, self)[1] if rotation is None else quat_from_euler(*rotation)
        engine.set_body_pose(b, self, np.asarray(position, dtype=float), quat)
        self._world._previous = None         # a jump, not a motion: draw the new place at once

    @property
    def velocity(self) -> tuple[float, float, float]:
        """Metres a second."""
        return tuple(float(v) for v in engine.body_velocity(self.built, self)[0])

    @velocity.setter
    def velocity(self, value) -> None:
        b = self.built
        engine.set_body_velocity(b, self, np.asarray(value, dtype=float), engine.body_velocity(b, self)[1])

    @property
    def spin(self) -> tuple[float, float, float]:
        """How fast it turns about the world's x, y and z axes, in degrees a second."""
        return tuple(math.degrees(float(v)) for v in engine.body_velocity(self.built, self)[1])

    @spin.setter
    def spin(self, value) -> None:
        b = self.built
        engine.set_body_velocity(b, self, engine.body_velocity(b, self)[0], np.radians(np.asarray(value, float)))

    @property
    def speed(self) -> float:
        return float(np.linalg.norm(self.velocity))

    @property
    def mass(self) -> float:
        return engine.mass(self.built, self)

    # ---- moving it
    def push(self, velocity_change) -> None:
        """Change its velocity at once by (vx, vy, vz) metres a second (a kick, a jump), whatever its mass."""
        v = np.asarray(self.velocity) + np.asarray(velocity_change, dtype=float)
        self.velocity = v

    def thrust(self, acceleration) -> None:
        """Accelerate it by (ax, ay, az) metres a second squared during this frame's update. Call every frame."""
        self._force += np.asarray(acceleration, dtype=float)

    def twist(self, acceleration) -> None:
        """Turn it faster about the world's x, y and z axes, in degrees a second squared, this frame."""
        self._torque_accel += np.radians(np.asarray(acceleration, dtype=float))

    def _apply_pending(self) -> None:
        if not (self._force.any() or self._torque_accel.any()):
            return
        b = self.built
        m = engine.subtree_mass(b, self)
        # torque = inertia x angular acceleration, so twist means the same degrees/s^2 for every shape and size
        torque = engine.inertia_times(b, self, self._torque_accel) if self._torque_accel.any() else np.zeros(3)
        engine.apply_force(b, self, self._force * m, torque)

    def _clear_pending(self) -> None:
        self._force[:] = 0
        self._torque_accel[:] = 0

    @property
    def color(self):
        return self.parts[0].color if self.parts else (1, 1, 1, 1)

    @color.setter
    def color(self, value) -> None:
        """The colour of every part. Takes effect at once (drawing reads it from here)."""
        c = rgba(value)
        for p in self.parts:
            p.color = c
        b = self._world._built
        if b is not None:
            for gid, (owner, _part) in b.geom_owner.items():
                if owner is self:
                    b.model.geom_rgba[gid] = c

    def touching(self) -> list["Body"]:
        return [other for a, other in self._world._pairs_now() if a is self]

    def remove(self) -> None:
        self._world._remove(self)

    @property
    def removed(self) -> bool:
        return self not in self._world._bodies

    def __repr__(self) -> str:
        label = self.name or (self.parts[0].kind if self.parts else "body")
        if self._world._built is None or self._world._dirty:
            return f"<Body3D {label} #{self.id}>"            # never build the model just to print a body
        x, y, z = self.position
        return f"<Body3D {label} at ({x:.2f}, {y:.2f}, {z:.2f})>"


class Joint:
    """A joint between a body (`a`) and the body it hangs from (`b`, or the world). Angles in degrees.

    motor: None, "speed" (target in degrees a second), "angle" (target in degrees, a servo) or "torque"
    (target in newton-metres). Set `joint.target` each frame to drive it.
    """

    def __init__(self, world, kind, a, b, point, axis, limits, motor, strength, damping) -> None:
        self._world = world
        self.id = next(_ids)
        self.kind = kind
        self.a, self.b = a, b
        self.point = np.asarray(point, dtype=float)
        self.axis = np.asarray(axis, dtype=float) / _exact_norm(axis)
        self.limits = limits
        self.motor = motor
        self.strength = float(strength)
        self.damping = float(damping)
        self._target = 0.0
        self.visible = True

    def _unit(self) -> float:
        return math.radians(1) if self.kind == "hinge" else 1.0

    @property
    def angle(self) -> float:
        """A hinge's angle in degrees (a slider's position in metres), from where it started."""
        q, _ = engine.joint_state(self._world._ensure(), self)
        return q / self._unit()

    position = angle

    @property
    def speed(self) -> float:
        _, v = engine.joint_state(self._world._ensure(), self)
        return v / self._unit()

    @property
    def target(self) -> float:
        return self._target

    @target.setter
    def target(self, value: float) -> None:
        if self.motor is None:
            raise ValueError("this joint has no motor: make it with motor='speed', 'angle' or 'torque'")
        self._target = float(value)
        b = self._world._built
        if b is not None:
            engine.set_control(b, self, self._control())

    def _control(self) -> float:
        if self.motor == "torque":
            return max(-self.strength, min(self.strength, self._target))
        return self._target * self._unit()

    @property
    def force(self) -> float:
        """The force (or torque) the motor applied in the last step."""
        return engine.actuator_force(self._world._ensure(), self) if self.motor else 0.0

    def __repr__(self) -> str:
        return f"<Joint3D {self.kind} {self.a!r} to {self.b!r}>"


class Eye:
    """The camera, as a person thinks of one: it looks at `target` from `distance` away, turned `around`
    degrees about the up axis and raised `above` degrees over the ground."""

    def __init__(self, target=(0, 0, 0.5), distance=6.0, around=-60.0, above=25.0, fov=45.0) -> None:
        self.target = tuple(float(v) for v in target)
        self.distance = distance
        self.around = around
        self.above = above
        self.fov = fov
        self.follow: Body | None = None

    @property
    def eye(self) -> tuple[float, float, float]:
        a, b = math.radians(self.around), math.radians(self.above)
        tx, ty, tz = self.target
        return (tx + self.distance * math.cos(b) * math.cos(a), ty + self.distance * math.cos(b) * math.sin(a),
                tz + self.distance * math.sin(b))

    def look(self, eye, target) -> None:
        """Put the camera at `eye`, looking at `target`."""
        d = np.asarray(eye, dtype=float) - np.asarray(target, dtype=float)
        self.target = tuple(float(v) for v in target)
        self.distance = float(np.linalg.norm(d))
        self.around = math.degrees(math.atan2(d[1], d[0]))
        self.above = math.degrees(math.asin(d[2] / self.distance))

    def orbit(self, around: float = 0.0, above: float = 0.0) -> None:
        self.around += around
        self.above = max(-89.0, min(89.0, self.above + above))

    def zoom(self, factor: float) -> None:
        self.distance = max(0.2, self.distance * factor)

    def camera(self) -> Camera:
        if self.follow is not None and not self.follow._world._removed(self.follow):
            x, y, z = self.follow.position
            self.target = (x, y, max(z, 0.3))
        return Camera(self.eye, self.target, (0.0, 0.0, 1.0), self.fov)


class World:
    """A 3D physics world, drawn with funground.

    world = World()
    world.ground()
    ball = world.ball((0, 0, 2), 0.4, bounce=0.7)
    then, in draw(): world.update(); world.draw()   (drag with the mouse to look around: world.look_with_mouse())
    """

    def __init__(self, gravity: float | Sequence[float] = 9.8, step_size: float = 1 / 60, substeps: int = 8) -> None:
        self.step_size = float(step_size)
        self.substeps = int(substeps)
        self.speed = 1.0
        self.running = True
        self.time = 0.0
        self.steps = 0
        self.view = Eye()
        self.light = Light()
        self.background = (236, 240, 244)
        self.shadows = True
        self.show_joints = False
        self.on_touch: Callable[[Body, Body], None] | None = None
        self._gravity = self._gravity_vector(gravity)
        self._bodies: list[Body] = []
        self._joints: list[Joint] = []
        self._ground_parts: list[Part] = []
        self._ground_size = 0.0
        self._built = None
        self._dirty = True
        self._waiting = 0.0
        self._touching: set[tuple[Body, Body]] = set()
        self._touches: list[tuple[Body, Body]] = []
        self._scene = Scene()
        self._last_view: View | None = None
        self._drag = None
        self.smooth = True                  # draw between the last two steps (ADR-0021)
        self._previous = None               # (geom positions, geom matrices, built) before the last step
        self._incremental = True            # add and remove free bodies by recompiling (ADR-0026)
        self._full_change = False           # a change since the last build that only a full rebuild can apply
        self._builds = {"full": 0, "incremental": 0}
        self._alpha = 1.0                   # how far the clock is into the next step: 1 draws the newest state

    # ---- gravity and the model
    @staticmethod
    def _gravity_vector(g) -> tuple[float, float, float]:
        if isinstance(g, (int, float)):
            return (0.0, 0.0, -float(g))
        gx, gy, gz = g
        return float(gx), float(gy), float(gz)

    @property
    def gravity(self) -> tuple[float, float, float]:
        """As (x, y, z) in metres a second squared. Set a number for straight down."""
        return self._gravity

    @gravity.setter
    def gravity(self, value) -> None:
        self._gravity = self._gravity_vector(value)
        if self._built is not None:
            engine.set_gravity(self._built, self._gravity)

    @property
    def native(self):
        """(MuJoCo model, MuJoCo data): the escape hatch. They are replaced when bodies are added."""
        b = self._ensure()
        return b.model, b.data

    @property
    def bodies(self) -> list[Body]:
        return list(self._bodies)

    @property
    def joints(self) -> list[Joint]:
        return list(self._joints)

    def _changed(self, body: "Body | None" = None) -> None:
        """Something in the description changed. Only a new body getting its parts can be applied by
        recompiling (ADR-0026); anything else, or a change to a body already built, needs a full rebuild."""
        self._dirty = True
        if body is None or (self._built is not None and body in self._built.body_ids):
            self._full_change = True

    def _ensure(self):
        if self._dirty or self._built is None:
            self._rebuild()
        return self._built

    def _rebuild(self) -> None:
        old = self._built
        if old is not None and self._incremental and not self._full_change:
            current = set(self._bodies)
            added = [body for body in self._bodies if body not in old.body_ids]
            removed = [body for body in old.body_ids if body not in current]
            joined = {j.a for j in self._joints} | {j.b for j in self._joints}
            if not joined.intersection(added):
                self._built = engine.update(old, self, added, removed)
                self._builds["incremental"] += 1
                self._after_build(old)
                return
        self._built = engine.build(self, self.substeps)
        self._builds["full"] += 1
        if old is not None:
            engine.copy_state(old, self._built, self._bodies, self._joints)
        self._after_build(old)

    def _after_build(self, old) -> None:
        """What both ways of building finish with, so that they give the same world (ADR-0026)."""
        b = self._built
        self._dirty = False
        self._full_change = False
        self._previous = None                # the geoms are numbered afresh: nothing to blend from
        if old is not None:
            engine.copy_targets(old, b)
            b.data.time = old.data.time
        for joint in self._joints:
            if joint.motor is not None:
                engine.set_control(b, joint, joint._control())
        engine.forward(b)

    # ---- making things
    def _new(self, kind, position, quat) -> Body:
        body = Body(self, kind, position, quat)
        self._bodies.append(body)
        self._changed(body)
        return body

    @staticmethod
    def _kind(fixed: bool, scripted: bool) -> str:
        if fixed and scripted:
            raise ValueError("a body can be fixed or scripted, not both")
        return "fixed" if fixed else "scripted" if scripted else "free"

    def ground(self, size: float = 20.0, tiles: int = 20, colors=("#dfe6ec", "#c8d2db"), friction: float = 1.0,
               bounce: float = 0.0) -> None:
        """A flat floor at z = 0, `size` metres square, drawn as a chequerboard."""
        self._ground_parts.append(Part("plane", (size,), color=colors[0], friction=friction, bounce=bounce))
        self._ground_size = size
        self._ground_tiles = tiles
        self._ground_colors = (rgba(colors[0]), rgba(colors[1]))
        self._changed()

    def ball(self, position, diameter: float, *, color="tomato", density: float = 1.0, friction: float = 0.8,
             bounce: float = 0.0, fixed: bool = False, scripted: bool = False) -> Body:
        """A ball by its centre and diameter, in metres."""
        if diameter <= 0:
            raise ValueError("a ball's diameter must be above 0")
        body = self._new(self._kind(fixed, scripted), position, (1, 0, 0, 0))
        return body._add(Part("ball", (diameter,), color=color, density=density, friction=friction, bounce=bounce))

    def box(self, position, size, *, rotation=(0, 0, 0), color="steelblue", density: float = 1.0,
            friction: float = 0.8, bounce: float = 0.0, fixed: bool = False, scripted: bool = False) -> Body:
        """A box by its centre; size is (along x, along y, along z) in metres."""
        if len(size) != 3 or min(size) <= 0:
            raise ValueError("a box's size is three numbers above 0: (x, y, z)")
        body = self._new(self._kind(fixed, scripted), position, quat_from_euler(*rotation))
        return body._add(Part("box", size, color=color, density=density, friction=friction, bounce=bounce))

    def _along(self, kind, start, end, thickness, color, density, friction, bounce, fixed, scripted) -> Body:
        a, b = np.asarray(start, dtype=float), np.asarray(end, dtype=float)
        length = _exact_norm(b - a)
        if length <= 0 or thickness <= 0:
            raise ValueError(f"a {kind} needs two different ends and a thickness above 0")
        quat = quat_between((0, 0, 1), b - a)
        body = self._new(self._kind(fixed, scripted), (a + b) / 2, quat)
        return body._add(Part(kind, (length, thickness), color=color, density=density, friction=friction,
                              bounce=bounce))

    def capsule(self, start, end, thickness: float, *, color="goldenrod", density: float = 1.0,
                friction: float = 0.8, bounce: float = 0.0, fixed: bool = False, scripted: bool = False) -> Body:
        """A rod with round ends, from `start` to `end` (the centres of its ends)."""
        return self._along("capsule", start, end, thickness, color, density, friction, bounce, fixed, scripted)

    def cylinder(self, start, end, diameter: float, *, color="mediumseagreen", density: float = 1.0,
                 friction: float = 0.8, bounce: float = 0.0, fixed: bool = False, scripted: bool = False) -> Body:
        """A cylinder from the centre of one flat end to the centre of the other."""
        return self._along("cylinder", start, end, diameter, color, density, friction, bounce, fixed, scripted)

    def mesh(self, position, mesh, *, rotation=(0, 0, 0), color="orchid", density: float = 1.0,
             friction: float = 0.8, bounce: float = 0.0, fixed: bool = False, scripted: bool = False,
             collide="hull", detail: int = 24) -> Body:
        """A body of any shape: a Mesh, a manifold3d Manifold, or (vertices, triangles). It is drawn exactly.

        How it collides:
        - collide="hull" (the default): as its convex hull, the shape a sheet of cling film would make round it.
          Fast, but a cup collides as if it were full.
        - collide="pieces": as boxes that fill it, so a cup holds a ball (DD-003). `detail` is how many cells of
          the grid span its longest side: raise it for thin walls, lower it for speed. Needs a closed solid.
        - collide=[piece, ...]: as your own convex pieces (Meshes, Manifolds or (vertices, triangles)), for
          example from three.convex_pieces(solid, method="coacd").
        """
        from ._pieces import box_pieces
        mesh = _as_mesh(mesh)
        body = self._new(self._kind(fixed, scripted), position, quat_from_euler(*rotation))
        material = dict(color=color, density=density, friction=friction, bounce=bounce)
        if isinstance(collide, str) and collide == "hull":
            return body._add(Part("mesh", (1,), mesh=mesh, **material))
        if isinstance(collide, str) and collide == "pieces":
            pieces = [Part("box", size, position=centre, visible=False, **material)
                      for centre, size in box_pieces(mesh, detail)]
        elif isinstance(collide, (list, tuple)) and collide and not isinstance(collide, str):
            pieces = [Part("mesh", (1,), mesh=_as_mesh(piece), visible=False, **material) for piece in collide]
        else:
            raise ValueError('collide is "hull", "pieces" or a list of convex pieces')
        body.parts.append(Part("mesh", (1,), mesh=mesh, collide=False, **{**material, "density": 0.0}))
        body.parts.extend(pieces)
        self._changed(body)
        return body

    def _remove(self, body: Body) -> None:
        if body in self._bodies:
            joints = [j for j in self._joints if body in (j.a, j.b)]
            for j in joints:
                self._joints.remove(j)
            self._bodies.remove(body)
            self._dirty = True
            if joints:
                self._full_change = True

    def _removed(self, body: Body) -> bool:
        return body not in self._bodies

    # ---- joints
    def _join(self, kind, a, b, point, axis, limits, motor, strength, damping) -> Joint:
        if motor not in (None, "speed", "angle", "torque"):
            raise ValueError("motor is None, 'speed', 'angle' or 'torque'")
        if a.kind != "free":
            raise ValueError("the first body of a joint must be a free body (it is the one that moves)")
        if b is a:
            raise ValueError("a body cannot be joined to itself")
        joint = Joint(self, kind, a, b, point, axis, limits, motor, strength, damping)
        self._joints.append(joint)
        self._changed()
        return joint

    def hinge(self, a: Body, b: Body | None, point, axis=(0, 1, 0), *, limits=None, motor=None,
              strength: float = 10.0, damping: float = 0.05) -> Joint:
        """Let `a` turn about an axis through `point` on `b` (None: the world), like a door on its hinge."""
        return self._join("hinge", a, b, point, axis, limits, motor, strength, damping)

    def slider(self, a: Body, b: Body | None, point, axis=(1, 0, 0), *, limits=None, motor=None,
               strength: float = 100.0, damping: float = 0.5) -> Joint:
        """Let `a` slide along an axis (limits in metres)."""
        return self._join("slider", a, b, point, axis, limits, motor, strength, damping)

    def ball_joint(self, a: Body, b: Body | None, point, *, damping: float = 0.05) -> Joint:
        """Let `a` turn every way about `point`, like a shoulder."""
        return self._join("ball", a, b, point, (0, 0, 1), None, None, 0.0, damping)

    def weld(self, a: Body, b: Body | None) -> Joint:
        """Fix `a` to `b` (or to the world) where it is now."""
        return self._join("weld", a, b, a._start_pos, (0, 0, 1), None, None, 0.0, 0.0)

    # ---- time
    def close(self) -> None:
        """Let go of the compiled model now (MuJoCo has no limit on worlds; this only frees memory sooner)."""
        self._built = None
        self._dirty = True

    def step(self) -> None:
        """One fixed step of step_size seconds, paused or not: for stepping by hand.

        Thrust and twist given since the last step act during this one, then stop (in update() they act for
        every step of the frame instead).
        """
        self._step()
        self._alpha = 1.0
        for body in self._bodies:
            body._clear_pending()

    def _step(self, remember: bool = False) -> None:
        b = self._ensure()
        if remember and self.smooth:          # only before the frame's last step: that is all drawing needs
            self._previous = (b.data.geom_xpos.copy(), b.data.geom_xmat.copy(), b)
        for body in self._bodies:
            body._apply_pending()
        engine.step(b, self.substeps)
        engine.clear_forces(b)
        engine.forward(b)              # MuJoCo's positions lag its state by a step until this recomputes them
        self.time += self.step_size
        self.steps += 1
        now = set(self._pairs_now())
        begun = [p for p in now - self._touching
                 if p[1] is GROUND or (p[0] is not GROUND and p[0].id < p[1].id)]
        self._touching = now
        begun.sort(key=lambda p: (p[0].id, p[1].id))
        self._touches.extend(begun)
        if self.on_touch is not None:
            for a, bb in begun:
                self.on_touch(a, bb)

    def update(self, seconds: float | None = None) -> int:
        """Move on by this frame's time (f.delta_time unless given), in fixed steps. Returns the steps taken."""
        self._touches = []
        if not self.running:
            for body in self._bodies:
                body._clear_pending()
            return 0
        if seconds is None:
            if f is None:
                raise TypeError("without FunGround there is no frame clock: pass update() the seconds")
            seconds = f.delta_time
        self._waiting = min(self._waiting + max(seconds, 0.0) * self.speed, MAX_STEPS_PER_UPDATE * self.step_size)
        steps = 0
        while self._waiting >= self.step_size - 1e-9:
            self._step(remember=self._waiting < 2 * self.step_size - 1e-9)
            self._waiting -= self.step_size
            steps += 1
        self._alpha = min(1.0, max(0.0, self._waiting / self.step_size))
        for body in self._bodies:
            body._clear_pending()
        return steps

    def reset(self) -> None:
        """Back to how everything was made, the clock to 0."""
        self._built = None
        self._dirty = True
        self.time, self.steps, self._waiting = 0.0, 0, 0.0
        self._previous, self._alpha = None, 1.0
        self._touching, self._touches = set(), []
        self._ensure()

    def snapshot(self) -> dict:
        b = self._ensure()
        return {"qpos": b.data.qpos.copy(), "qvel": b.data.qvel.copy(), "time": self.time, "steps": self.steps,
                "model": b.model}

    def restore(self, snap: dict) -> None:
        b = self._ensure()
        if snap["model"] is not b.model:
            raise ValueError("this snapshot was taken before bodies were added or removed")
        b.data.qpos[:] = snap["qpos"]
        b.data.qvel[:] = snap["qvel"]
        engine.forward(b)
        self.time, self.steps = snap["time"], snap["steps"]
        self._previous, self._alpha = None, 1.0

    def state_hash(self) -> int:
        return engine.state_hash(self._ensure())

    # ---- what touches what
    def _pairs_now(self) -> list[tuple[Body, Body]]:
        b = self._ensure()
        pairs = []
        for g1, g2 in engine.contacts(b):
            o1, o2 = b.geom_owner.get(g1, (None, None))[0], b.geom_owner.get(g2, (None, None))[0]
            if o1 is not None and o2 is not None and o1 is not o2:
                pairs += [(o1, o2), (o2, o1)]
            elif o1 is not None and o2 is None:
                pairs.append((o1, self._ground_marker()))
            elif o2 is not None and o1 is None:
                pairs.append((o2, self._ground_marker()))
        return pairs

    def _ground_marker(self):
        return GROUND

    def touches(self) -> list[tuple[Body, Body]]:
        """Pairs of bodies that began to touch during the last update (the ground is `GROUND`)."""
        return list(self._touches)

    def on_ground(self, body: Body) -> bool:
        return (body, GROUND) in set(self._pairs_now())

    # ---- looking and pointing
    def _blended(self, b, positions, matrices):
        """Geom poses between the last two steps (ADR-0021): positions linearly; rotation matrices linearly with
        their columns made unit length again (at a few degrees a step, as good as true rotation blending)."""
        previous = self._previous
        if not self.smooth or self._alpha >= 1.0 or previous is None or previous[2] is not b \
                or previous[0].shape != positions.shape:
            return positions, matrices
        t = self._alpha
        pos = previous[0] + (positions - previous[0]) * t
        mats = (previous[1] + (matrices - previous[1]) * t).reshape(-1, 3, 3)
        mats /= np.linalg.norm(mats, axis=1, keepdims=True)          # each column back to length 1
        return pos, mats.reshape(-1, 9)

    def drawn_position(self, body: Body) -> tuple[float, float, float]:
        """Where `body` is drawn this frame (its first part's centre): between its last two steps when smooth."""
        b = self._ensure()
        gids = [gid for gid, (owner, _part) in b.geom_owner.items() if owner is body]
        if not gids:
            return body.position
        positions, _ = self._blended(b, b.data.geom_xpos, b.data.geom_xmat)
        return tuple(float(v) for v in positions[gids[0]])

    def _draw_table(self, b):
        """What to draw for each drawable geom of a built model: (geom ids, owners, mesh keys, scales, fixed?).
        It changes only when the model is rebuilt, so it is kept on the built model."""
        table = getattr(b, "_draw_table", None)
        if table is None:
            types, sizes, _, _, _, dataids, _ = engine.geoms(b)
            gids, owners, keys, scales = [], [], [], []
            for gid, (owner, part) in b.geom_owner.items():
                if owner is None or not part.visible:
                    continue
                key, scale = self._visual(b, part, int(types[gid]), sizes[gid], int(dataids[gid]))
                gids.append(gid)
                owners.append(owner)
                keys.append(key)
                scales.append(scale)
            table = b._draw_table = (np.array(gids, dtype=np.int64), owners, keys,
                                     np.array(scales, dtype=float).reshape(-1, 3),
                                     np.array([o.kind == "fixed" for o in owners], dtype=bool))
        return table

    def _draw_arrays(self):
        """This moment as arrays (FP-63): the frame without one Python object per instance.

        Returns (keys, rows, shadows, segments): a mesh key per instance; rows of the wire format's instance
        layout but with the mesh's position in `keys` in column 0; shadow rows (position 3, radius, darkness);
        and Segment ops. The floor's tiles come first."""
        b = self._ensure()
        gids, owners, keys, scales, fixed = self._draw_table(b)
        _, _, positions, matrices, colors, _, rbounds = engine.geoms(b)
        positions, matrices = self._blended(b, positions, matrices)
        shown = np.array([o.visible for o in owners], dtype=bool)
        g = gids[shown]
        rows = np.empty((len(g), 23))
        rows[:, 1:4] = positions[g]
        rows[:, 4:13] = matrices[g]
        rows[:, 13:16] = scales[shown]
        rows[:, 16:20] = colors[g]
        rows[:, 20] = [o.id for o, s in zip(owners, shown) if s]
        rows[:, 21] = 1
        rows[:, 22] = [1.0 if o.outline else 0.0 for o, s in zip(owners, shown) if s]
        drawn_keys = [k for k, s in zip(keys, shown) if s]
        if self._ground_parts:
            light_tiles, dark_tiles = tiles(self._ground_size, self._ground_tiles)
            floor = np.zeros((2, 23))
            floor[:, [4, 8, 12, 13, 14, 15]] = 1.0
            floor[:, 16:20] = self._ground_colors
            rows = np.vstack([floor, rows])
            drawn_keys = [self._scene.keep(light_tiles), self._scene.keep(dark_tiles)] + drawn_keys
        rows[:, 0] = np.arange(len(rows))
        if self.shadows and self._ground_parts:
            cast = shown & ~fixed
            p, r = positions[gids[cast]], rbounds[gids[cast]]
            height = np.maximum(p[:, 2] - r, 0.0)
            shadows = np.column_stack([p[:, 0], p[:, 1], np.full(len(p), 0.002), r * (1 + height * 0.15),
                                       0.28 / (1 + height)])
        else:
            shadows = np.zeros((0, 5))
        segments = []
        if self.show_joints:
            for j in self._joints:
                if j.kind in ("hinge", "slider"):
                    pos, quat = engine.body_pose(b, j.a)
                    p = quat_rotate(quat, quat_rotate(_conj(j.a._start_quat), j.point - j.a._start_pos)) + pos
                    axis = quat_rotate(quat, quat_rotate(_conj(j.a._start_quat), j.axis))
                    segments.append(Segment(tuple(p - axis * 0.25), tuple(p + axis * 0.25), (0.1, 0.1, 0.1, 1), 2.5))
        return drawn_keys, rows, shadows, segments

    def frame(self) -> tuple[Frame, Scene]:
        """This moment as a 3D scene description, for any renderer (the projection renderer, three.js...)."""
        keys, rows, shadows, segments = self._draw_arrays()
        fr = Frame()
        fr.add(self.view.camera())
        fr.add(self.light)
        _, owners, _, _, fixed = self._draw_table(self._ensure())
        fixed_ids = {o.id for o, f in zip(owners, fixed) if f}
        casts = bool(self.shadows and self._ground_parts)
        shadow_rows = iter(shadows.tolist())
        for key, row in zip(keys, rows.tolist()):        # shadows follow their instance, as the renderer expects
            fr.add(Instance(key, tuple(row[1:4]), tuple(row[4:13]), tuple(row[13:16]), tuple(row[16:20]),
                            int(row[20]), bool(row[22]), int(row[21])))
            if casts and row[21] == 1 and int(row[20]) not in fixed_ids:
                x, y, z, radius, darkness = next(shadow_rows)
                fr.add(Shadow((x, y, z), radius, darkness))
        for segment in segments:
            fr.add(segment)
        return fr, self._scene

    def _visual(self, b, part: Part, gtype: int, size, dataid: int):
        kind = part.kind
        if kind == "ball":
            r = float(size[0])
            return self._scene.keep(unit_sphere()), (r, r, r)
        if kind == "box":
            return self._scene.keep(unit_box()), tuple(float(s) for s in size[:3])
        if kind == "cylinder":
            r, h = float(size[0]), float(size[1])
            return self._scene.keep(unit_cylinder()), (r, r, h)
        if kind == "capsule":
            return self._scene.keep(capsule_mesh(round(float(size[1]), 6), round(float(size[0]), 6))), (1, 1, 1)
        if kind == "mesh":
            cache = getattr(b, "_mesh_cache", None)
            if cache is None:
                cache = b._mesh_cache = {}
            if dataid not in cache:
                cache[dataid] = Mesh(*engine.mesh_data(b, dataid))
            return self._scene.keep(cache[dataid]), (1, 1, 1)
        raise ValueError(f"cannot draw a {kind}")

    def draw(self) -> None:
        """Draw the world with funground, on the whole canvas."""
        frame, scene = self.frame()
        if self.background is not None:
            f.background(*self.background) if isinstance(self.background, tuple) else f.background(self.background)
        self._last_view = draw_frame(frame, scene)

    def drag(self, sx: float, sy: float, pressed: bool, stiffness: float = 80.0) -> Body | None:
        """Pick bodies up with the mouse: call it in draw() with f.mouse_x, f.mouse_y, f.is_mouse_pressed
        (before look_with_mouse, which then leaves the view alone while a body is held).

        The held body is pulled towards the point under the mouse, at the depth where it was picked up, by a
        spring of `stiffness` (1/s^2) with just enough damping not to overshoot; gravity is cancelled while it
        is held. Returns the body being dragged, or None.
        """
        if not pressed:
            self._drag = None
            return None
        origin, direction = self.ray_from_screen(sx, sy)
        if self._drag is None:
            body = self.body_at(sx, sy)
            if body is None or body.kind != "free":
                return None
            forward = np.asarray(self.view.camera().target, float) - np.asarray(self.view.camera().eye, float)
            forward /= np.linalg.norm(forward)
            depth = float(np.dot(np.asarray(body.position) - origin, forward))   # distance in front of the eye
            self._drag = (body, depth, forward)
        body, depth, forward = self._drag
        if body.removed:
            self._drag = None
            return None
        along = depth / max(1e-6, float(np.dot(direction, forward)))           # the ray meets that depth here
        target = origin + direction * along
        position, velocity = np.asarray(body.position), np.asarray(body.velocity)
        damping = 2 * math.sqrt(stiffness)
        body.thrust(stiffness * (target - position) - damping * velocity - np.asarray(self.gravity))
        body.twist(-np.asarray(body.spin) * 5)                                  # and calm its spinning
        return body

    def look_with_mouse(self) -> None:
        """Drag with the mouse (on nothing) to turn the view; the up and down arrows zoom. Call it in draw()."""
        if f.is_mouse_pressed and self._drag is None:
            self.view.orbit(-(f.mouse_x - f.pmouse_x) * 0.4, (f.mouse_y - f.pmouse_y) * 0.4)
        if f.key_down("up"):
            self.view.zoom(0.98)
        if f.key_down("down"):
            self.view.zoom(1.02)

    def ray_from_screen(self, sx: float, sy: float) -> tuple[np.ndarray, np.ndarray]:
        """The line of sight through a point on the canvas: (origin, unit direction) in the world."""
        view = self._last_view or View(self.view.camera(), f.width, f.height)
        cam_dir = np.array([(sx - view.cx) / view.focal, -(sy - view.cy) / view.focal, 1.0])
        world_dir = view.basis.T @ cam_dir
        return view.eye.copy(), world_dir / np.linalg.norm(world_dir)

    def body_at(self, sx: float, sy: float) -> Body | None:
        """The body under a point on the canvas (the mouse), or None."""
        b = self._ensure()
        origin, direction = self.ray_from_screen(sx, sy)
        hit = engine.ray(b, origin, direction, exclude_ground=True)
        if hit is None:
            return None
        owner = b.geom_owner.get(hit[0], (None, None))[0]
        return owner

    def ray(self, origin, direction) -> tuple[Body | None, float] | None:
        """Look from `origin` along `direction`: (the body it meets, or None for the ground; the distance), or
        None when it meets nothing."""
        b = self._ensure()
        d = np.asarray(direction, dtype=float)
        d = d / np.linalg.norm(d)
        hit = engine.ray(b, np.asarray(origin, dtype=float), d)
        if hit is None:
            return None
        return b.geom_owner.get(hit[0], (None, None))[0], hit[1]


def _conj(q):
    return np.array([q[0], -q[1], -q[2], -q[3]])


class _Ground:
    """Stands for the floor in touches()."""

    id = 0
    kind = "fixed"

    def __repr__(self) -> str:
        return "<ground>"


GROUND = _Ground()
