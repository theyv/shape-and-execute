---
id: INTEGRATION-FIX-1
covers: [COLLECT-SKIP, VERIFY-COMMAND]
verify:
  - python3 tests/run.py test_verify
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - skills/shape-and-execute/scripts/sae_lib/**
  - tests/test_verify.py
  - tests/test_worktree_cleanup.py
---

# INTEGRATION-FIX-1: Reuse a pass only for the merged tip, and keep verify logs out of the record

## Objective

Answer both findings of `reviews/REVIEW-INTEGRATION.md` on the task branch.

## Inputs

- `reviews/REVIEW-INTEGRATION.md`, findings 1 and 2: each `Expected` and every `Also in` place.
- COLLECT-SKIP and VERIFY-COMMAND in `specs.md`; AGENTS.md (public repository, no raw logs).

## Scope

1. Finding 1: collect reuses a pass record only when the recorded commit is also the tip of the
   job's branch, the commit that merge will use. When the job worktree is not on its branch,
   collect does not reuse a record; it says so and names how to restore the branch.
2. Finding 2: `jobs/<JOB>.verify.log` files, from `sae verify` and from collect (Also in:
   `reviews.py:659–669`), never enter a commit of the task record. They stay on disk for local
   diagnosis.

## Boundaries

- The smallest correct change for each; no new mechanism beyond what the Expected needs.
- Tests: at most one new test case per finding, in an existing test where it fits (worker role,
  test rule).

## Expected output

Commits on your branch and a result that names, per finding, what changed.

## Validation

- [ ] A pass record at a commit that is not the branch tip is not reused.
- [ ] After `sae finish` of a task with a verify log, the log is not in the committed record.
