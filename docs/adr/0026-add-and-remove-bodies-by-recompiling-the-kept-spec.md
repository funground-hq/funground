# ADR-0026: Add and remove free bodies by recompiling the kept MjSpec

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-16 |
| Sprint | 5 |
| Story / design | FP-61, [DD-004](../design/DD-004-adding-bodies-without-a-rebuild.md) |

**Context.**
- ADR-0007 rebuilds the MuJoCo model from the world's description on every change. That is simple and always
  right, but adding a shape to a 40-body world took about 20 ms in the browser: a visible hitch.
- Measured: MuJoCo's own compile is about a tenth of that; the rest was Python, including a copy of the state
  that ran a full `mj_forward` twice per body.
- MuJoCo 4's `MjSpec.recompile(model, data)` compiles a changed spec and carries the state across.

**Decision.**
- Keep the spec after each build.
- When the only changes since the last build are free bodies (no joints) added or removed, edit the kept
  spec and `recompile`. Otherwise rebuild fully, as ADR-0007 says.
- Both paths copy the state exactly (raw `qpos`/`qvel`) and reset the same things (warm start, controls, time),
  so they give bit-identical results.
- A switch, `World._incremental`, turns the incremental path off.

**Consequences.**
- Adding or removing a shape costs about 2.5 ms instead of 14.5 ms for 40 bodies in Pyodide (DD-004).
- There are two build paths. `test_incremental_and_full_rebuilds_agree` holds them to the same `state_hash`.
- A deleted body's mesh asset stays in the spec until the next full rebuild: memory only, no effect on physics.
- ADR-0007 still describes the model of the world. This ADR adds a faster way to apply the commonest change.

**Alternatives.**
- **Only fix the copy:** 14.5 ms, still a hitch on a phone.
- **A pool of parked bodies:** no compile at all, but each slot's shape is fixed, and parked bodies cost every
  step.
- **Replace ADR-0007 with fully incremental editing:** every kind of change would need its own code path and
  test. Not worth it for changes that happen once, like joints and the ground.
