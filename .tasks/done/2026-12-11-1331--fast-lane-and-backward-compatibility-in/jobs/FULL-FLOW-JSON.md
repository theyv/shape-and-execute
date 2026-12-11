---
id: FULL-FLOW-JSON
covers: [APPROVE-BOTH, LANE-SETTING]
verify:
  - python3 tests/run.py test_fast_lane test_sae test_output_plain test_control
scope:
  - skills/shape-and-execute/scripts/sae_lib/planning.py
  - tests/test_fast_lane.py
---

# FULL-FLOW-JSON: Single approvals and sae set keep their JSON fields

## Objective
Restore the full-flow JSON responses that `jobs/FINAL-VALIDATION.result.md` "Full-flow baseline
comparison" names, so the brief's unchanged-output invariant holds.

## Inputs
- `jobs/FINAL-VALIDATION.result.md`, section "Full-flow baseline comparison".
- `brief.md` "Invariants".
- `reviews/REVIEW-LANE-CLI.md` finding 3 (the same `gates` field, let go earlier; this job
  supersedes that let-go).

## Scope
1. `sae approve <task> spec --json` and `sae approve <task> plan --json` return `gates` only for
   the combined call (`spec plan`); single calls return their fields as at `c7a3a01`.
2. `sae set <task> ... --json` returns `removed` only when the lane switch removed a gate
   review; an ordinary settings change returns `changes` and `settings` as before.
   `settings.lane` stays: the spec requires it.
3. Tests: the key sets of both single approvals and of an ordinary `sae set`; `gates` present
   on the combined call; `removed` present when a switch removes a pending review.

## Boundaries
- Do not change text output, because the validation found it unchanged.

## Expected output
Commits on the job branch; the result lists the key sets before and after.

## Validation
- [ ] The JSON key sets of the three full-flow commands match `c7a3a01`, plus `settings.lane`.
