"""The Box2D adapter: the only module that imports `box2d` (the provider boundary, as in funground).

Everything here is in Box2D's own units: metres, kilograms, seconds, radians, y up. The learner's units (pixels,
degrees, y down) are converted in `_world2d.py`, which never imports box2d and never reads a box2d object's
attributes itself: it calls the functions here. Swapping the engine, or its binding, means rewriting this file.

The binding is box2d-python 3.2 (Box2D v3). Its objects keep their identity (a body that comes back in an event is
the same Python object that was built), which the world relies on to map native bodies back to its own.
"""
from __future__ import annotations

from dataclasses import dataclass

import gc

import box2d

SUBSTEPS = 4                       # Box2D v3's usual trade of speed for accuracy
MAX_POLYGON_POINTS = 8             # Box2D's B2_MAX_POLYGON_VERTICES
ALL_LAYERS = 0xFFFFFFFFFFFFFFFF


@dataclass(frozen=True, slots=True)
class Material:
    density: float                 # kg per square metre
    friction: float                # 0 slides, about 1 grips
    bounce: float                  # restitution: 0 stops dead, 1 bounces back as high


@dataclass(frozen=True, slots=True)
class Hit:
    body: object                   # the native body
    x: float
    y: float
    normal_x: float
    normal_y: float
    fraction: float                # how far along the ray, 0 to 1


MAX_WORLDS = 128                   # Box2D v3's B2_MAX_WORLDS


