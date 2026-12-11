---
id: PLAN
covers: []
verify: []
---

# PLAN: Plan commit-bound verification and the suite trim

## Objective

Turn the approved spec into a registered and linted execution graph.

## Inputs

- `intent.md`, `specs.md`, and `.tasks/repo/profile.md`.
- The planner protocol, applicable repository instructions and relevant decision records.

## Scope

Assign requirement coverage, writer ownership, validation, review and execution dependencies.

## Boundaries

Write planning artifacts only in the task folder. Use `sae` to register jobs and check the plan.

## Expected output

A shared brief, a plan, registered job files and a planner result.

## Validation

- [ ] `sae check` reports no errors.
- [ ] Jobs and orchestrator checkpoints cover the spec and its routing decisions.
