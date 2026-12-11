---
id: FINAL-CHECK
covers: []
verify:
  - python3 tests/run.py
---

# FINAL-CHECK: Verify the integrated branch

## Objective

Verify the merged task commit with the full suite through the shipping CLI.

## Inputs

- Final validation in `plan.md`.
- VERIFY-COMMAND, COLLECT-SKIP and WORKER-VERIFY-ONCE in `specs.md`.
- The SUITE-TRIM and VERIFY-ONCE results and the repo profile.

## Scope

Run the exact `sae verify` command printed by dispatch from the task checkout. Use its result
as the suite evidence. Record the checked HEAD and outcome.

## Boundaries

Keep the job read-only in the workdir apart from normal task records. Run one full suite at a
time and run the verify command through `sae` only.

## Expected output

A validation result for the integrated HEAD. The orchestrator uses the same checkout's CLI
to collect and confirms the skip in output and events.

## Validation

- [ ] The full suite passes against the current task HEAD.
- [ ] The checkout has only normal task record changes after verification.
- [ ] At collect, the orchestrator confirms that the passing record is reused at that HEAD.
