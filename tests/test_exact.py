"""The arithmetic that gives the same bits everywhere (funground_physics/_exact.py, ADR-0017)."""
import math

import pytest

from funground_physics._exact import cos_sin_degrees, cross, dot, mat_vec, norm


def test_cos_sin_degrees_is_accurate():
    worst = 0.0
    for k in range(-7200, 7201):
        d = k * 0.137
        c, s = cos_sin_degrees(d)
        # The reference reduces to one turn first, as cos_sin_degrees does: math.radians(-984.48) would round
        # away more than either function's error.
        r = math.radians(math.fmod(d, 360.0))
        worst = max(worst, abs(c - math.cos(r)), abs(s - math.sin(r)))
    assert worst < 6e-16                       # a few of the last bits of the library's answer


def test_cos_sin_degrees_is_exact_where_it_should_be():
    assert cos_sin_degrees(0) == (1.0, 0.0)
    assert cos_sin_degrees(90) == (0.0, 1.0) or cos_sin_degrees(90) == (-0.0, 1.0)
    assert cos_sin_degrees(180) == (-1.0, 0.0) or cos_sin_degrees(180) == (-1.0, -0.0)
    assert cos_sin_degrees(-90)[1] == -1.0
    assert cos_sin_degrees(720 + 30) == cos_sin_degrees(30)
    c, s = cos_sin_degrees(30)
    assert s == pytest.approx(0.5, abs=1e-16)


def test_small_vector_helpers():
    assert dot((1, 2, 3), (4, 5, 6)) == 32.0
    assert norm((3, 4, 12)) == 13.0
    assert cross((1, 0, 0), (0, 1, 0)) == (0.0, 0.0, 1.0)
    assert mat_vec([(0, -1, 0), (1, 0, 0), (0, 0, 1)], (1, 2, 3)) == (-2.0, 1.0, 3.0)


def test_rotations_do_not_use_the_platform_trig(monkeypatch):
    pytest.importorskip("numpy")
    from funground_physics.three import _math

    def refuse(*_):
        raise AssertionError("the platform's sin/cos may differ between computers")
    monkeypatch.setattr(math, "sin", refuse)
    monkeypatch.setattr(math, "cos", refuse)
    q = _math.quat_from_euler(63, 20, -110)
    assert _math.norm(q) == pytest.approx(1.0, abs=1e-15)


def test_the_same_bits_as_everywhere_else():
    # A digest of 10000 angles and 500 rotations. The same value came from x86_64 Linux (Python 3.13) and
    # wasm32 Pyodide (Python 3.14); the CI matrix checks Windows and macOS against it. If it changes, results
    # change on every platform: say so in the change.
    import hashlib
    import struct
    np = pytest.importorskip("numpy")
    from funground_physics.three._math import quat_from_euler
    h = hashlib.blake2b(digest_size=8)
    for k in range(10000):
        h.update(struct.pack("<dd", *cos_sin_degrees(k * 0.0731 - 365.0)))
    for k in range(500):
        h.update(np.asarray(quat_from_euler(k * 1.7, -k * 0.9, k * 2.3), dtype="<f8").tobytes())
    assert h.hexdigest() == "dccf894212bf6a40"
