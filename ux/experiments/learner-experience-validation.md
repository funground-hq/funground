# FunGround learner-experience validation

**Status:** Proposed  
**Audience:** Product, UX, curriculum and engineering collaborators  
**Purpose:** Complement the [architecture validation experiments](architecture-validation-experiments.md) with evidence that the emerging capabilities are understandable, approachable and useful to learners.

This is a companion to the engineering plan, not a replacement for it. The architecture experiments ask whether subsystem contracts work. These experiments ask whether a learner can form a sound mental model, use the capability, recover from mistakes and make something of their own.

## Principles

1. **A working result before a lecture.** Let learners see and change a small working example before introducing terminology.
2. **Progressive disclosure.** Show the controls needed for the current task. Put units, mesh descriptors, solver settings and other diagnostic detail in an inspect/advanced view.
3. **Predict, try, observe, explain.** Ask learners to predict a result before running an experiment, then compare the prediction with evidence.
4. **Keep the model honest.** Label approximations, idealised components and unavailable capabilities. Do not imply that a simplified simulation is a faithful model of the real world.
5. **A safe path to experimentation.** Make reset, undo/recovery, clear errors and a known-good starter state easy to find.
6. **Code remains available.** A guided visual experience may lower the entry barrier, but should provide a visible route to the underlying Python and explain the relationship where that integration exists.
7. **Personal expression matters.** Every module should leave room for a learner choice, not just a prescribed correct answer.

## Learner journey

Use the same broad rhythm across modules:

1. **See:** open a working scene and understand the challenge.
2. **Change:** alter one meaningful property and observe the result.
3. **Predict:** state what they expect to happen next.
4. **Test:** run the experiment and inspect the outcome.
5. **Understand:** introduce only the concepts needed to explain what happened.
6. **Make:** complete a small independent variation.
7. **Reflect:** describe one decision, one observation and one question.

Each module should offer three levels:

- **Follow along:** a short guided path with a starter project.
- **Play:** optional parameter changes and experiments.
- **Make:** an open-ended extension that allows different outcomes.

Learners should be able to finish the core activity without completing every extension.

## UX validation experiments

### UX experiment 1 — Can I design one object and recognise it in two places?

**Related architecture experiment:** Design once, use everywhere.

**Learner task:** Start with a simple block with a cylindrical hole. Change one dimension, then inspect the object in the 3D viewer and as a Physics collision shape.

**Questions to test:**
- Can the learner identify which object is the designed object?
- Do they understand that the viewer and Physics are consuming representations of the same design/resource?
- Can they change a dimension without losing track of what changed?
- Can they see whether the collision representation matches the visible geometry?
- Do labels help them understand units and any approximation?

**Observe:** where learners look first; whether they confuse visual appearance with collision behaviour; whether they can explain a mismatch; whether reset is discoverable.

**Success signals:**
- Learner can change one dimension and identify the corresponding change in both views.
- Learner can explain, in their own words, what the viewer shows and what Physics uses.
- Learner can identify an approximation or mismatch when one is deliberately demonstrated.
- Learner can return to a known-good state without help.

### UX experiment 2 — Can I understand and control a shared simulation timeline?

**Related architecture experiment:** One clock, two worlds.

**Learner task:** Watch a 2D and a 3D object fall. Pause, single-step, resume and reset both.

**Questions to test:**
- Is it clear that both worlds are advancing together?
- Can the learner distinguish simulation time from screen refresh or animation smoothness?
- Do Pause, Step and Reset have understandable and consistent effects?
- Can the learner predict what one step will do?

**Observe:** mistaken assumptions about frame rate; confusion about whether one or both worlds are paused; whether the displayed time and state remain comprehensible.

**Success signals:**
- Learner can operate the shared controls without coaching after a short introduction.
- Learner can explain that a simulation step advances simulated time, not necessarily one screen refresh.
- Learner can reset both worlds to the same initial state.

### UX experiment 3 — Can I explain how an electrical change affects motion?

