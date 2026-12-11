---
id: INTEGRATION-FIX-1
covers: [FAST-MODE-FILE, LANE-REVIEW-POINTS, APPROVE-BOTH]
verify:
  - python3 tests/run.py test_fast_lane test_sae test_output_plain test_control test_viewer_server
scope:
  - skills/shape-and-execute/references/modes/fast.md
  - skills/shape-and-execute/scripts/sae_lib/graph.py
  - skills/shape-and-execute/scripts/sae_lib/planning.py
  - skills/shape-and-execute/scripts/sae_lib/config.py
  - tests/test_fast_lane.py
---

# INTEGRATION-FIX-1: Fix the three findings of REVIEW-INTEGRATION

## Objective
Resolve findings 1–3 in `reviews/REVIEW-INTEGRATION.md`.

## Inputs
- `reviews/REVIEW-INTEGRATION.md`: findings 1–3, with `Expected`, `Actual`, `Also in`.
- `specs.md`: FAST-MODE-FILE, LANE-REVIEW-POINTS, APPROVE-BOTH, DECISION-ONE-STOP, AMEND-1.
- `references/modes/fast.md` steps 4–7.

## Scope
1. **Finding 1 (graph checked before the one stop).** `sae check <task>` for a `lane=fast` task
   in `shaping` also runs the graph lint that the combined approval runs (coverage, needs,
   objectives), whenever job files exist. It stays read-only. The combined approval keeps the
   same checks. fast.md step 4 already says `sae check` until no errors; make sure it runs
   before the summary. Test: a valid spec with a job that covers an unknown requirement fails
   `sae check` in `shaping`, not only `sae approve <task> spec plan`.
2. **Finding 2 (gate reviews left by the full flow).** A switch to `lane=fast` removes each
   `REVIEW-SPEC` or `REVIEW-PLAN` job that the new review points turn off and that is still
   pending (never dispatched); it says so in its output. A gate review that already ran or is
   running stays, with its record; fast.md says in one line: collect it with the usual
   commands and bring its findings to the one stop. **Also in:** `REVIEW-PLAN` in `planning`.
   Tests: pending `REVIEW-SPEC` removed by the switch, approval then passes; a dispatched one
   stays.
3. **Finding 3 (plan-review finding that changes a requirement).** fast.md step 6, plan-review
   path: findings about the jobs are fixed inline as now; a finding the orchestrator agrees
   with that changes a requirement goes through the revised-summary step (update intent,
   spec and jobs, show the revised summary, ask again) before `sae approve <task> plan`.

## Boundaries
- Do not add a new command or flag, because `sae check` already is the read-only lint the
  prompt names.
- Do not remove failed gate reviews or rewrite review records, because the record of a review
  that ran must stay.
- Keep the fast.md changes to a few lines, because the Project Stakes ask that every prompt
  line earns its place.

## Expected output
Commits on the task branch workspace this fix job gets; the result says per finding what
changed and quotes the new fast.md lines.

## Validation
- [ ] The no-review path reaches `sae approve <task> spec plan` without a refusal that
      `sae check` did not show first.
- [ ] A switch to the fast lane after a full-flow `sae check` made `REVIEW-SPEC` pending does
      not block the approval.
