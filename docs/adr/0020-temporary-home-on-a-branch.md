# ADR-0020: A temporary home on a branch of funground-hq/funground

| | |
|---|---|
| Status | Accepted (temporary) |
| Date | 2026-12-16 |
| Sprint | 2 |
| Story / design | FP-21 |

**Context.** The new public repository `funground-hq/funground-physics` cannot be created yet. The work needs
somewhere that lasts beyond a cloud container. The organisation's existing repositories can take a branch.

**Decision.**
- **Where:** the project lives on branch `funground-physics` of `funground-hq/funground`, with its own history,
  unrelated to `main`. Each sprint is pushed there.
- **CI:** the CI (continuous integration) workflow is kept at `ci/github-actions.yml`, **not** in
  `.github/workflows/`. On this branch, a file in `.github/workflows/` would run in funground's own Actions,
  with funground's settings and minutes.
- **Moving:** `git push <new repo> funground-physics:main`, then move `ci/github-actions.yml` to
  `.github/workflows/test.yml`.

**Consequences.**
- History, authorship and commit ids survive the move unchanged.
- Until the move, there is no automatic CI: the sprint's Definition of Done runs the same commands by hand
  (`ci/run_checks.sh`).
- The branch must never be merged into funground's `main`: the histories are unrelated on purpose.

**Alternatives.**
- **A subfolder on a funground branch:** it would mix the histories, and moving it would mean rewriting them.
- **funground-cairo-wasm:** a narrower repository, with an equally unrelated history. funground is where
  people will look.
- **Workflows active on the branch:** they spend another project's CI minutes without its maintainers asking
  for it.
