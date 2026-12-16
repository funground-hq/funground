# ADR-0003: Fixed step, accumulator, at most 8 steps a frame

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D3 in the old `docs/developer/decisions.md` |

**Context.** Physics engines are stable and reproducible only with a fixed time step; frames are not regular.

**Decision.** `update()` adds `f.delta_time × speed` to an accumulator and takes as many `step_size` (1/60 s)
steps as fit; the remainder waits. The accumulator is capped at `MAX_STEPS_PER_UPDATE` (8) steps, so a long
pause (a dragged window, a background tab) is dropped, not replayed in a burst. `step()` takes exactly one step,
paused or not, for stepping frame by frame. `running = False` pauses; `speed` gives slow motion.

**Consequences.** Results depend only on the number of steps, not on frame rate. At under 7.5 fps the
simulation runs slower than real time (by design). Sub-step interpolation for drawing is not done (a possible
smoothing improvement on 144 Hz screens).

**Alternatives.** Variable step (`step(delta_time)`): simple, but non-deterministic and unstable when a frame
is slow.
