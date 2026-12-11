---
status: done
summary: Keep fix routing errors local and record one-off routing exceptions.
validation: pass
changes: made
resolved: []
---

# Result: FIX-ROUTING-FIX-1

Implemented in `298883b`. Addressed all four findings in REVIEW-FIX-ROUTING.

## Validation evidence

- `python3 tests/run.py test_routing test_integration_fixes test_writer_launch` passed all 54 tests.
- `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish` passed.
- `git diff HEAD^ HEAD --check` passed.
- Regression tests exercised startup with a recoverable fix error, startup with invalid user configuration, Task Fix provider saves, unavailable routes from each source, full and partial pins after a Free mode change, and the persisted route exception for a one-off dispatch. Text and structured ready output retained independent jobs.

## Decisions taken

- [agent] Reuse the user configuration validator when startup encounters a fix routing error. A valid configuration leaves the error on its fix. Invalid user configuration still stops startup.