class Engine:
    """One Box2D world."""

    def __init__(self, gravity: tuple[float, float], substeps: int = SUBSTEPS) -> None:
        self.native = box2d.World(gravity=gravity)
        if not self.native.is_valid:
            # Box2D keeps at most 128 worlds alive, and the 129th comes back already invalid, without an error.
            # Worlds no longer used are freed by Python's cycle collector, which may not have run yet
            # (in Pyodide it runs less often): run it, and try once more.
            gc.collect()
            self.native = box2d.World(gravity=gravity)
            if not self.native.is_valid:
                raise RuntimeError(f"Box2D allows at most {MAX_WORLDS} worlds at once: call close() on worlds "
                                   "you no longer need")
        self.substeps = substeps
        self._anchor = None        # a static body at the origin, for joints fixed to the world

    def close(self) -> None:
        """Free the Box2D world now (it would otherwise wait for Python's garbage collector)."""
        self.native.destroy()

    @property
    def closed(self) -> bool:
        return not self.native.is_valid

    # ---- the world
    def step(self, dt: float) -> None:
        self.native.step(dt, self.substeps)

    def get_gravity(self) -> tuple[float, float]:
        g = self.native.gravity
        return g.x, g.y

    def set_gravity(self, x: float, y: float) -> None:
        self.native.gravity = (x, y)
        for body in self.native.bodies:            # a sleeping body would not notice
            if body.type != "static":
                body.awake = True

    def state_hash(self) -> int:
        return self.native.state_hash

    def explode(self, x: float, y: float, radius: float, strength: float) -> None:
        self.native.explode((x, y), radius=radius, impulse_per_length=strength)

    def anchor(self):
        """A static body for joints that hold something to the world itself."""
        if self._anchor is None:
            self._anchor = self.native.new_body().static().position(0, 0).build()
        return self._anchor

    # ---- bodies
    def new_body(self, kind: str, x: float, y: float, angle: float, bullet: bool = False):
        builder = self.native.new_body()
        builder = {"dynamic": builder.dynamic, "static": builder.static, "kinematic": builder.kinematic}[kind]()
        builder = builder.position(x, y).rotation(angle)
        if bullet:
            builder = builder.bullet()
        return builder.build()

    @staticmethod
    def _shape_args(material: Material, sensor: bool, category: int, mask: int) -> dict:
        args = dict(density=material.density, friction=material.friction, restitution=material.bounce,
                    enable_contact_events=not sensor, enable_sensor_events=True,
                    filter=box2d.CollisionFilter(category=category, mask=mask))
        if sensor:
            args["is_sensor"] = True
        return args

    def add_circle(self, body, radius: float, material: Material, sensor=False, category=1, mask=ALL_LAYERS,
                   centre=(0.0, 0.0)):
        return body.add_circle(radius, center=centre, **self._shape_args(material, sensor, category, mask))

    def add_box(self, body, width: float, height: float, material: Material, sensor=False, category=1,
                mask=ALL_LAYERS, centre=(0.0, 0.0), angle=0.0, radius=0.0):
        return body.add_box(width, height, radius=radius, offset=centre, angle=angle,
                            **self._shape_args(material, sensor, category, mask))

    def add_polygon(self, body, points, material: Material, sensor=False, category=1, mask=ALL_LAYERS):
        return body.add_polygon(points, **self._shape_args(material, sensor, category, mask))

    def add_capsule(self, body, p1, p2, radius: float, material: Material, sensor=False, category=1,
                    mask=ALL_LAYERS):
        return body.add_capsule(p1, p2, radius, **self._shape_args(material, sensor, category, mask))

    def add_segment(self, body, p1, p2, material: Material, category=1, mask=ALL_LAYERS):
        return body.add_segment(p1, p2, **self._shape_args(material, False, category, mask))

    def add_chain(self, body, points, loop: bool, material: Material, category=1, mask=ALL_LAYERS):
        return body.add_chain(points, loop=loop, friction=material.friction, restitution=material.bounce,
                              filter=box2d.CollisionFilter(category=category, mask=mask))

    def remove(self, thing) -> None:
        if thing.is_valid:
            thing.destroy()

    # ---- events and queries
    def touches_begun(self) -> list[tuple[object, object]]:
        """The pairs of native bodies that began to touch in the last step."""
        return [(e.shape_a.body, e.shape_b.body) for e in self.native.get_contact_events().begin]

    def sensed_begun(self) -> list[tuple[object, object]]:
        """(sensor body, visitor body) pairs that began to overlap in the last step."""
        return [(e.sensor.body, e.visitor.body) for e in self.native.get_sensor_events().begin]

    def ray(self, x1: float, y1: float, x2: float, y2: float, first_only: bool) -> list[Hit]:
        results = self.native.cast_ray((x1, y1), (x2 - x1, y2 - y1), first_hit_only=first_only)
        hits = [Hit(r.shape.body, r.point.x, r.point.y, r.normal.x, r.normal.y, r.fraction) for r in results]
        hits.sort(key=lambda h: h.fraction)
        return hits

    def bodies_in(self, x1: float, y1: float, x2: float, y2: float) -> list:
        shapes = self.native.query_aabb(box2d.AABB((min(x1, x2), min(y1, y2)), (max(x1, x2), max(y1, y2))))
        found = []
        for shape in shapes:
            if shape.body not in found:
                found.append(shape.body)
        return found

    # ---- joints
    # Box2D measures a joint's angle from `reference_angle` (b's angle less a's), which defaults to 0: two bodies
    # joined while turned would snap level, and limits would count from level. Joints here keep the angle the
    # bodies have when joined, so that is their reference.
    def hinge(self, a, b, x: float, y: float, collide: bool, **options):
        options.setdefault("reference_angle", _relative_angle(a, b))
        return self.native.add_revolute_joint(a, b, anchor=(x, y), collide_connected=collide, **options)

    def distance(self, a, b, ax: float, ay: float, bx: float, by: float, collide: bool, **options):
        return self.native.add_distance_joint(a, b, local_anchor_a=a.get_local_point((ax, ay)),
                                              local_anchor_b=b.get_local_point((bx, by)),
                                              collide_connected=collide, **options)

    def slider(self, a, b, x: float, y: float, axis: tuple[float, float], collide: bool, **options):
        options.setdefault("reference_angle", _relative_angle(a, b))
        return self.native.add_prismatic_joint(a, b, anchor=(x, y), axis=axis, collide_connected=collide, **options)

    def weld(self, a, b, x: float, y: float, collide: bool, **options):
        options.setdefault("reference_angle", _relative_angle(a, b))
        return self.native.add_weld_joint(a, b, anchor=(x, y), collide_connected=collide, **options)

    def wheel(self, a, b, x: float, y: float, axis: tuple[float, float], collide: bool, **options):
        return self.native.add_wheel_joint(a, b, anchor=(x, y), axis=axis, collide_connected=collide, **options)

    def mouse(self, body, x: float, y: float, max_force: float):
        return self.native.add_mouse_joint(body, (x, y), max_force=max_force, damping_ratio=0.7, hertz=5.0)


