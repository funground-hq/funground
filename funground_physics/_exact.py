"""Arithmetic that gives the same bits on every computer (ADR-0017, Sprint 5).

The physics engines are deterministic, but the numbers we hand them must be too. Two things are not:
- the platform's maths library: `math.sin` and `math.cos` come from glibc natively and from musl in Pyodide, and
  they may round differently in the last bit (they do at 63 degrees);
- small numpy products: `np.dot`, `@` and `np.linalg.norm` may go through BLAS, which may fuse a multiply and
  an add into one rounding (FMA) on one machine and not on another.

IEEE 754 requires + - * / and sqrt to be correctly rounded, so they are the same everywhere. Everything here is
built from them, in plain Python (which never fuses operations). Pure Python: the 2D core may use it (ADR-0014).
"""
from __future__ import annotations

import math
import struct

_TO_RADIANS = math.pi / 180

# fdlibm's kernels for |x| <= pi/4 (Sun Microsystems, freely redistributable): only + and *, so deterministic.
_S1, _S2, _S3 = -1.66666666666666324348e-01, 8.33333333332248946124e-03, -1.98412698298579493134e-04
_S4, _S5, _S6 = 2.75573137070700676789e-06, -2.50507602534068634195e-08, 1.58969099521155010221e-10
_C1, _C2, _C3 = 4.16666666666666019037e-02, -1.38888888888741095749e-03, 2.48015872894767294178e-05
_C4, _C5, _C6 = -2.75573143513906633035e-07, 2.08757232129817482790e-09, -1.13596475577881948265e-11


def _sin_kernel(x: float) -> float:
    z = x * x
    v = z * x
    r = _S2 + z * (_S3 + z * (_S4 + z * (_S5 + z * _S6)))
    return x + v * (_S1 + z * r)


def _cos_kernel(x: float) -> float:
    z = x * x
    r = z * (_C1 + z * (_C2 + z * (_C3 + z * (_C4 + z * (_C5 + z * _C6)))))
    ax = abs(x)
    if ax < 0.3:
        return 1.0 - (0.5 * z - z * r)
    if ax > 0.78125:
        qx = 0.28125
    else:                                   # x/4 with the low 32 bits of its mantissa cleared, as fdlibm does
        high = (struct.unpack("<q", struct.pack("<d", ax))[0] >> 32) - 0x00200000
        qx = struct.unpack("<d", struct.pack("<q", high << 32))[0]
    hz = 0.5 * z - qx
    return (1.0 - qx) - (hz - z * r)


def cos_sin_degrees(degrees: float) -> tuple[float, float]:
    """(cos, sin) of an angle in degrees, the same bits everywhere; exact at multiples of 90 degrees."""
    d = math.fmod(float(degrees), 360.0)             # fmod is exact
    quarter = round(d / 90.0)
    x = (d - quarter * 90.0) * _TO_RADIANS           # now |x| <= pi/4
    c, s = _cos_kernel(x), _sin_kernel(x)
    q = quarter % 4
    if q == 0:
        return c, s
    if q == 1:
        return -s, c
    if q == 2:
        return -c, -s
    return s, -c


def dot(a, b) -> float:
    return float(a[0]) * float(b[0]) + float(a[1]) * float(b[1]) + float(a[2]) * float(b[2])


def norm(a) -> float:
    return math.sqrt(sum(float(v) * float(v) for v in a))


def cross(a, b) -> tuple[float, float, float]:
    a0, a1, a2 = (float(v) for v in a)
    b0, b1, b2 = (float(v) for v in b)
    return a1 * b2 - a2 * b1, a2 * b0 - a0 * b2, a0 * b1 - a1 * b0


def mat_vec(m, v) -> tuple[float, float, float]:
    """A 3 x 3 matrix (rows) times a vector."""
    return tuple(dot(row, v) for row in m)
