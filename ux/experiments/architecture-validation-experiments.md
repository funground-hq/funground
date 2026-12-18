# FunGround architecture validation experiments

**Status:** Proposed  
**Audience:** FunGround maintainers and technical collaborators  
**Purpose:** Validate the emerging Solid, Physics, Circuits and shared-clock architecture through small, observable experiments. These are engineering experiments, not finished learner tutorials. Tutorial design can follow with other stakeholders.

## Recommendation at a glance

Run the experiments in this order:

1. **Design once, use everywhere** — validate the shared 3D mesh/resource contract.
2. **One clock, two worlds** — validate coordination between independent simulation domains.
3. **Electricity controls motion** — validate a real coupling between Circuits and Physics.

The first two are architecture-validation priorities. The third is the most compelling integrated demonstration, but it depends on the first two contracts being dependable.

Do not start by building a large robot simulator or a polished tutorial. Keep each experiment deliberately small, observable and easy to repeat.

---

## Experiment 1 — Design once, use everywhere

### Question

Can one Solid object be created once and then consumed consistently by the 3D viewer and Physics, without each subsystem creating its own incompatible interpretation of the geometry?

### Why this matters

Solid describes the designed object. A mesh is a surface representation that other systems can consume. The experiment checks that this hand-off preserves geometry, scale and orientation.

It also tests an important distinction:

- The **design** is the meaningful construction or recipe.
- The **mesh resource** is a particular surface representation produced from that design.
- A **preview mesh** may be simplified for speed and must not silently replace geometry intended for collision or fabrication.

### Smallest useful setup

Create one simple object, such as a rectangular block with a cylindrical hole or a small wheel mount. Use the same resulting mesh resource in:

1. the Solid preview or 3D scene;
2. a Physics collision shape;
3. a simple inspection/export path, if available.

Avoid complex curved geometry at first. A block with one hole is sufficient to expose unit, axis and topology mistakes.

### Procedure

1. Construct the object using the Solid API.
2. Produce its mesh resource once.
3. Display that resource in the 3D scene.
4. Pass the same resource to Physics as collision geometry.
5. Inspect its dimensions and orientation in both places.
6. Compare the rendered surface and collision behaviour.
7. If preview simplification is enabled, confirm that it does not alter the geometry used for the saved/exported object or the intended collision representation.

### What to observe

- Do both consumers interpret the same dimensions?
- Is the unit conversion from millimetres to metres applied exactly once?
- Is the upward axis interpreted consistently (currently documented as Z-up at the resource boundary)?
- Does the object appear in the same position and orientation?
- Does collision occur where the visible surface suggests it should?
- Is approximation metadata retained and understandable?
- Can the resource be reused without an accidental copy or hidden mutation?
- Is the resource lifecycle clear: who owns it, how long does it live, and when can it be released?

### Success criteria

- The viewer and Physics consume the same resource identity or a clearly documented equivalent.
- Dimensions and orientation agree within declared tolerances.
- Collision behaviour is consistent with the selected collision representation.
- Approximation information remains available to consumers.
- Preview simplification does not change saved or fabrication-intended geometry.
- The experiment can be repeated with a second shape without adding special-case glue.

### Record

Capture the source design, resource descriptor/key, units, axis convention, approximation notes, viewer result and collision result. Record any differences rather than hiding them.

---

## Experiment 2 — One clock, two worlds

### Question

Can two independently implemented Physics worlds advance under one FunGround clock and remain coordinated, even when display frame rates vary?

### Why this matters

The display refresh rate and the simulation's time progression are different concerns. A simulation should not behave differently merely because one computer renders more frames per second.

This experiment validates the shared-clock contract and the ownership rules around advancing and resetting a joined world.

### Smallest useful setup

Create:

- one simple 2D world with a falling body;
- one simple 3D world with a falling body;
- one shared simulation clock.

Use uncomplicated shapes and gravity. The point is timing and coordination, not sophisticated physical behaviour.

### Procedure

1. Run each world independently for a known duration and record its final state.
2. Reset both worlds.
3. Join both worlds to the shared clock.
4. Advance the clock through the same duration.
5. Repeat while varying the display/update cadence.
6. Pause, single-step and resume the shared clock.
7. Reset through the clock and confirm both worlds reset together.
8. Attempt to advance or reset a joined world directly; the API should reject competing ownership.
9. Test what happens if a domain reports an error during a clock tick.

### What to observe

- Do the worlds reach equivalent states when run independently and when joined, within expected numerical tolerances?
- Does changing display cadence change the simulation outcome?
- Do pause and single-step affect both worlds coherently?
- Does reset establish a common new starting point?
- Is it impossible to accidentally advance a joined world twice?
- Are published poses/snapshots stable and safe for consumers to read?
- If one domain fails during a tick, is the failure visible and is the clock left in a well-defined state?

### Success criteria

- Both worlds advance according to one unambiguous time authority.
- Results are consistent across tested display cadences within documented tolerances.
- Joined worlds cannot independently step or reset.
- Pause, single-step and reset have coherent cross-domain semantics.
- Published state represents a well-defined simulation boundary, not an accidental mixture of old and new state.
- Failure behaviour is deterministic, visible and documented.

### Record

Record clock configuration, physics step sizes, display/update cadence, elapsed simulation time, step counts, final state summaries, reset/pause behaviour and any dropped-time or error information.

---

## Experiment 3 — Electricity controls motion

### Question

