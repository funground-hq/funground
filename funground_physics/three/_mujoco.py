"""The MuJoCo adapter: the only module that imports `mujoco` (the provider boundary).

MuJoCo compiles a model once, with its bodies in a tree (each body inside its parent, joined by its joint). A
learner adds bodies and joins them in any order, so the 3D world keeps its own description (`_world3d.py`) and
this module builds the MuJoCo model from it: on the first step, and again when something is added. A rebuild
carries over every body's position and speed and every joint's angle, so a learner never notices.

Units are MuJoCo's: metres, kilograms, seconds, radians, z up.
"""
from __future__ import annotations

import hashlib
import math

import mujoco
import numpy as np

from ._math import pose_inverse, pose_mul, quat_rotate

GEOM = {"ball": mujoco.mjtGeom.mjGEOM_SPHERE, "box": mujoco.mjtGeom.mjGEOM_BOX,
        "capsule": mujoco.mjtGeom.mjGEOM_CAPSULE, "cylinder": mujoco.mjtGeom.mjGEOM_CYLINDER,
        "plane": mujoco.mjtGeom.mjGEOM_PLANE, "mesh": mujoco.mjtGeom.mjGEOM_MESH}
JOINT = {"hinge": mujoco.mjtJoint.mjJNT_HINGE, "slider": mujoco.mjtJoint.mjJNT_SLIDE,
         "ball": mujoco.mjtJoint.mjJNT_BALL}
WATER = 1000.0               # kg per cubic metre: a density of 1 floats


def bounce_solref(bounce: float):
    """MuJoCo has no restitution; a contact is a stiff spring with damping. Less damping bounces more:
    measured, rebound speed ~ exp(-damping / 50), so this damping gives roughly `bounce` back (0..1)."""
    if bounce <= 0:
        return None
    return [-20000.0, -50.0 * -math.log(min(bounce, 0.999))]


class Built:
    """A compiled model and its data, with the maps from the world's objects to MuJoCo's indices."""

    def __init__(self, model, data, body_ids, joint_ids, actuator_ids, geom_owner, mocap_ids) -> None:
        self.model = model
        self.data = data
        self.body_ids = body_ids             # world body -> MuJoCo body id
        self.joint_ids = joint_ids           # world joint -> MuJoCo joint id
        self.actuator_ids = actuator_ids     # world joint -> MuJoCo actuator id
        self.geom_owner = geom_owner         # MuJoCo geom id -> (world body or None, part)
        self.mocap_ids = mocap_ids           # scripted world body -> mocap index
        self.body_of_id = {v: k for k, v in body_ids.items()}


