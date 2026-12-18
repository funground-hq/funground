# Module 1 — Make a thing

**Working title:** Make a thing  
**Challenge:** Design a small mounting plate with a cylindrical hole. Inspect the same design in the 3D viewer and as geometry used by Physics.  
**Status:** Lesson design proposal. The Solid/mesh/Physics APIs and exact learner-facing controls must be verified before this is presented as an executable tutorial.

## Why this is the first module

A small object is tangible and easy to reason about. It introduces the central idea behind the architecture experiment without requiring a learner to understand simulation time, electrical circuits or advanced mechanics.

The lesson is not primarily about CAD technique. It is about the relationship between:
- a **design**: the meaningful construction or recipe;
- a **mesh resource**: a surface representation produced from that design;
- a **viewer**: a consumer that displays the object;
- a **Physics collision representation**: the geometry Physics uses to decide where contact can occur.

The learner should leave with one important insight: a single designed object can be reused by different parts of a system, but those parts may use different representations or approximations for different purposes.

## Learner profile and prerequisites

Designed initially for:
- a curious beginner, student or creative practitioner;
- no prior CAD, mesh or Physics knowledge;
- basic ability to use a browser-based editor and follow a short task.

Python experience is helpful for the code extension, but should not be required for the guided path. Confirm the target age and reading level through pilot testing.

**Estimated time:** 30–45 minutes for the guided activity; 15–30 minutes for optional exploration. This is a planning estimate to validate, not a measured duration.

## Learning outcomes

By the end, the learner should be able to:

1. Identify the dimensions of a simple designed object.
2. Change one dimension and recognise the resulting geometric change.
3. Explain that the 3D viewer and Physics use the object's geometry for different purposes.
4. Compare visible geometry with collision behaviour.
5. Recognise that a collision representation may be an approximation and that this should be made visible.
6. Make one small design variation and explain the decision.

Do not assess learners on memorising terms such as topology, mesh descriptor or resource lifecycle. Those belong in optional “look closer” material.

## The creative brief

> Design a small plate that could hold a wheel axle. It needs a body and a hole. Make it sturdy-looking, then see whether the digital object behaves the way it looks.

This gives the geometry a purpose without pretending the lesson has a complete fabrication workflow. It is a conceptual design exercise, not a promise that the result is ready to manufacture.

### Starter object

Use a simple rectangular plate with one cylindrical through-hole. Keep the first version deliberately plain:
- rectangular body;
- one centred circular hole;
- clearly stated width, height and thickness;
- clearly stated hole diameter;
- neutral material/colour and a simple light/background.

The initial dimensions should be chosen by the implementation team to make the object legible in the viewer and easy to inspect. Avoid introducing fillets, threads, complex curves or multiple parts in this lesson.

## The learner experience

### 1. Meet the object — See

Open a prebuilt starter scene. The learner sees:
- the plate in the 3D viewer;
- a short statement of the design brief;
- a small dimensions panel;
- a clear “Change a dimension” prompt;
- a reset action.

Avoid opening with an empty modelling canvas. A blank canvas asks the beginner to solve both “what should I make?” and “how do I use this tool?” at once.

**Prompt:** “This plate has one hole. Before changing anything, find its width, height, thickness and hole diameter.”

**Check for understanding:** “Which measurement would you change to make the plate thicker?”

Do not require the learner to know the word *mesh* yet.

### 2. Make one change — Change

Provide a small number of labelled controls, preferably numeric fields or sliders with visible units:
- plate width;
- plate height;
- plate thickness;
- hole diameter.

Start with only one active control at a time, or visually emphasise the one being used. The learner changes thickness and sees the object update.

**Prompt:** “Make the plate twice as thick. What changed? What stayed the same?”

Then restore the original value and change the hole diameter.

**UX requirement:** the value and its unit must remain visible. The control should not silently change scale or reset another dimension. A reset-to-starter action should always be available.

### 3. Look closer — Understand the design and its representation

Now introduce the word **mesh** in plain language:

> The design describes what we want to make. The mesh is one way the computer represents its surface so other parts of the program can use it.

Show a simple “Designed object → mesh resource” relationship. If the product can expose resource details, make them available under an optional “Inspect” area rather than in the initial view.

Introduce only the essential concepts:
- dimensions describe size;
- units tell us what those numbers mean;
- orientation describes which way the object faces;
- the mesh is a representation of the designed surface.

The architecture proposal documents millimetres-to-metres conversion and a Z-up resource boundary. In the learner view, present the chosen unit and orientation convention consistently. Put the conversion details in the inspect view; do not ask a beginner to manage coordinate conventions before they have a reason to.

### 4. See the same object in Physics — Test

Show the same designed object as a Physics collision shape. The learner should be able to switch between:
- **Appearance:** what the 3D viewer displays;
- **Collision:** the shape Physics uses to detect contact.

Use a simple, controlled demonstration. For example, place a small test sphere above the plate and let it fall onto or toward the hole. The exact demonstration should be selected after the collision representation is implemented and verified.

