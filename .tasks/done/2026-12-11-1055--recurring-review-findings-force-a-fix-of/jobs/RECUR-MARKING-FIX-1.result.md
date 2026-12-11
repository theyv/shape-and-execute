---
status: done
summary: Fixed the three reviewed recurrence findings.
validation: pass
changes: made
resolved: []
---

# Result: RECUR-MARKING-FIX-1

Commit `23ff06e`.

## Review findings

1. Fixed. Reviews that share only a qualified test name produce no mark.
2. Fixed. Quoted citations keep the full filename through single ranges and comma-separated lists.
3. Fixed. Recurrence, triage and the park story use the explicit number or exact title. The mixed-round replay sets aside the titled finding and confirms that the numbered finding still triggers the Cause requirement.

## Validation evidence

- The three regressions failed before the fix. `python3 tests/run.py test_review_recurrence` passed all six tests after it.
- The worktree review and finish smoke test passed.
- `python3 tests/run.py` completed with 486 passes and three skips.
- `git diff HEAD^ HEAD --check` passed.

## Decisions taken

- [agent] A bare dotted name needs a file in the reviewed checkout or citation syntax that identifies it as a file. Citations with a directory or location can still name files that have moved.
- [agent] Recurrence marks store `number` for explicitly numbered findings and `title` for unnumbered findings. The changes in `fix_answers.py` apply that identity to finding selection and review handoff references.
