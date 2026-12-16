# How we work

funground-physics is built in **sprints** of **stories**. Every story starts from a plan, and a bigger one
also gets a design. Every decision that would be costly to reverse is written down as an **ADR**. The
process lives in this repository as Markdown, next to the code it describes ("docs as code"), so a reviewer
sees the plan, the design, the decision and the code in one place. See [ADR-0019](../adr/0019-process-in-the-repository.md).

## The words

| Word | Meaning here |
|---|---|
| **Epic** | a large goal that takes several sprints, such as "3D in the browser" (E4) |
| **Sprint** | a short, time-boxed block of work with one goal. Here a sprint is one working session: about a day of an agent's time |
| **Story** | one change someone can use and check, small enough for one sprint. It has an id (`FP-31`), a "so that", and acceptance criteria |
| **Acceptance criteria** | the checks, written before the work, that say a story is done |
| **Design doc (DD)** | how a non-trivial story will be built, written before the code: the problem, the options, the chosen design, the tests |
| **ADR** | Architecture Decision Record: one decision, with its context, the options, the choice and its consequences. It is never deleted, only *superseded* by a newer one |
| **Definition of Ready / Done** | the checklists a story must pass to start / to finish (below) |
| **Spike** | a time-boxed experiment that answers a question (for example "does MuJoCo build for Pyodide?") rather than shipping a feature |

## The lifecycle (SDLC: software development life cycle)

```
  plan            design              build               verify                 release
 ──────▶ story ──────▶ DD + ADR ──────▶ code + tests ──────▶ DoD checks ──────▶ commit, push,
  sprint  with        (if needed)        (small commits,     (tests, examples,   sprint review
  page    criteria                       story id in each)   docs, measured)     notes
```

1. **Plan.** Each sprint page in [`docs/plan/`](../plan/) states the goal, the stories (each with acceptance
   criteria and an estimate in points: 1 is an hour, 3 half a day, 5 a day) and the risks.
2. **Design.** A story of 3 points or more, or anything touching a public API, the 3D IR or the browser, gets
   a design doc in [`docs/design/`](../design/) before the code. A decision in it that would be hard to undo
   becomes an ADR in [`docs/adr/`](../adr/).
3. **Build.** Commits name their story: `FP-31: serialise frames to the wire format`. Tests come with the
   code, in the same commit.
4. **Verify.** The Definition of Done, below.
5. **Release.** Push to the branch. Then close the sprint page: what got done, what was measured, what slipped,
   and the retrospective.

## Definition of Ready (before a story starts)

- [ ] it says who it helps and why (the "so that")
- [ ] its acceptance criteria can be checked by a test, a measurement or a screenshot
- [ ] it is estimated, and fits in the sprint
- [ ] its design doc exists, if it needs one

## Definition of Done (before a story is closed)

- [ ] every acceptance criterion is met, and the sprint page says how it was checked
- [ ] `python -m pytest` passes; new behaviour has tests
- [ ] the examples still run (`tests/test_examples.py`)
- [ ] the learner docs (`docs/learn/`) and the developer docs (`docs/developer/`) are updated if behaviour changed
- [ ] any new decision is an ADR, and superseded ADRs are marked
- [ ] the commits name the story and are pushed

## Templates

- [Story](templates/story.md) · [Design doc](templates/design.md) · [ADR](templates/adr.md) · [Sprint](templates/sprint.md)

## Where things are

| Folder | Holds |
|---|---|
| [`docs/plan/`](../plan/) | the roadmap (epics), one page per sprint, the backlog |
| [`docs/design/`](../design/) | design docs, `DD-NNN-name.md` |
| [`docs/adr/`](../adr/) | decision records, `NNNN-name.md`, and an index |
| [`docs/developer/`](../developer/) | how the code works now (architecture, notes, testing, builds) |
| [`docs/learn/`](../learn/) | the learner's guide |

**In short:** the work is split into epics, sprints and stories. A story starts with acceptance criteria and,
if it is big, a design doc. Decisions become ADRs. A story is done when its checks pass, its tests and docs
are in, and it is pushed.