def _relative_angle(a, b) -> float:
    return b.rotation - a.rotation


# ---- reading and writing one native body (so _world2d never touches a box2d object's attributes)

def is_valid(thing) -> bool:
    return thing.is_valid


def get_pose(body) -> tuple[float, float, float]:
    p = body.position
    return p.x, p.y, body.rotation


def set_pose(body, x: float, y: float, angle: float) -> None:
    body.position = (x, y)
    body.rotation = angle
    body.awake = True


def get_velocity(body) -> tuple[float, float, float]:
    v = body.linear_velocity
    return v.x, v.y, body.angular_velocity


def set_velocity(body, vx: float, vy: float, spin: float) -> None:
    body.linear_velocity = (vx, vy)
    body.angular_velocity = spin
    body.awake = True


def push(body, ix: float, iy: float) -> None:
    body.apply_linear_impulse((ix, iy), None, True)


def apply_force(body, fx: float, fy: float) -> None:
    body.apply_force((fx, fy), None, True)


def apply_torque(body, torque: float) -> None:
    body.apply_torque(torque, True)


def get_mass(body) -> float:
    return body.mass


def get_inertia(body) -> float:
    return body.rotational_inertia


def set_awake(body, awake: bool) -> None:
    body.awake = awake


def is_awake(body) -> bool:
    return body.awake


def set_gravity_scale(body, scale: float) -> None:
    body.gravity_scale = scale


def get_gravity_scale(body) -> float:
    return body.gravity_scale


def set_damping(body, linear: float, angular: float) -> None:
    body.linear_damping = linear
    body.angular_damping = angular


def get_damping(body) -> tuple[float, float]:
    return body.linear_damping, body.angular_damping


def lock_rotation(body, locked: bool) -> None:
    body.lock_rotation = locked


def contains(body, x: float, y: float) -> bool:
    return any(shape.test_point((x, y)) for shape in body.shapes)


def set_material(body, density: float | None = None, friction: float | None = None, bounce: float | None = None) -> None:
    for shape in body.shapes:
        if density is not None:
            shape.density = density
        if friction is not None:
            shape.friction = friction
        if bounce is not None:
            shape.restitution = bounce
    for chain in body.chains:
        if friction is not None:
            chain.friction = friction
        if bounce is not None:
            chain.restitution = bounce
    if density is not None:
        body.update_mass_from_shapes()


def set_filter(body, category: int, mask: int) -> None:
    for shape in body.shapes:
        shape.filter = box2d.CollisionFilter(category=category, mask=mask)


def touching(body) -> list:
    """The native bodies this one touches now."""
    found = []
    for contact in body.contact_data:
        a, b = contact.shape_a.body, contact.shape_b.body
        other = b if a is body else a
        if other not in found:
            found.append(other)
    return found


def world_point(body, x: float, y: float) -> tuple[float, float]:
    p = body.get_world_point((x, y))
    return p.x, p.y


def world_vector(body, x: float, y: float) -> tuple[float, float]:
    p = body.get_world_vector((x, y))
    return p.x, p.y


# ---- joints

def joint_anchors(joint) -> tuple[tuple[float, float], tuple[float, float]]:
    a = joint.body_a.get_world_point(joint.local_anchor_a)
    b = joint.body_b.get_world_point(joint.local_anchor_b)
    return (a.x, a.y), (b.x, b.y)


def joint_get(joint, name: str):
    return getattr(joint, name)


def joint_set(joint, name: str, value) -> None:
    setattr(joint, name, value)
    joint.wake_bodies()


def joint_reaction(joint) -> tuple[float, float, float]:
    f = joint.constraint_force
    return f.x, f.y, joint.constraint_torque


def mouse_target(joint, x: float, y: float) -> None:
    joint.target = (x, y)
