# ADR-0012: Scripted 3D bodies are mocap bodies

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D12 in the old `docs/developer/decisions.md` |

**Context.** Games need bodies moved by code that push others but are not pushed (a moving platform, a target).
Box2D calls them kinematic. MuJoCo's equivalent is a *mocap* body (motion-capture: its pose is set from data).

**Decision.** `scripted=True` makes a mocap body; `move_to` writes `mocap_pos/quat`.
