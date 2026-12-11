---
id: RECUR-MARKING-FIX-1
covers: [RECUR-MARK, EVIDENCE-PATHS]
verify:
  - python3 tests/run.py test_review_recurrence
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - skills/shape-and-execute/scripts/sae_lib/*.py
  - tests/test_review_recurrence.py
  - tests/test_fix_loop_exits.py
---

# RECUR-MARKING-FIX-1: Fix findings 1–3 of the RECUR-MARKING review

## Objective

Make recurrence marks ignore test names, keep full quoted paths, and use the same finding identity as triage.

## Inputs

- `reviews/REVIEW-RECUR-MARKING.md`, findings 1, 2 and 3. Read Evidence and Expected of each.
- `specs.md`, [RECUR-MARK] and [EVIDENCE-PATHS].
- `jobs/RECUR-MARKING.md` and its result, for the design of the marks.

## Scope

1. Finding 1. Expected: findings that share only a test name produce no mark. A qualified test
   name such as `CacheTests.testRetry` (letters-only method name) must not count as a file. Add a
   regression for that case.
2. Finding 2. Expected: `` `src/old view.py:14,18–20` `` and `` `src/old view.py:14–20` `` both
   identify `src/old view.py`. Parse the full line-range list inside a quoted citation before
   you extract the path. Add a regression with a quoted filename with spaces and several ranges.
3. Finding 3. Expected: a recurrence mark identifies the same finding that triage selects.
   Use one finding identity for recurrence, triage (`fix_loop.py`) and `park_story.py`: keep
   explicit numbers, and carry the title for unnumbered findings. Also in: `park_story.py:160–165`.
   No two references in one round may collide (an unnumbered heading before an explicit `1`).
   Add a replay that sets aside a recurring unnumbered finding with `--let-go` and checks that the
   stored mark identifies it without ambiguity.

## Boundaries

- Do not handle unreadable earlier review files (finding 4), because the orchestrator set it
  aside as beyond Project Stakes.
- Do not change prompts, references or the result template, because RECUR-FIX-LOOP owns them.
- Do not change the fix-job trigger or the review handoff, because RECUR-FIX-LOOP owns them. If a
  change to the finding identity forces an edit in code that RECUR-FIX-LOOP already changed on
  the task branch, keep that edit minimal and name it in your result.

## Expected output

Commits on the task branch with the three fixes and their regressions; the result file lists
each finding as fixed or disputed, with the reason.

## Validation

- [ ] Each of findings 1–3 has a regression that fails without the fix.
- [ ] `python3 tests/run.py` passes.
