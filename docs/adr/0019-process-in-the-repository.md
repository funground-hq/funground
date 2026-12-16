# ADR-0019: Plans, designs and decisions live in the repository

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-16 |
| Sprint | 2 |
| Story / design | FP-20 |

**Context.** Work is now done in sprints of stories, following a plan → design → build → verify → release cycle.
The organisation keeps its records in the Lekhagar repository, but this session cannot reach it. Work is also
done by agents in sessions that end, so the plan has to outlive any one session.

**Decision.** The plan (epics, sprints, stories), the design docs and the ADRs are Markdown files in this
repository: `docs/plan/`, `docs/design/` and `docs/adr/`. Commits name their story id (`FP-31: …`). Decision
records move from the single `docs/developer/decisions.md` to one ADR per file, numbered, never deleted, only
superseded.

**Consequences.**
- A reviewer sees the story, the design, the decision and the code in one pull request.
- An agent picking the work up reads the sprint page and knows what is next.
- It is not a tracker: there is no board or assignment. Moving it into GitHub Issues or Lekhagar later is a
  copy, because every story has an id and a fixed shape.

**Alternatives.**
- **GitHub Issues and Projects:** not reachable from here today, and they split the plan away from the code.
- **Lekhagar:** the organisation's record repository, but private and not reachable from this session.
  Sprint summaries should be copied there once it is reachable.
- **One long decisions file:** hard to link to, and it has no status or supersession.