def build(world, substeps: int) -> Built:
    """Build and compile a MuJoCo model from the world's description."""
    spec = mujoco.MjSpec()
    spec.option.timestep = world.step_size / substeps
    spec.option.gravity = list(world._gravity)
    spec.option.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    spec.compiler.degree = False
    spec.visual.global_.offwidth = 640
    meshes: dict[str, str] = {}

    parent_joint = {}                                    # child body -> the joint that holds it
    for joint in world._joints:
        if joint.a in parent_joint:
            raise ValueError(f"{joint.a!r} is already joined to something; in 3D each body hangs from one "
                             "parent (make chains, not loops)")
        parent_joint[joint.a] = joint
    children: dict = {}
    for body in world._bodies:
        joint = parent_joint.get(body)
        parent = joint.b if joint is not None else None
        children.setdefault(parent, []).append(body)

    body_ids, joint_ids, specs_of = {}, {}, {}
    geom_names = []

    def add(body, parent_spec, parent_pose):
        joint = parent_joint.get(body)
        pos, quat = body._start_pos, body._start_quat
        rel_pos, rel_quat = pose_mul(*pose_inverse(*parent_pose), pos, quat)
        sb = parent_spec.add_body(name=f"b{body.id}", pos=list(rel_pos), quat=list(rel_quat))
        if body.kind == "scripted":
            sb.mocap = True
        elif joint is None and body.kind == "free":
            sb.add_freejoint(name=f"free{body.id}")
        elif joint is not None and joint.kind != "weld":
            local_point = quat_rotate(pose_inverse(pos, quat)[1], np.asarray(joint.point) - pos)
            local_axis = quat_rotate(pose_inverse(pos, quat)[1], joint.axis)
            sj = sb.add_joint(name=f"j{joint.id}", type=JOINT[joint.kind], pos=list(local_point),
                              axis=list(local_axis))
            if joint.limits is not None:
                lo, hi = joint.limits
                scale = math.radians(1) if joint.kind == "hinge" else 1.0
                sj.limited = mujoco.mjtLimited.mjLIMITED_TRUE
                sj.range = [lo * scale, hi * scale]
            sj.damping = [joint.damping, 0.0, 0.0]          # MuJoCo 4: linear, then higher-order terms
            sj.armature = 0.01
        for k, part in enumerate(body.parts):
            g = _add_geom(spec, sb, part, meshes)
            g.name = f"g{body.id}_{k}"
            geom_names.append((g.name, body, part))
        body_ids[body] = None
        specs_of[body] = sb
        for child in children.get(body, []):
            add(child, sb, (pos, quat))

    for part_index, part in enumerate(world._ground_parts):
        g = _add_geom(spec, spec.worldbody, part, meshes)
        g.name = f"ground{part_index}"
        geom_names.append((g.name, None, part))
    for body in children.get(None, []):
        add(body, spec.worldbody, (np.zeros(3), np.array([1.0, 0, 0, 0])))

    for joint in world._joints:
        if joint.motor is None or joint.kind not in ("hinge", "slider"):
            continue
        act = spec.add_actuator(name=f"a{joint.id}", target=f"j{joint.id}", trntype=mujoco.mjtTrn.mjTRN_JOINT)
        # strength is the most force (newtons) or torque (newton-metres) the motor may use, as in 2D; the servos
        # are stiff, and that limit is what a learner feels.
        if joint.motor == "speed":
            act.set_to_velocity(kv=max(joint.strength, 1e-3) * 20)
        elif joint.motor == "angle":
            act.set_to_position(kp=max(joint.strength, 1e-3) * 20, dampratio=1.0)
        else:
            act.set_to_motor()
            act.ctrllimited = mujoco.mjtLimited.mjLIMITED_TRUE
            act.ctrlrange = [-joint.strength, joint.strength]
        act.forcelimited = mujoco.mjtLimited.mjLIMITED_TRUE
        act.forcerange = [-joint.strength, joint.strength]

    model = spec.compile()
    data = mujoco.MjData(model)
    built_spec = spec
    for body in list(body_ids):
        body_ids[body] = model.body(f"b{body.id}").id
    for joint in world._joints:
        if joint.kind != "weld":
            joint_ids[joint] = model.joint(f"j{joint.id}").id
    actuator_ids = {j: model.actuator(f"a{j.id}").id for j in world._joints
                    if j.motor is not None and j.kind in ("hinge", "slider")}
    geom_owner = {model.geom(name).id: (body, part) for name, body, part in geom_names}
    mocap_ids = {b: int(model.body_mocapid[body_ids[b]]) for b in body_ids if b.kind == "scripted"}
    mujoco.mj_forward(model, data)
    built = Built(model, data, body_ids, joint_ids, actuator_ids, geom_owner, mocap_ids)
    built.spec = built_spec                  # kept for measuring and for incremental changes (FP-61)
    return built


