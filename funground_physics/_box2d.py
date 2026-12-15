"""The Box2D adapter: the only module that imports `box2d` (the provider boundary, as in funground).

It speaks Box2D's units (metres, kilograms, seconds, radians, y up). Everything the learner sees, in pixels,
degrees and y down, is converted in `_world2d.py`, which never imports box2d. Swapping the engine, or its
binding, means rewriting this file only.
"""
from __future__ import annotations

from dataclasses import dataclass

import box2d

SUBSTEPS = 4                       # Box2D v3's usual trade of speed for accuracy


@dataclass(frozen=True, slots=True)
class Material:
    density: float                 # kg per square metre
    friction: float                # 0 slides, about 1 grips
    bounce: float                  # restitution: 0 stops dead, 1 bounces back as high


class Engine:
    """One Box2D world, in Box2D's own units."""

    def __init__(self, gravity: tuple[float, float]) -> None:
        self.native = box2d.World(gravity=gravity)

    def step(self, dt: float) -> None:
        self.native.step(dt, SUBSTEPS)

    def add_circle(self, kind: str, x: float, y: float, angle: float, radius: float, material: Material):
        return (self._builder(kind, x, y, angle)
                .circle(radius, density=material.density, friction=material.friction,
                        restitution=material.bounce, enable_contact_events=True)
                .build())

    def add_box(self, kind: str, x: float, y: float, angle: float, width: float, height: float,
                material: Material):
        return (self._builder(kind, x, y, angle)
                .box(width, height, density=material.density, friction=material.friction,
                     restitution=material.bounce, enable_contact_events=True)
                .build())

    def _builder(self, kind: str, x: float, y: float, angle: float):
        builder = self.native.new_body()
        builder = {"dynamic": builder.dynamic, "static": builder.static, "kinematic": builder.kinematic}[kind]()
        return builder.position(x, y).rotation(angle)

    def remove(self, body) -> None:
        body.destroy()

    def touches_begun(self) -> list[tuple[object, object]]:
        """The pairs of native bodies that began to touch in the last step."""
        return [(event.shape_a.body, event.shape_b.body) for event in self.native.get_contact_events().begin]

    def state_hash(self) -> int:
        return self.native.state_hash


# Reading and writing one native body. Kept here so _world2d never touches a box2d object's attributes.

def get_pose(body) -> tuple[float, float, float]:
    p = body.position
    return p.x, p.y, body.rotation


def set_pose(body, x: float, y: float, angle: float) -> None:
    body.position = (x, y)
    body.rotation = angle


def get_velocity(body) -> tuple[float, float]:
    v = body.linear_velocity
    return v.x, v.y


def set_velocity(body, vx: float, vy: float, spin: float) -> None:
    body.linear_velocity = (vx, vy)
    body.angular_velocity = spin


def get_spin(body) -> float:
    return body.angular_velocity


def push(body, ix: float, iy: float) -> None:
    body.apply_linear_impulse((ix, iy), body.world_center, True)


def wake(body) -> None:
    body.awake = True


def get_mass(body) -> float:
    return body.mass


def contains(body, point: tuple[float, float]) -> bool:
    return any(shape.test_point(point) for shape in body.shapes)
