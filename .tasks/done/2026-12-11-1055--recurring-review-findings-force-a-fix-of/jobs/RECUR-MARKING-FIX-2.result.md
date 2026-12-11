---
status: done
summary: Bare Evidence filenames use tracked paths or same-target citations.
validation: pass
changes: made
resolved: []
---

# Result: RECUR-MARKING-FIX-2

Commits `4574fd6` and `2d3684b`. Fixed finding 1 in `reviews/REVIEW-RECUR-MARKING-2.md`.

## Cause

The extractor decided whether a token was a file while parsing each finding in isolation. File-shaped spelling admitted qualified test names. Checking the checkout root to resolve that ambiguity then dropped real files in subdirectories.

## Decisions taken

- [agent] Round 1 finding 1 and round 2 finding 1 share the file identification rule. Round 1 finding 2 was a citation parsing error. The earlier fix for quoted line lists still applies.
- [agent] Parse citations first. Confirm a bare name by matching the final path component of a tracked file or a directory-qualified citation in the target's current or earlier rounds. Either round can supply the qualified spelling. Recurrence still requires an earlier finding.
- [agent] The numeric title collision in round 2 finding 2 was set aside by the orchestrator and stays outside this job's scope.

## Validation evidence

- The replay failed before the implementation because both basename marks were missing. The updated replay covers qualified citations on either side of the match, a tracked file in a subdirectory, a qualified test name in prose and inline code, and a basename cited only by another target.
- `python3 tests/run.py test_review_recurrence` passed all six tests.
- `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish` passed.
- `python3 tests/run.py` completed with 491 passes and three skips.
- `git diff HEAD~2 HEAD --check` passed.
