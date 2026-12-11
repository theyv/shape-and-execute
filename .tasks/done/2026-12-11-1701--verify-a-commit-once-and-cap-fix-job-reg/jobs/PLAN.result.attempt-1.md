---
status: done
summary: "SUITE-TRIM → VERIFY-ONCE → FINAL-CHECK"
validation: pass
changes: made
resolved: []
---

# Result: PLAN

## Validation evidence

- Registered SUITE-TRIM, VERIFY-ONCE and FINAL-CHECK. `sae check` passed with no errors or
  warnings.
- Checked the graph against the spec. The trim owns both measurements and the viewer finding.
  VERIFY-ONCE owns the verified-commit contract, focused tests and prompt changes.
  FINAL-CHECK runs the integrated full suite through the shipping CLI.

## Decisions taken

- [agent] Run the trim first to measure changes against the same implementation and avoid
  overlapping suite runs.
- [agent] Keep the CLI, prompt and role changes together. Flag VERIFY-ONCE for review because
  collect uses the new record to decide whether to reuse verification.
- [agent] Use the task checkout's CLI after the hold to validate the shipped dispatch, verify
  and collect flow.

## Risks

- The orchestrator must apply the spec's SUITE-TRIM model override, confirm Codex routing for
  all agent jobs, and set the VERIFY-ONCE hold before execution. The planner protocol limits
  this job to registration and lint. The commands and checkpoint are in `plan.md`.
