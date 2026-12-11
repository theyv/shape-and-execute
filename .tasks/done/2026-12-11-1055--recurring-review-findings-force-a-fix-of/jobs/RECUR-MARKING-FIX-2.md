---
id: RECUR-MARKING-FIX-2
covers: [RECUR-MARK, EVIDENCE-PATHS]
verify:
  - python3 tests/run.py test_review_recurrence
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - skills/shape-and-execute/scripts/sae_lib/review_findings.py
  - tests/test_review_recurrence.py
---

# RECUR-MARKING-FIX-2: Keep prose basenames that match a repository path

## Objective

Make a basename in prose match a directory-qualified citation of the same file, while test names still produce no mark.

## Inputs

- `reviews/REVIEW-RECUR-MARKING-2.md`, finding 1. Read Evidence and Expected.
- `reviews/REVIEW-RECUR-MARKING.md`, findings 1 and 2, and `jobs/RECUR-MARKING-FIX-1.result.md`:
  this is the third finding on path extraction in `review_findings.py`.
- `specs.md`, [EVIDENCE-PATHS].

## Scope

1. Finding 1. Expected: `See test_reviews.py for the case.` matches an earlier citation of
   `tests/test_reviews.py:20` and produces a recurrence mark. Corroborate an ambiguous basename
   by a component suffix match against the repository's tracked paths or the directory-qualified
   citations in the same target's review history, not by its existence at the checkout root.
   Add a regression that holds the prose basename and the qualified test name
   (`CacheTests.testRetry`) together.
2. Three fixes in a row patched path extraction case by case. Before you change code, name in
   your result the rule that decides "is this token a file", and change that rule, not one
   more case. Write it under `## Cause`.

## Boundaries

- Do not change finding identity or triage selectors (finding 2), because the orchestrator set it
  aside as beyond Project Stakes.
- Do not touch prompts, references, `fix_loop.py` or `fix_answers.py`, because
  RECUR-FIX-LOOP-FIX-1 owns them.

## Expected output

Commits on the task branch with the fix and its regression; the result has `## Cause` and lists
finding 1 as fixed or disputed.

## Validation

- [ ] The new regression fails without the fix.
- [ ] Every earlier case in `test_review_recurrence.py` still passes.
- [ ] `python3 tests/run.py` passes.
