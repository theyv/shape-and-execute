---
id: INTEGRATION-FIX-2
covers: [FAST-MODE-FILE, APPROVE-BOTH]
verify:
  - python3 tests/run.py test_fast_lane test_sae test_output_plain test_control test_viewer_server
scope:
  - skills/shape-and-execute/scripts/sae_lib/planning.py
  - skills/shape-and-execute/scripts/sae_lib/graph.py
  - tests/test_fast_lane.py
---

# INTEGRATION-FIX-2: The fast-lane check catches a plan with no jobs

## Objective
Resolve finding 1 in `reviews/REVIEW-INTEGRATION-2.md`; finding 2 is let go.

## Inputs
- `reviews/REVIEW-INTEGRATION-2.md`, finding 1: `Expected`, `Actual`.
- `jobs/INTEGRATION-FIX-1.result.md`: how `sae check` lints fast-lane jobs in `shaping` now.
- `references/modes/fast.md` steps 3–5: `sae check` runs after the jobs are written.

## Scope
1. For a `lane=fast` task in `shaping`, `sae check` runs the same graph lint as the combined
   approval whenever the spec lint is clean, also with zero implementation jobs. So a spec with
   no job covering a requirement fails `sae check` before the one stop.
2. A spec-review due in `shaping` (`spec` review point on) still becomes due only after a clean
   check, as today.
3. Test: a fast-lane task in `shaping` with a valid spec and no jobs fails `sae check` with the
   coverage error that `sae approve <task> spec plan` reports.

## Boundaries
- Do not add a flag or command, because fast.md only runs `sae check` after the jobs exist.
- Do not change full-flow `sae check` in `shaping`, because the full flow plans later.
- Do not add a way to retire a crashed gate review (finding 2), because it was let go.

## Expected output
Commits on the job branch; the result names the changed condition.

## Validation
- [ ] `sae check` and the combined approval agree for a fast-lane task in `shaping` with zero jobs.
