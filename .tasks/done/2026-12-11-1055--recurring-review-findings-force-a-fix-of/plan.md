# Plan: Recurring review findings force a fix of their cause

## Strategy

Build one working slice that records recurring findings at review collect. Use
those marks in one follow-on job that owns the fix and reviewer behavior, including
all prompt edits. The owner checkpoint comes before final validation.

## Jobs at a glance

- RECUR-MARKING delivers Evidence path extraction and stored recurrence marks.
- RECUR-FIX-LOOP turns the marks into fix guidance, a collect requirement and reviewer inputs.
- VALIDATE-RECUR-LOOP checks the integrated review loop against the spec and full suite.

## Parallelism

Run the jobs in order. Fix selection and review prompts consume the stored
marks. Both writers use the review collect path. Final validation follows the
owner release.

## Hot files

- `reviews.py`: RECUR-MARKING owns review result marking. RECUR-FIX-LOOP owns
  subsequent changes to writer collect and review handoff.
- `prompts.py`, the affected references and the result template: RECUR-FIX-LOOP
  owns all changes.
- The two writers own separate regression modules. RECUR-FIX-LOOP also updates
  the existing fix-loop tests for the changed trigger.

## Integration points

RECUR-MARKING leaves the round's saved marks available by finding number, with
shared files and earlier round and finding references. RECUR-FIX-LOOP uses them
for prompts, result checks and review handoff. Reuse existing links for round
identity and triage reasons.

At the plan gate, install the required hold with
`sae hold <task> RECUR-FIX-LOOP --reason "Owner reads prompt changes"`.
The planner's authorized commands register jobs and check the graph. The
orchestrator applies the hold before execution. Once RECUR-FIX-LOOP has passed
review and merged, show the owner the prompt diff and the agentic-systems review.
Wait for the owner to release the hold before dispatching VALIDATE-RECUR-LOOP.

## Final validation

VALIDATE-RECUR-LOOP runs `python3 tests/run.py` and traces the acceptance checks
to regression evidence. A failed check goes back to the writer that owns it.

## Review flags

Selected-job reviews are on. Review RECUR-MARKING for path parsing and isolation
between targets. Review RECUR-FIX-LOOP for the safety of the collect and resume
paths, and for the agentic-systems review of the prompt diff.

## Risks and adaptation triggers

- Review ordering and fix identity already depend on persisted state. If job and
  integration scheduling diverge, keep the same rule for which findings a fix
  answers and test the two paths separately.
- If a repo-relative path has moved or was deleted, use the evidence it left in
  the round history. Check both worktree and repository-relative examples.
- If an existing execution path conflicts with the approved rules, record the
  evidence and escalate any behavior change as a spec change.

## Riskiest assumptions

- [agent] The review history and stored decision events can identify which round
  a fix answers and which findings were set aside. Check this against a split
  round and a resume after another review or triage action.
- [agent] A persisted dispatch selection is enough to reconstruct the approach
  paragraph on resume. Check that later triage cannot change which findings the
  result must diagnose.
- [agent] Repository path boundaries can be checked while allowing the short and
  historical paths the spec accepts. Exercise path components, moved files and
  paths outside the repository in tests.
