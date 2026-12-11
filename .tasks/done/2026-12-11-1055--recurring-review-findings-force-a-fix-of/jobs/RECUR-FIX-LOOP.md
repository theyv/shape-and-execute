---
id: RECUR-FIX-LOOP
covers: [APPROACH-PARAGRAPH, CAUSE-REQUIRED, CAUSE-CHECK, TEXTS-AGREE, OLD-TRIGGER-GONE]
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
  - README.md
---

# RECUR-FIX-LOOP: Carry recurring findings through the fix and review

## Objective

Use the stored recurrence marks to guide a fix, require its diagnosis and carry
the diagnosis and proposals into the next review.

## Inputs

- `specs.md`, [APPROACH-PARAGRAPH] through [OLD-TRIGGER-GONE], edge cases and
  the approved text in Technical contract.
- `brief.md`, Invariants, and the round marks delivered by RECUR-MARKING.
- `sae_lib/planning.py`, `fix_loop.py`, `park_story.py`, `progress.py`,
  `prompts.py` and `reviews.py` for job registration, triage, dispatch and collect.
- The agentic-systems-guidelines skill for the required text review.

## Scope

Implement split finding selection in both forms of `job add --fix-of`. Keep finding
numbers bound to the review round the fix answers. Use the selected set for
prompt fill-ins and historical result pointers, including
earlier fixes that answered the cited findings. Keep the first dispatch's
paragraph and selection on resume. Gate a done collect with no non-empty Cause
section before it advances or merges the fix. Route Cause and proposal pointers
and let-go reasons to the next review of the same target. Use that review's
routing to decide which proposal notice collect prints.

Replace the old count trigger and its stickiness. Own the approved paragraph,
all new dispatch instructions and the four protocol and template edits. Keep
the user-facing review-loop description in README in sync. Complete the
agentic-systems review before the owner sees the prompt diff. The orchestrator
handles the hold described in `plan.md`.

## Boundaries

Keep the round-limit park and park story. Use existing review triage for the
next finding. Keep the paragraph off fixes outside review rounds and fixes
recorded after the fact. No new proposal gate or migration.

## Expected output

A tested fix and review loop with its matching prompt, protocol and result
texts. Include the text review evidence in the job result.

## Validation

- [ ] Check the exact approved paragraph and its placement after scope. Test
      both fix forms, explicit split selections, default selection with
      let-go, non-sticky dispatch, and a resume after triage changes.
- [ ] Check exit 3 and the resume command for missing and empty Cause sections,
      with the fix still unmerged. Cover valid no-shared-cause, done without
      the paragraph, parked, failed and recorded-after-work cases.
- [ ] Test the next review's pointers, all answered recurring findings and
      let-go reasons. Register both jobs of a split before collecting either fix
      and check the next review waits for both. Check proposal notices for an
      ordinary writer with a job review and with only an integration review.
- [ ] Run the anonymous CLI replay through a case-only fix and a next review
      that marks recurrence again. Check the subsequent fix gets the paragraph.
      Keep the existing round-limit and park-story tests.
- [ ] Record the findings and outcome of the agentic-systems text review.
      Check that the old trigger no longer appears in skill text. Include the
      execute.md wording on smallest and minimal changes in the owner diff.
