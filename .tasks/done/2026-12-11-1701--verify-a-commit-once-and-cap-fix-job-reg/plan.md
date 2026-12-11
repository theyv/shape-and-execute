# Plan: Verify a commit once and trim the suite

## Strategy

[agent] Trim the existing suite first. Then give the CLI, verification policy and role changes
one owner. Finish by exercising the shipping verify and collect flow on the integrated branch.

## Jobs at a glance

- `SUITE-TRIM` — Remove low-value tests and measure the remaining suite.
- `VERIFY-ONCE` — Deliver commit-bound verification and update the CLI guidance and roles.
- `FINAL-CHECK` — Verify the integrated task branch with the full suite through the new CLI.

## Parallelism

Run SUITE-TRIM → VERIFY-ONCE → FINAL-CHECK. Starting feature tests after the trim avoids editing
the same tests in parallel and keeps both suite measurements comparable. Keep full-suite runs
serial, including the trim's two measurement runs.

## Hot files

- `tests/` and the timing line in `.tasks/repo/profile.md` belong to SUITE-TRIM during the trim.
  VERIFY-ONCE then owns the focused verification regressions and any directly affected assertions.
- `sae_lib`, the affected role and job guidance, and `README.md` belong to VERIFY-ONCE.
- FINAL-CHECK is read-only in the task checkout except for the normal `sae` records and job result.

## Integration points

- VERIFY-ONCE takes the trimmed suite as its base and preserves main-path coverage.
- The standalone command and collect use the same verify runner and record contract.
- The CLI and prompt changes land together. The original CLI can collect the implementation job
  with its existing path. After the merge, run later dispatch and collect with the task
  checkout's CLI so the dispatcher, guidance and collector all use the same implementation.
- At the plan gate, confirm the saved SUITE-TRIM override is Codex `sol` at medium effort and
  that SUITE-TRIM has no hold. Confirm Codex routing for all agent jobs, fixes and reviews,
  including the plan and integration reviews, while the orchestrator stays in Claude Code.
- [agent] The logged full-auto decision applies the AGENTS.md prompt-change hold waiver to
  VERIFY-ONCE. The owner reads the prompt changes before merging the task branch.

## Final validation

After the integration review passes, dispatch FINAL-CHECK from the task checkout using
`python3 skills/shape-and-execute/scripts/sae.py dispatch <task> FINAL-CHECK`. Follow its exact
verify command. Collect with that same checkout's script and confirm that it reports reuse at
the checked HEAD and records the skip in the events. FINAL-CHECK records the checked HEAD and
outcome from its single integrated full-suite run. SUITE-TRIM records the two measurement runs.

## Review flags

Flag VERIFY-ONCE for selected job review. It changes evidence used by a merge gate and introduces
a concurrent entry point. The integration review checks the combined change, including the
trim's retained main-path coverage and the prompt contract.

## Risks and adaptation triggers

- If the baseline still fails after the two specified deletions, investigate before trimming.
  Report an unrelated failure through the normal finding flow. Keep the timing comparison tied
  to a passing baseline.
- If collect reaches an active same-job run, preserve the current result and failure accounting
  and let the caller retry. Check lock ordering against standalone verify and task state writes.
- If an immediate retry can overlap an interrupted verification, fix process-group cleanup and
  guard ownership before relying on verification reuse.
- If the final collect re-runs the suite, diagnose from the latest record, checkout and event
  before dispatching another run. A skip needs the same HEAD, clean worktree and command list.

## Riskiest assumptions

- [agent] The executing checkout can run the shipped script directly after the merge. Confirm
  the final dispatch names that script before using it.
- [agent] The two named viewer tests are the only baseline blockers. The first measurement checks
  this before any broader deletion.