Can a circuit simulation produce an electrical result that drives a physical object's behaviour, with both domains coordinated through the shared simulation timeline?

### Why this matters

This is the clearest demonstration of why Solid, Physics and Circuits are complementary capabilities rather than unrelated add-ons.

It also tests a more demanding integration boundary: the circuit solver may use adaptive internal time steps, while Physics may use its own stepping scheme. They need agreed exchange points, not necessarily identical internal step sizes.

### Smallest useful setup

Start with a deliberately simple system:

- a DC source;
- a switch;
- a simple motor model or a clearly documented motor abstraction;
- one wheel or rotating body in Physics.

If a motor component is not yet available, begin with a simple circuit output controlling a bounded force or torque. Label this as a coupling demonstration, not a physically complete motor model.

### Procedure

1. Build and solve the simple circuit over a simulation interval.
2. Obtain a named output, such as motor voltage, current or a derived control value.
3. At a defined exchange boundary, pass that output to the Physics model.
4. Advance Physics and observe the resulting motion.
5. Change the supply or open the switch and observe the response.
6. Repeat with different outer clock intervals and solver settings.
7. Confirm that the circuit solver can take its own internal adaptive steps without making the overall clock adaptive.

### What to observe

- Is the electrical output clearly defined, named and unit-bearing?
- Is the time at which the output applies to Physics unambiguous?
- Does the motor/actuator abstraction state its assumptions?
- Does opening the switch produce the expected qualitative change?
- Are circuit and physics results reproducible for the same initial conditions and inputs?
- Are solver errors, limits and approximations visible?
- Can the learner distinguish circuit solver steps, Physics steps and overall simulation time?

### Success criteria

- A circuit result drives a physical response through an explicit, documented interface.
- The domains exchange data at defined simulation boundaries.
- Each solver retains control of its own numerical method and internal step size.
- Units, assumptions and limitations are visible.
- Changing the circuit input produces a predictable and explainable change in motion.
- The example can be extended without making either solver depend directly on the other's internals.

### Important boundary

Do not claim a realistic motor simulation unless the motor's electrical and mechanical model actually supports that claim. A simplified actuator is perfectly suitable for an initial experiment if its assumptions are explicit.

### Record

Capture the circuit, solver settings, exchanged signal and units, exchange timestamps, actuator assumptions, Physics configuration, and plots or traces of voltage/current and motion over time.

---

## Cross-experiment principles

Apply these principles to all three experiments:

1. **Keep ownership clear.** Share representations and exchange results; do not create multiple competing owners for geometry, time or simulation state.
2. **Make units and coordinate conventions explicit.** Never rely on an implicit assumption at a subsystem boundary.
3. **Distinguish exact data from approximations.** A preview, collision simplification or idealised component must be identified as such.
4. **Make time boundaries explicit.** State when one domain's result becomes available to another.
5. **Prefer observable evidence.** Save small reproducible examples, state summaries, plots and test results.
6. **Test failure and reset behaviour.** A successful happy path is not enough for shared infrastructure.
7. **Avoid premature generalisation.** Validate one simple end-to-end case before designing a universal abstraction.

## Suggested execution plan

| Stage | Work | Exit condition |
|---|---|---|
| 1 | Agree the experiment fixtures and record format | Everyone can reproduce the same small examples |
| 2 | Run Experiment 1 | Mesh/resource contract is understood and documented |
| 3 | Run Experiment 2 | Shared-clock ownership and boundary semantics are validated |
| 4 | Run Experiment 3 | Circuit-to-Physics exchange works with explicit assumptions |
| 5 | Review findings with maintainers and stakeholders | Decide which contracts need revision before broader adoption |

Keep a short decision log for each experiment: what was tested, what happened, what was learned, what changed, and what remains uncertain.

## From experiments to tutorials

These experiments are intended first to validate the platform and its contracts. They are not yet learner-facing lesson plans.

After the engineering experiments succeed, stakeholders can turn them into tutorials with:

- a learner goal and a motivating creative challenge;
- a short working example;
- guided modifications;
- an open-ended extension;
- reflection questions about what changed and why;
- a clear distinction between the simulated model and the real world.

Possible tutorial themes include designing a small mechanical part, investigating falling and collisions, and building a simple electrically controlled moving object. The tutorial team should choose the age range, prior knowledge, learning outcomes and hardware/virtual balance separately.

## Scope and evidence note

This document is a proposal for validation work, based on the architecture and branch review discussions. It does not assert that all three experiments have been implemented or passed. In particular, the circuit-to-Physics coupling is a proposed integration test, not a verified existing feature.

The first two experiments are the recommended immediate priorities. The third is the target integration demonstration once the shared mesh and clock contracts are sufficiently stable.


## Product UX and learning companion

Learner journeys, curriculum design and UX validation are owned in the [FunGround Product Management repository](https://github.com/funground-hq/funground-product/tree/main/ux). See its [learner-experience validation plan](https://github.com/funground-hq/funground-product/blob/main/ux/experiments/learner-experience-validation.md), [Solid Foundations prerequisite](https://github.com/funground-hq/funground-product/blob/main/ux/learning/solid-foundations/README.md), and [From Shape to Motion pathway](https://github.com/funground-hq/funground-product/tree/main/ux/learning/from-shape-to-motion).

This document remains the engineering-owned source for architecture experiment procedures and technical pass/fail evidence. Product UX documents define learner outcomes and usability evidence; they do not replace or duplicate engineering validation.
