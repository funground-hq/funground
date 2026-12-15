# Roadmap and open questions

What is done, what is next, and what needs someone's decision. Items marked **decide** need the maintainer (or
a discussion with the Manifold session); the rest are engineering.

## Where things stand

```
                      done                      prototype / partial            not started
 2D engine     ████████████████████████
 2D browser    ███████████████████              (runner + phone unchecked)
 3D engine     ████████████████████             (no 3D drag, no concave)
 3D IR         ██████████████                   (not yet agreed with Manifold)
 3D renderers  ██████████  numpy only                                         three.js, GPU
 3D browser    ████        spike                                              
 learning      ██████████████████               (Reach3D hard for CEM)
 docs          ████████████████
```

## Next steps

### Short (engineering)

1. **3D mouse drag.** `World3D` has `body_at` and a `_drag` slot but no drag yet; a MuJoCo equivalent of the
   mouse joint (a soft weld to a mocap body, or `xfrc_applied` towards the pointer ray) would make 3D scenes as
   playable as 2D ones.
2. **3D `twist` inertia.** It uses mass × 0.01 m²; use the body's inertia
   (`body_inertia` in the model) so twist means degrees/s² for every shape.
3. **Interpolated drawing.** Draw bodies between the last two steps by the accumulator's leftover fraction;
   smoother on high-refresh screens.
4. **Learnability of Reach3D.** Linear CEM gets part of the way; a hand controller using the same observation
   reaches within 8 cm. Try shaping (reward progress), more generations, or present it as the "use a real
   library via `as_gymnasium()`" example.

### Medium

1. **A three.js renderer for the 3D IR** in the browser: Pyodide worker → `OffscreenCanvas` → WebGL. Meshes
   cross once per key; each frame sends one float array of instance poses. Measure on a mid-range phone.
2. **A desktop GPU renderer** (pygfx/wgpu or moderngl) consuming the same IR, for scenes beyond a few thousand
   triangles (the numpy renderer takes 30–40 ms a frame for small scenes).
3. **MuJoCo in the browser**: finish whichever route the spike recommends ([wasm.md](wasm.md)).
4. **Concave meshes.** MuJoCo collides meshes as convex hulls. Options: convex decomposition (CoACD) at load
    time, MuJoCo SDF plugins, or **Rapier** (collides triangle meshes; official WASM ≈ 0.85 MB Brotli; Python
    binding is alpha). A bake-off on one scene (a printed cup, a hinged arm) should decide.
5. **2D extras learners ask for:** soft bodies (rings of small bodies joined by springs, as a helper),
    breakable joints (`joint.force` exists; add a `breaks_at`), one-way platforms, conveyor belts (Box2D v3
    *tangent speed*), particles.
6. **More environments** and an `examples/` gallery per environment; a trained-policy zoo (small JSON files).

## Open questions (decide)

| Question | Options | Notes |
|---|---|---|
| **The 3D IR, shared with the Manifold work** | adopt `three/_scene.py` as funground's 3D IR / merge with the Manifold session's / keep separate | Decide before either side builds a viewer. Proposed shape: retained meshes by content key + small per-frame ops. |
| **Integration into funground** | stay separate (`funground_physics`) / a stub `funground/physics/__init__.py` like `funground/ml` | A core change; keeps funground's own dependency list unchanged either way. |
| **`f.delta_time` while recording** | funground uses 1/fps when headless or recording | Today headless `delta_time` is wall time; every physics or animation sketch records in slow motion. |
| **The prerelease pin** | keep `box2d-python==3.2.0rc1` until 3.2.0; then relax to `~=3.2` | Re-run determinism and WASM checks on upgrade. |
| **Which 3D engine long-term** | MuJoCo (creatures, RL) / Rapier (concave play) / both behind the adapter | Depends on whether learners mostly drop printed objects or build jointed creatures. |
| **Phones** | measure Box2D + funground-web on a mid-range Android and iPhone | Box2D is cheap; drawing and Pyodide boot are the likely costs. |
| **Records** | write decisions into Lekhagar | Lekhagar was not reachable from this work; [decisions.md](decisions.md) is ready to copy. |
| **Python floor** | 3.12 (box2d-python) vs funground's 3.11 | Fine while separate; matters if merged. |

## Risks

- **A prerelease binding** could change its API before 3.2.0. Mitigation: the adapter is one file; the tests
  cover every function it exposes.
- **MuJoCo in Pyodide may not build** cleanly (C++, large). Mitigation: the JS route needs only a new adapter.
- **Painter's sorting** misorders large crossing triangles. Mitigation: GPU renderers with depth buffers; the
  numpy one is the reference for tests and thumbnails.

## In short

- Fix the 3D hash, recording, drag and twist next.
- Then renderers (three.js, GPU) on the shared 3D IR, and MuJoCo in the browser.
- Decide: the shared IR, funground integration, `delta_time` when recording, the long-term 3D engine.
