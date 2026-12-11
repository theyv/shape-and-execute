---
id: FIRST-RUN-WALKTHROUGH
covers: []
verify:
  - bash -n tests/tools/walkthrough/walkthrough.sh
---

# FIRST-RUN-WALKTHROUGH

## Objective

Prepare both first-run and upgrade walkthroughs for the owner to check the optional Fix provider.

## Inputs

- The owner walkthrough rule in `.tasks/repo/profile.md`.
- `tests/tools/walkthrough/README.md` and [FIX-PROVIDER-SETTINGS] in the spec.

## Scope

After integration review and its fix rounds, use the existing walkthrough
tool to prepare `fresh` and `upgrade` sandboxes from the integrated ref.
Record the state established without a login and the steps the owner will
exercise after the hold takes effect.

## Boundaries

Use the walkthrough's isolated home. The owner handles any harness
sign-in. If a previous owner sandbox occupies a requested scenario,
preserve it and report the conflict. To prepare both scenarios despite a
collision, run a temporary copy of the walkthrough tool with a separate,
short sandbox root. Keep the tool's isolation checks and scenario behavior.
This job is validation only.

## Expected output

A job result with the two scenarios, their prepared ref, and a short owner
checklist. The orchestrator sets the hold after this job.

## Validation

In both scenarios, confirm the absence of a configured Fix provider presents
Inherit job. Try saving a Global default, a Project choice and a current
Task choice, and verify that the scopes behave as in the spec. Record which
of these checks were prepared for the owner.
