---
id: RECUR-FIX-LOOP-FIX-1
covers: [APPROACH-PARAGRAPH, CAUSE-REQUIRED, CAUSE-CHECK, EDGE-DISPUTED, AMEND-1]
verify:
  - python3 tests/run.py test_review_recurrence test_recurring_fix_loop test_fix_loop_guidance test_reviews test_review_rounds_setting
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - skills/shape-and-execute/scripts/sae_lib/*.py
  - skills/shape-and-execute/references/roles/worker.md
  - skills/shape-and-execute/references/roles/reviewer.md
  - skills/shape-and-execute/references/modes/execute.md
  - skills/shape-and-execute/templates/job-result.md
  - tests/test_recurring_fix_loop.py
  - tests/test_fix_loop_guidance.py
  - tests/test_reviews.py
---

# RECUR-FIX-LOOP-FIX-1: Fix findings 1, 2, 4 and 5 of the RECUR-FIX-LOOP review

## Objective

Make the Cause requirement, the proposal routing and the fix prompt follow the review's findings 1, 2, 4 and 5.

## Inputs

- `reviews/REVIEW-RECUR-FIX-LOOP.md`, findings 1, 2, 4 and 5. Read Evidence and Expected of each.
- `specs.md`, [APPROACH-PARAGRAPH], [CAUSE-REQUIRED], [CAUSE-CHECK], [EDGE-DISPUTED],
  [EDGE-RESUME], and [AMEND-1] under `## Amendments` (it replaces [EDGE-RECORDED-AFTER]).
- `jobs/RECUR-FIX-LOOP.result.md`, "Decisions taken", for the current design.

## Scope

1. Finding 1. Expected: a done fix that got the paragraph needs a non-empty `## Cause`, also
   when the worker disputes every recurring finding and reports `changes: none`. Remove the
   `changes: none` exemption. Per [AMEND-1], a fix recorded after the fact gets the paragraph
   like any other fix and answers "no shared cause: work recorded after the fact"; add no new
   registration option. Update the regression that treats `changes: none` as proof of
   earlier work.
2. Finding 2. Expected: when no same-target review will follow (for example, integration
   reviews were turned off between dispatch and collect), collect reports the proposal as a
   decision. Use the review scheduler's own eligibility rule to choose the collect notice.
   Test the setting change between dispatch and collect, for a job review and an integration
   round.
3. Finding 4. Expected: when a fix resolves the previous round's findings and its Approach
   proposal holds, the reviewer raises a major finding, also in a round with no Cause
   requirement. Make the proposal check in `reviewer.md` and the review prompt independent
   of the Cause check, and remove the conflict with "check only the previous round's
   findings". Also in: `prompts.py` review prompt lines 292–298 and 387–410.
4. Finding 5. Expected: after triage sets aside finding 1 and the default selection keeps
   finding 2, the dispatch and resume prompts name finding 2 as the work. Render the stored
   selection in the fix prompt for default and explicit selections.

## Boundaries

- Do not fix finding 3 (amendment fixes while a round is open), and add no `sae job add`
  option, because the owner set it aside for a simpler design.
- Do not change the approved paragraph text, because the owner kept it as approved.
- Do not handle a bare numeric finding title (the review's note), because it is beyond the
  Project Stakes.
- Do not change recurrence marking or finding identity in `review_findings.py`, because
  RECUR-MARKING-FIX-1 owns them. If it is merged before you start, build on its identity.
- Keep prompt edits small; each added line must earn its place, because the owner already
  reviewed and accepted the prompt diff.

## Expected output

Commits on the task branch with the four fixes and their regressions. The result lists each
finding as fixed or disputed, with the reason, and every prompt or reference line you changed.

## Validation

- [ ] Each of findings 1, 2, 4 and 5 has a regression that fails without the fix.
- [ ] `python3 tests/run.py` passes.
