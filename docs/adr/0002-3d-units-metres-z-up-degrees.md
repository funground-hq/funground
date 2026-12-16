# ADR-0002: 3D units: metres, z up, degrees

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D2 in the old `docs/developer/decisions.md` |

**Context.** 3D has no pixel. MuJoCo, 3D printing (and Manifold, STL, 3MF) all use z up.

**Decision.** Metres, kilograms, seconds; z up, ground at z = 0; rotations as (around x, around y, around z) in
degrees, applied x then y then z; the camera is an `Eye` described as people do (target, distance, around, above).

**Consequences.** A printed part modelled in millimetres needs scaling by 0.001. 2D and 3D units differ, which
is honest: they are different worlds.

**Alternatives.** y up (three.js, glTF): it would match the browser renderer but fight MuJoCo and printing.
A renderer converts axes cheaply; physics should not.