Ask the learner to predict:
- Will the sphere land on the plate?
- If it is aligned with the hole, will it pass through?
- Will making the plate thicker change the collision result?

Then run the test and inspect the outcome.

**Important:** do not assume that the collision representation preserves every visible detail. If the Physics system uses a simplified or convex approximation, label it and show the difference. If the current implementation cannot represent the hole correctly, make that a clearly labelled limitation in the experiment rather than presenting misleading behaviour as correct.

This is the central learning moment: a visual surface and a collision representation have related purposes, but they are not automatically identical.

### 5. Make a variation — Make

Offer one short independent challenge:

> Change the plate so that it looks suitable for a larger axle. Keep the plate reasonably compact. Test whether your new design behaves as you expect.

Possible learner choices:
- widen the plate;
- make it thicker;
- enlarge the hole;
- move the hole off-centre, if the modelling interface supports it.

Ask the learner to record one design decision and one observed consequence.

**Stretch challenge:** create a second hole or a different plate proportion. This is optional and should only be offered if the relevant modelling operations are supported.

### 6. Reflect — Explain

Ask three short questions:

1. What did you change in your design?
2. Did the viewer and Physics behave as you expected? If not, what was different?
3. What would you inspect or change next?

A good answer need not use specialist vocabulary. “The hole looked open, but the ball did not pass through” is a useful observation. The lesson should help the learner investigate why.

## Suggested screen structure

Keep the layout calm and focused:

| Area | Content |
|---|---|
| Main area | 3D viewer, with a clear way to inspect the object |
| Side panel | Current task, dimensions and the one active control |
| View switch | Appearance / Collision |
| Secondary panel | Optional Inspect details: units, orientation, approximation |
| Bottom/toolbar | Run test, Reset, Continue |

This is a logical layout proposal, not a claim about the current FunGround editor UI. On a narrow screen, stack the task and controls rather than shrinking the viewer until the object is difficult to see.

## Facilitator notes

The facilitator should resist explaining every term in advance. Let learners notice the difference between what they see and what Physics uses.

Useful prompts:
- “What do you notice?”
- “What did you expect?”
- “Which single change could test that idea?”
- “What evidence do you have?”
- “Could there be a simpler explanation?”

Avoid:
- “You did it wrong.”
- correcting a prediction before the learner tests it;
- presenting an approximation as a bug-free exact representation;
- introducing resource identity, topology and lifecycle as vocabulary to memorise.

## Assessment: evidence of understanding

A learner has achieved the core outcome if they can:
- change one dimension and identify the visible change;
- identify that the viewer and Physics are using geometry for different purposes;
- observe and describe a match or mismatch between visible shape and collision behaviour;
- make one independent variation.

A multiple-choice quiz is not necessary. The artefact, the learner's changes and their explanation provide better evidence.

## UX validation script

Give the participant the starter project and say:

> “This is a plate with a hole. Make it thicker, then see whether the Physics version behaves the way you expect. You can explore after that.”

Do not show the controls first. Observe:
- where they look to find dimensions;
- whether they understand the units;
- whether they can change and restore a value;
- whether they find the appearance/collision comparison;
- whether they make a prediction before running the test;
- whether they understand any mismatch;
- whether they attempt an independent variation.

Record time to first change, requests for help, recovery attempts and the participant's explanation. Use the [learner-experience validation plan](../../experiments/learner-experience-validation.md) for the shared observation format.

### Initial success criteria

For a small formative pilot, aim for:
- participants can locate and change the intended dimension without coaching;
- participants can restore the starter state;
- participants can distinguish the visible object from the collision representation after the activity;
- participants can describe at least one observed result in their own words;
- participants can make one independent variation.

Treat these as hypotheses to test, not as established usability benchmarks. Revise the task and interface when observation contradicts them.

## Technical and content dependencies

Before calling this a working lesson, the implementation team must verify:

- a Solid design can produce a mesh resource;
- the viewer can consume and display that resource;
- Physics can consume the intended same resource or a documented equivalent;
- dimensions, unit conversion and axis convention are consistent;
- the collision representation and its approximation are inspectable;
- the chosen test sphere/plate interaction is deterministic enough for a learner demonstration;
- reset returns the design and Physics test to a known-good state;
- the entire activity works in the actual browser/editor environment being advertised.

The architecture validation experiment remains the source of truth for engineering pass/fail. This lesson supplies the learner task and the UX evidence to collect.

## Optional code path

After the guided activity, offer a code-oriented version only after the relevant Solid and Physics APIs have been verified and documented.

The existing FunGround Python creative-computing API is not a substitute for an unverified Solid API. Do not publish guessed function names or pseudocode as runnable Python. When the API is stable, add a small code example that:
1. declares the design parameters;
2. constructs the object;
3. creates or obtains its mesh resource;
4. sends that resource to the viewer and Physics;
5. exposes one parameter for the learner to change.

Keep the first code example short and link each line to the concept it represents.

## What comes next

Module 2, **Make it fall**, will build on the learner's understanding of designed geometry and collision. It should introduce bodies, gravity and contact without yet introducing shared clocks or circuit coupling.