def _add_geom(spec, parent, part, meshes):
    kind = part.kind
    args = dict(type=GEOM[kind], pos=list(part.position), quat=list(part.quat),
                rgba=[*part.color[:3], part.color[3]], friction=[part.friction, 0.005, 0.0001],
                density=part.density * WATER)
    if kind == "ball":
        args["size"] = [part.size[0] / 2, 0, 0]
    elif kind == "box":
        args["size"] = [s / 2 for s in part.size]
    elif kind in ("capsule", "cylinder"):
        args["size"] = [part.size[1] / 2, part.size[0] / 2, 0]      # radius, half length (along local z)
    elif kind == "plane":
        args["size"] = [part.size[0] / 2, part.size[0] / 2, 0.1]
    elif kind == "mesh":
        name = meshes.get(part.mesh.key)
        if name is None:
            name = f"m{len(meshes)}"
            meshes[part.mesh.key] = name
            spec.add_mesh(name=name, uservert=part.mesh.vertices.reshape(-1).tolist(),
                          userface=part.mesh.triangles.reshape(-1).tolist())
        args["meshname"] = name
    g = parent.add_geom(**args)
    if not part.collide:                     # drawn only: no contacts, no mass
        g.contype = 0
        g.conaffinity = 0
        g.group = 1
    solref = bounce_solref(part.bounce)
    if solref is not None:
        g.solref = solref
        g.solimp = [0.99, 0.99, 0.001, 0.5, 2]
    return g


# ---- running and reading the model

def step(built: Built, substeps: int) -> None:
    for _ in range(substeps):
        mujoco.mj_step(built.model, built.data)


def body_pose(built: Built, body) -> tuple[np.ndarray, np.ndarray]:
    i = built.body_ids[body]
    return built.data.xpos[i].copy(), built.data.xquat[i].copy()


def body_velocity(built: Built, body) -> tuple[np.ndarray, np.ndarray]:
    """(linear, angular) in the world frame."""
    out = np.zeros(6)
    mujoco.mj_objectVelocity(built.model, built.data, mujoco.mjtObj.mjOBJ_BODY, built.body_ids[body], out, 0)
    return out[3:].copy(), out[:3].copy()


def _free_adr(built: Built, body) -> tuple[int, int] | None:
    i = built.body_ids[body]
    if built.model.body_jntnum[i] != 1:
        return None
    j = built.model.body_jntadr[i]
    if built.model.jnt_type[j] != mujoco.mjtJoint.mjJNT_FREE:
        return None
    return built.model.jnt_qposadr[j], built.model.jnt_dofadr[j]


def set_body_pose(built: Built, body, pos, quat, forward: bool = True) -> None:
    """forward=False leaves the derived quantities stale: for setting many bodies, then forward() once."""
    if body in built.mocap_ids:
        k = built.mocap_ids[body]
        built.data.mocap_pos[k] = pos
        built.data.mocap_quat[k] = quat
        return
    adr = _free_adr(built, body)
    if adr is None:
        raise ValueError("only a free body (one not joined to anything) can be moved directly")
    q, _ = adr
    built.data.qpos[q:q + 3] = pos
    built.data.qpos[q + 3:q + 7] = quat
    if forward:
        mujoco.mj_forward(built.model, built.data)


def set_body_velocity(built: Built, body, linear, angular, forward: bool = True) -> None:
    adr = _free_adr(built, body)
    if adr is None:
        raise ValueError("only a free body (one not joined to anything) can be given a velocity directly")
    q, d = adr
    built.data.qvel[d:d + 3] = linear
    quat = built.data.qpos[q + 3:q + 7]
    built.data.qvel[d + 3:d + 6] = quat_rotate(np.array([quat[0], -quat[1], -quat[2], -quat[3]]), angular)
    if forward:
        mujoco.mj_forward(built.model, built.data)


def apply_force(built: Built, body, force, torque) -> None:
    """A force (newtons) at the body's centre of mass and a torque, both in the world frame, for the next step."""
    i = built.body_ids[body]
    built.data.xfrc_applied[i, :3] += force
    built.data.xfrc_applied[i, 3:] += torque


def apply_force_at(built: Built, body, force, point) -> None:
    i = built.body_ids[body]
    torque = np.cross(np.asarray(point) - built.data.xipos[i], force)
    built.data.xfrc_applied[i, :3] += force
    built.data.xfrc_applied[i, 3:] += torque


