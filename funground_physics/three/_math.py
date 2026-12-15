"""Rotations for the 3D world: degrees for people, quaternions for the engine, matrices for drawing.

Conventions (the same as MuJoCo's and 3D printing's): metres, z up, right-handed. A quaternion is (w, x, y, z).
Euler angles are (around x, around y, around z) in degrees, applied in that order (roll, pitch, yaw).
"""
from __future__ import annotations

import math

import numpy as np


def quat_from_euler(rx: float, ry: float, rz: float) -> np.ndarray:
    """Turn about x, then y, then z (all in degrees, about the world's fixed axes)."""
    qx = quat_from_axis_angle((1, 0, 0), rx)
    qy = quat_from_axis_angle((0, 1, 0), ry)
    qz = quat_from_axis_angle((0, 0, 1), rz)
    return quat_mul(qz, quat_mul(qy, qx))


def quat_from_axis_angle(axis, degrees: float) -> np.ndarray:
    a = np.asarray(axis, dtype=float)
    n = np.linalg.norm(a)
    if n == 0:
        raise ValueError("an axis must not be (0, 0, 0)")
    half = math.radians(degrees) / 2
    return np.concatenate(([math.cos(half)], a / n * math.sin(half)))


def quat_mul(a, b) -> np.ndarray:
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return np.array([w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
                     w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
                     w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2])


def quat_conj(q) -> np.ndarray:
    return np.array([q[0], -q[1], -q[2], -q[3]])


def quat_rotate(q, v) -> np.ndarray:
    return quat_to_matrix(q) @ np.asarray(v, dtype=float)


def quat_to_matrix(q) -> np.ndarray:
    w, x, y, z = np.asarray(q, dtype=float) / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def euler_from_quat(q) -> tuple[float, float, float]:
    """The (rx, ry, rz) in degrees that quat_from_euler would turn into q."""
    w, x, y, z = np.asarray(q, dtype=float) / np.linalg.norm(q)
    rx = math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y))
    s = max(-1.0, min(1.0, 2 * (w * y - z * x)))
    ry = math.asin(s)
    rz = math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
    return math.degrees(rx), math.degrees(ry), math.degrees(rz)


def pose_inverse(pos, quat) -> tuple[np.ndarray, np.ndarray]:
    qi = quat_conj(quat)
    return -quat_rotate(qi, pos), qi


def pose_mul(pos_a, quat_a, pos_b, quat_b) -> tuple[np.ndarray, np.ndarray]:
    """Pose b given in a's frame, expressed in the frame a is given in."""
    return np.asarray(pos_a, dtype=float) + quat_rotate(quat_a, pos_b), quat_mul(quat_a, quat_b)


def quat_between(u, v) -> np.ndarray:
    """The shortest rotation taking direction u to direction v."""
    u = np.asarray(u, dtype=float) / np.linalg.norm(u)
    v = np.asarray(v, dtype=float) / np.linalg.norm(v)
    d = float(np.dot(u, v))
    if d > 1 - 1e-12:
        return np.array([1.0, 0, 0, 0])
    if d < -1 + 1e-12:
        other = np.array([1.0, 0, 0]) if abs(u[0]) < 0.9 else np.array([0, 1.0, 0])
        axis = np.cross(u, other)
        return np.concatenate(([0.0], axis / np.linalg.norm(axis)))
    axis = np.cross(u, v)
    q = np.concatenate(([1 + d], axis))
    return q / np.linalg.norm(q)
