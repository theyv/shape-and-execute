---
id: LANE-CLI-FIX-1
covers: [FAST-JOB-REVIEW-NOTICE, LANE-REVIEW-POINTS, APPROVE-BOTH]
verify:
  - python3 tests/run.py test_fast_lane test_sae test_output_plain test_control test_viewer_server
scope:
  - skills/shape-and-execute/scripts/sae_lib/progress.py
  - skills/shape-and-execute/scripts/sae_lib/graph.py
  - tests/test_fast_lane.py
---

# LANE-CLI-FIX-1: Fix findings 1 and 2 of REVIEW-LANE-CLI

## Objective
Resolve findings 1 and 2 in `reviews/REVIEW-LANE-CLI.md`; finding 3 is let go.

## Inputs
- `reviews/REVIEW-LANE-CLI.md`, findings 1 and 2: read `Expected`, `Actual`, `Suggested fix`.
- `specs.md`: FAST-JOB-REVIEW-NOTICE, LANE-REVIEW-POINTS, APPROVE-BOTH.
- `jobs/LANE-CLI.result.md`: how the notice and the combined approval work now.

## Scope
1. **Finding 1.** The first-dispatch notice (`progress.fast_lane_notice`) says that the
   integration review checks the whole change only when the `integration` review point is on.
   The command it suggests for turning job reviews on must give the owner job reviews without
   implying an integration review that stays off. Tests: the default case (`integration` on)
   and `review=off`.
2. **Finding 2.** The combined `sae approve <task> spec plan` records each gate's own error and
   warning counts in its own event: spec-check counts in the spec event, plan-check counts in
   the plan event. Merge the diagnostics only for the CLI report. Extend the invalid-job test:
   a clean spec with an invalid job records zero spec errors and the job error under the plan.

## Boundaries
- Do not change the `gates` field in single-approval JSON (finding 3), because it was let go:
  an added field breaks no reader.
- Do not touch the lane entry message or `sae set lane=fast` output, because
  `LANE-ENTRY-AND-CRITERIA` changes them after this merges.

## Expected output
Commits on the LANE-CLI job branch; the result says per finding what changed.

## Validation
- [ ] With `review=off`, the first-dispatch notice names no integration review.
- [ ] The viewer timeline for a clean spec and an invalid job shows no spec-check error.
