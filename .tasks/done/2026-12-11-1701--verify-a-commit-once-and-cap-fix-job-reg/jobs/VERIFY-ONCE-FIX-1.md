---
id: VERIFY-ONCE-FIX-1
covers: [VERIFY-COMMAND, COLLECT-SKIP]
verify:
  - python3 tests/run.py test_verify
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - skills/shape-and-execute/scripts/sae_lib/**
  - tests/test_verify.py
---

# VERIFY-ONCE-FIX-1: A verify run passes only when its whole command finished

## Objective

Answer the three findings of `reviews/REVIEW-VERIFY-ONCE.md` on the VERIFY-ONCE branch.

## Inputs

- `reviews/REVIEW-VERIFY-ONCE.md`, findings 1 to 3: each `Expected` and every `Also in` place.
- VERIFY-COMMAND and COLLECT-SKIP in `specs.md`; the VERIFY-ONCE result.

## Scope

1. Finding 1: a verify command whose shell exits while a child still holds its output open stays
   under the configured timeout; it never reports a pass early. This holds for `sae verify` and
   for collect (`reviews.py:659–664`, Also in). On timeout or interruption the whole process
   group is stopped.
2. Finding 2: the kill regression test checks that the guard still refuses a retry after the CLI
   dies and before the original command group ends. It must fail if the guard were released early.
3. Finding 3: a record lists only the commands that ran, in order, through the failed one.

## Boundaries

- Keep the design simple: if the supervisor process can be replaced by something smaller that
  meets the same Expected (for example the child group inheriting the lock file descriptor),
  prefer it and say why in the result.
- Tests: change the existing tests in `tests/test_verify.py`; add at most one test case per
  finding, because the worker role's test rule asks for one test per defect class.

## Expected output

Commits on the VERIFY-ONCE branch and a result that names, per finding, what changed.

## Validation

- [ ] The `sleep 2 &` probe from finding 1 with a 1 s timeout reports a timeout, not a pass.
- [ ] The kill test fails when the guard is released at CLI death (check by a temporary edit, then revert).