**Related architecture experiment:** Electricity controls motion.

**Learner task:** Open and close a switch in a simple circuit and observe the response of a wheel or other physical object.

**Questions to test:**
- Can the learner identify the input, the circuit result and the physical response?
- Are units and signal names understandable?
- Is the actuator clearly labelled as a simplified model if it is not a physically complete motor?
- Can the learner predict the qualitative effect of opening the switch?

**Observe:** whether learners infer unsupported realism; whether the causal connection is visible; whether delays between circuit and Physics updates are confusing.

**Success signals:**
- Learner can describe the causal chain from switch to circuit output to motion.
- Learner can make a changed input and predict the qualitative response.
- Learner can identify at least one assumption or limitation of the model.

## Cross-cutting usability checks

For each task, observe:

- **Orientation:** Does the learner know where to begin and what the goal is?
- **Feedback:** Is it clear whether an action succeeded, failed or is still running?
- **Recovery:** Can the learner reset or recover from a mistake?
- **Comprehension:** Can the learner explain what changed, not merely repeat a sequence of clicks?
- **Independence:** Can the learner make one new variation without step-by-step help?
- **Motivation:** Does the learner choose to explore further?

## Lightweight study protocol

Use a small, formative sample rather than treating early tests as statistical proof. A useful first round includes:
- one programmer unfamiliar with 3D or simulation;
- one creative practitioner comfortable with visual experimentation but not necessarily code;
- one student or beginner programmer.

Give each participant the task and starter project. Do not demonstrate the solution first. Ask them to think aloud, but avoid rescuing them too early. After the task, ask what they think happened and what they would try next.

Record:
1. Time to first meaningful result.
2. Places where the participant hesitated or asked for help.
3. Errors and recovery attempts.
4. Whether they could explain the result in their own words.
5. Whether they could make an independent variation.
6. What they wanted to explore next.

Do not use task completion alone as evidence of understanding. A participant may complete a sequence by imitation.

## Evidence record

For each session, record:

| Field | What to capture |
|---|---|
| Participant profile | Broad experience level; no unnecessary personal data |
| Task and starting state | Exact starter project and task wording |
| Environment | Browser/device and build under test |
| Observations | Actions, pauses, questions and errors |
| Outcome | Completed, partially completed or blocked |
| Explanation | Participant's own account of what happened |
| Independent variation | What they changed without guidance |
| Friction | Confusing labels, missing feedback, recovery problems |
| Follow-up | UX change, curriculum change or architecture question |

Keep observations separate from interpretation. For example, record “participant clicked the 3D object three times” before interpreting that as a discoverability problem.

## Relationship to engineering evidence

UX success does not prove an architecture contract, and an architecture test passing does not prove that the feature is teachable. Keep separate evidence records and review them together.

| Capability | Engineering evidence | Learner evidence |
|---|---|---|
| Shared mesh | Resource identity/equivalence, units, axes, approximation and collision checks | Learner recognises the relationship between designed object, viewer and collision |
| Shared clock | Timing consistency, ownership, reset, pause, stepping and failure semantics | Learner understands and can operate one timeline |
| Circuit/Physics coupling | Explicit signal, units, exchange boundary, solver assumptions and reproducibility | Learner can explain and change the causal relationship |

## Readiness gate

A module is ready for wider use only when:

- the underlying capability has a documented engineering status;
- the learner task has a working, reproducible starter state;
- labels distinguish exact representations from approximations;
- the core task can be completed and recovered from without facilitator intervention;
- learners can make a small variation and explain what changed;
- known limitations and prerequisites are stated.

A module may be piloted before all advanced capabilities are complete, but any stub, mock or simplified behaviour must be labelled clearly.

## Related learning material

The learner-facing sequence is documented in [From Shape to Motion](../learning/from-shape-to-motion/README.md). The first detailed lesson is [01 — Make a thing](../learning/from-shape-to-motion/01-make-a-thing.md).
