---
id: VALIDATE-RECUR-LOOP
covers: []
verify:
  - python3 tests/run.py
---

# VALIDATE-RECUR-LOOP: Validate the integrated review loop

## Objective

Verify that the integrated recurrence, fix and review behavior meets the approved spec.

## Inputs

- `specs.md`, all acceptance checks and `FLOW-RECUR`.
- Both writer results, the agentic-systems review and the owner checkpoint
  recorded through the hold in `plan.md`.
- Repo profile, Validation commands.

## Scope

Run the full suite on the integrated task branch after the owner releases the
hold. Trace the acceptance cases to the test evidence and the prompt diff.

## Boundaries

Read-only validation. Return any regression to its owner job with a
reproduction or a missing acceptance check.

## Expected output

A result stating the suite outcome and any acceptance gaps.

## Validation

- [ ] Full suite passes, including the recurrence replay and old park behavior.
- [ ] Acceptance evidence covers both targets, fix selection and next-round
      inputs, collect refusal before merge, and the reviewed protocol text.
