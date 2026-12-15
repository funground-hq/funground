"""The 3D scene description (the 3D "IR"): what to draw, as plain data, for any renderer.

funground's 2D drawing is an IR of frozen draw ops that a renderer replays. 3D keeps that idea with one change:
meshes are large, so they are *resources*, sent once and named by their content hash; each frame then lists
small *ops* that place them. A physics frame is a list of Instances whose positions and rotations changed.

    Scene.meshes   {key: Mesh}                    retained: sent to a renderer the first time it is named
    Frame.ops      Camera, Light, Instance, Segment, Shadow, ...   per frame, frozen and hashable

The same Frame can be drawn by the projection renderer here (into funground's 2D drawing, so on every platform
funground runs on), and by a GPU renderer (three.js in the browser, pygfx or moderngl on a computer) later.
Manifold solids, 3D physics bodies and hand-placed shapes all end up as the same Instances.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from ._mesh import Mesh

Vec3 = tuple[float, float, float]
Mat3 = tuple[float, float, float, float, float, float, float, float, float]      # row-major
Color = tuple[float, float, float, float]                                         # 0..1, with alpha


@dataclass(frozen=True, slots=True)
class Camera:
    eye: Vec3
    target: Vec3
    up: Vec3 = (0.0, 0.0, 1.0)
    fov: float = 45.0                     # vertical field of view, degrees


@dataclass(frozen=True, slots=True)
class Light:
    direction: Vec3 = (-0.35, 0.6, -1.0)  # the way the light travels: from above, over the default camera's shoulder
    ambient: float = 0.35                 # how bright a face turned away from the light still is, 0..1


@dataclass(frozen=True, slots=True)
class Instance:
    """One mesh, placed: position, rotation (a 3 x 3 matrix, row-major) and scale along its own axes."""
    mesh: str                             # the key of a Mesh in Scene.meshes
    position: Vec3
    rotation: Mat3
    scale: Vec3
    color: Color
    id: int = 0                           # which body or object it belongs to (for picking, for renderers)
    outline: bool = False
    layer: int = 1                        # 0: the floor, drawn before everything that stands on it


@dataclass(frozen=True, slots=True)
class Segment:
    """A line in space: a joint's axis, a force, a ray."""
    start: Vec3
    end: Vec3
    color: Color = (0.0, 0.0, 0.0, 1.0)
    width: float = 2.0                    # in pixels


@dataclass(frozen=True, slots=True)
class Shadow:
    """A soft blob on the ground under a body: cheap, and it shows how high things are."""
    position: Vec3                        # on the ground
    radius: float
    darkness: float = 0.25


Op = Camera | Light | Instance | Segment | Shadow


@dataclass
class Frame:
    ops: list = field(default_factory=list)

    def add(self, op) -> None:
        self.ops.append(op)

    def of(self, kind) -> list:
        return [op for op in self.ops if isinstance(op, kind)]


class Scene:
    """The meshes a frame's Instances name, kept between frames."""

    def __init__(self) -> None:
        self.meshes: dict[str, Mesh] = {}

    def keep(self, mesh: Mesh) -> str:
        self.meshes.setdefault(mesh.key, mesh)
        return mesh.key