def clear_forces(built: Built) -> None:
    built.data.xfrc_applied[:] = 0


def mass(built: Built, body) -> float:
    return float(built.model.body_mass[built.body_ids[body]])


def inertia(built: Built, body) -> np.ndarray:
    """The body's rotational inertia about its centre of mass, as a 3x3 matrix in the world frame (kg m^2).

    MuJoCo stores it as three principal moments in the body's inertial frame; ximat turns that frame into the
    world's: I_world = R diag(I) R^T.
    """
    i = built.body_ids[body]
    rotation = built.data.ximat[i].reshape(3, 3)
    return rotation @ np.diag(built.model.body_inertia[i]) @ rotation.T


def subtree_mass(built: Built, body) -> float:
    return float(built.model.body_subtreemass[built.body_ids[body]])


def joint_state(built: Built, joint) -> tuple[float, float]:
    j = built.joint_ids[joint]
    return (float(built.data.qpos[built.model.jnt_qposadr[j]]), float(built.data.qvel[built.model.jnt_dofadr[j]]))


def set_joint_state(built: Built, joint, position: float, speed: float) -> None:
    j = built.joint_ids[joint]
    built.data.qpos[built.model.jnt_qposadr[j]] = position
    built.data.qvel[built.model.jnt_dofadr[j]] = speed


def set_control(built: Built, joint, value: float) -> None:
    built.data.ctrl[built.actuator_ids[joint]] = value


def actuator_force(built: Built, joint) -> float:
    return float(built.data.actuator_force[built.actuator_ids[joint]])


def contacts(built: Built) -> list[tuple[int, int]]:
    """The pairs of geoms in contact now."""
    d = built.data
    return [(int(d.contact[i].geom1), int(d.contact[i].geom2)) for i in range(d.ncon)]


def geoms(built: Built):
    """For drawing: every geom's type, size, position, rotation matrix, colour and mesh data id."""
    m, d = built.model, built.data
    return m.geom_type, m.geom_size, d.geom_xpos, d.geom_xmat, m.geom_rgba, m.geom_dataid, m.geom_rbound


def mesh_data(built: Built, mesh_id: int) -> tuple[np.ndarray, np.ndarray]:
    """A mesh's vertices and triangles as MuJoCo compiled them (moved to its centre of mass)."""
    m = built.model
    va, vn = m.mesh_vertadr[mesh_id], m.mesh_vertnum[mesh_id]
    fa, fn = m.mesh_faceadr[mesh_id], m.mesh_facenum[mesh_id]
    return m.mesh_vert[va:va + vn].copy(), m.mesh_face[fa:fa + fn].copy()


def ray(built: Built, origin, direction, exclude_ground: bool = False) -> tuple[int, float] | None:
    """The first geom along a ray, and the distance to it (in lengths of `direction`), or None."""
    geomid = np.array([-1], dtype=np.int32)
    dist = mujoco.mj_ray(built.model, built.data, np.asarray(origin, dtype=float), np.asarray(direction, dtype=float),
                         None, not exclude_ground, -1, geomid)
    if geomid[0] < 0 or dist < 0:
        return None
    return int(geomid[0]), float(dist)


def forward(built: Built) -> None:
    """Recompute everything that follows from the state (positions of geoms, velocities) after setting it."""
    mujoco.mj_forward(built.model, built.data)


def time(built: Built) -> float:
    return float(built.data.time)


def state_hash(built: Built) -> int:
    # A stable digest, not hash(): Python salts hash() for bytes differently in every process, so its value could
    # not be compared between runs or machines.
    d = built.data
    digest = hashlib.blake2b(d.qpos.tobytes() + d.qvel.tobytes(), digest_size=8).digest()
    return int.from_bytes(digest, "little")


def set_gravity(built: Built, gravity) -> None:
    built.model.opt.gravity[:] = gravity


def is_free(built: Built, body) -> bool:
    return _free_adr(built, body) is not None
