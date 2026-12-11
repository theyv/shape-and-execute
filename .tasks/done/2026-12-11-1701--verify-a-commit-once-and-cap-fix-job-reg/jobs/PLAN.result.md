---
status: done
summary: "SUITE-TRIM → VERIFY-ONCE → FINAL-CHECK"
validation: pass
changes: made
resolved: []
---

# Result: PLAN

## Validation evidence

- The registered graph remains SUITE-TRIM, VERIFY-ONCE and FINAL-CHECK in sequence.
  `sae check` passed with no errors or warnings.
- REVIEW-PLAN finding 1. VERIFY-ONCE requires a process group per verify command and cleanup
  for interruption or verifier death. The acceptance check covers an immediate retry and
  verifies that the original command and its child stop before a retry can run.
- REVIEW-PLAN finding 2. VERIFY-ONCE owns `integration-worker.md`. The role will reference
  the shared verification and test rules in `worker.md` and direct merge-conflict workers
  to verify after committing.
- REVIEW-PLAN finding 3. FINAL-CHECK records the checked HEAD and outcome from one integrated
  suite run through the shipping CLI. SUITE-TRIM retains its before-and-after counts and
  timings and owns the viewer finding.
- REVIEW-PLAN finding 4. The task log confirms the saved Codex `sol` override at medium effort
  for SUITE-TRIM. The plan gate checks that override.

## Decisions taken

- [agent] Run SUITE-TRIM first to measure both runs against the same implementation and avoid
  overlapping suite runs.
- [agent] Keep the CLI and role changes together and retain selected job review for VERIFY-ONCE
  because collect uses its records to decide whether to reuse verification.
- [agent] Apply the logged full-auto waiver to the VERIFY-ONCE prompt-change hold. The owner
  reads the prompt changes before merging the task branch.
- [agent] Use the task checkout's CLI after merging VERIFY-ONCE to validate the shipping
  dispatch, verify and collect flow.

## Risks

- VERIFY-ONCE must keep the same-job guard effective through process-group cleanup even if
  the invoking CLI process dies. Its focused checks cover that case and the interaction
  between standalone verify and collect.
