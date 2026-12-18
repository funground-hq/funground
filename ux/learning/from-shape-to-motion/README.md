# From Shape to Motion

**Status:** Curriculum proposal; not yet a claim that the lessons or all underlying capabilities are implemented.  
**Audience:** Curious beginners, students, creative practitioners and programmers new to 3D design and simulation.  
**Format:** Five short, project-based modules.

## The promise

Start with a simple designed object. See how it can be represented in a 3D scene, used in a Physics world, coordinated with another simulation, and eventually connected to a circuit.

The learner's journey is:

**See → Change → Predict → Test → Understand → Make → Reflect**

The course should feel like a creative laboratory, not a sequence of API lectures. Each module begins with a working example and introduces technical vocabulary when the learner has a reason to use it.

## Audience and assumptions

The initial design target is a mixed group:
- learners with basic computer confidence and little or no 3D/simulation experience;
- programmers who can read simple Python but are new to these domains;
- creative practitioners who prefer visual exploration.

Do not make Python fluency a prerequisite for the first guided activity. Where code editing is available, offer it as an alternate route or an extension. Confirm the age range, language needs and actual prior knowledge with pilot participants before treating these assumptions as fixed.

## Course map

| Module | Learner challenge | Main idea | Architecture dependency |
|---|---|---|---|
| 1. [Make a thing](01-make-a-thing.md) | Design a small plate with a hole and inspect it in two contexts | One design, reusable geometry, visible vs collision representation | Solid, mesh resource, viewer, Physics consumer |
| 2. Make it fall | Place a simple body in a world and observe gravity and collision | Bodies, forces, collision and physical representation | Physics |
| 3. Two worlds, one timeline | Compare 2D and 3D falling objects using shared controls | Simulation time vs display cadence; shared clock | Physics worlds and shared clock |
| 4. Electricity controls motion | Change a switch and observe a physical response | Circuit output, signal exchange and actuator abstraction | Circuits-to-Physics coupling |
| 5. Make your own machine | Combine a designed part, a physical scene and a control input | Integration, model assumptions and creative problem solving | Stable contracts from all three experiments |

Modules 2–5 are curriculum outlines. They should be detailed only after the corresponding APIs and architecture behaviours are verified.

## A consistent lesson rhythm

Each module uses the same learning pattern:

1. **See:** inspect a working starter scene.
2. **Change:** alter one property with a clear, reversible control.
3. **Predict:** say or write what should happen.
4. **Test:** run the experiment and compare the result with the prediction.
5. **Understand:** introduce the minimum vocabulary needed to explain the result.
6. **Make:** complete a small independent challenge.
7. **Reflect:** record one decision, one observation and one open question.

Offer three levels:
- **Follow along:** guided core task.
- **Play:** optional changes and experiments.
- **Make:** open-ended extension.

The core task should be achievable without completing the extensions.

## How the experience should reveal complexity

Use progressive disclosure:
- **Learner view:** the object/scene, a small number of meaningful controls, a clear task and a reset.
- **Inspect view:** dimensions, units, orientation, representation and approximation notes.
- **Advanced view:** resource descriptors, solver settings, timing details and diagnostics, when those are stable and available.

Do not show an advanced field merely because it exists in the architecture. Explain it when it helps answer a learner's question.

Preserve a visible route to Python. A visual or guided entry point should not become a dead end. Do not promise round-trip editing for a particular new domain until it has been verified in the actual learner environment.

## Module readiness

Before publishing a module:
- verify the underlying capability and the exact environment in which it works;
- create a known-good starter project;
- test the full activity from a clean session;
- label simplifications and unavailable behaviour;
- test with learners using the [learner-experience validation plan](../../experiments/learner-experience-validation.md);
- include recovery/reset instructions and a clear next step.

## Existing FunGround learning resources

This pathway is intended to complement, not replace, the existing Python/creative-computing guide and gallery. For the current 2D creative-computing API, see the [User Guide](../../../docs/guide/README.md) and [Studios gallery](../../../examples/gallery/studios/). The 3D Solid/Physics/Circuits lesson material must be mapped to verified APIs as those capabilities mature.

## Lesson files

- [01 — Make a thing](01-make-a-thing.md)
