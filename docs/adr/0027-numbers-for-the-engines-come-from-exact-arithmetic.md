# ADR-0027: Numbers we give the engines come from exact arithmetic, not the platform's maths library

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-16 |
| Sprint | 5 |
| Story / design | found in FP-61 ([DD-004](../design/DD-004-adding-bodies-without-a-rebuild.md)); extends ADR-0017 |

**Context.**
- ADR-0017 promises the same results everywhere, checked by `state_hash`. Native and Pyodide had matched in
  every scene so far.
- A new check in FP-61, a box added at 63°, gave different hashes. The cause was not FP-61 but the box's
  starting rotation: `math.cos(31.5°)` differs in the last bit between glibc (native Linux) and musl (Pyodide).
  The maths library's `sin`, `cos`, `atan2` and so on are not required to round the same way everywhere.
- A second risk of the same kind: `np.dot`, `@` and `np.linalg.norm` on small vectors may go through BLAS (an
  optimised maths library), which may fuse a multiply and an add into one rounding (FMA) on one machine and
  not on another.
- IEEE 754 requires `+ − × ÷` and `sqrt` to round correctly, so they are the same on every machine.

**Decision.**
- Every number we compute and hand to an engine comes from `funground_physics/_exact.py`, built only from
  `+ − × ÷` and `sqrt` in plain Python (which never fuses operations):
  - `cos_sin_degrees`: reduce exactly in degrees, then fdlibm's polynomial kernels
  - `dot`, `norm`, `cross` and `mat_vec` for small vectors
- It covers starting rotations, joint axes, capsule lengths, the twist torque and the 2D slider axis.
- Drawing, the camera and the mouse may keep using numpy and `math`: they do not change the physics.
- `test_the_same_bits_as_everywhere_else` pins a digest of 10,000 angles and 500 rotations. It is the same
  natively and in Pyodide, and CI checks it on Windows and macOS.

**Consequences.**
- The three Pyodide scenes (falling shapes, a cup, bodies added and removed) match native again, bit for bit.
- Every 3D `state_hash` changed once, because rotations are computed slightly differently (by about 1e-16).
- What we do not control: MuJoCo's own C code calls the C library's `sin` and `cos` (for example when it turns
  angular velocity into rotation). The scenes match today, but a future difference there would need a change
  upstream or a MuJoCo build with its own maths functions. Manifold's meshes come from its own trigonometry, so
  a mesh can differ in the last bits between platforms too.

**Alternatives.**
- **Round the angles to fewer digits:** that makes a difference rarer but cannot remove it.
- **Accept "nearly the same":** that gives up the cheap, exact check that found this bug, and RL experiments that
  must replay exactly.
