---
status: done
summary: Collect records and reports recurring findings for job and integration review rounds.
validation: pass
changes: made
resolved: []
---

# Result: RECUR-MARKING

Commit `10fbe4c`.

## Validation evidence

- `python3 tests/run.py test_review_recurrence` passed all five tests. The CLI replay linked round 2 finding 1 to round 1 finding 3 at limits 3 and 10. The tests cover earlier severity, target isolation, all earlier rounds, a changes-limited integration round, and text and JSON notices.
- `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish` passed.
- `python3 tests/run.py test_fix_loop_guidance test_fix_loop_exits test_reviews test_review_rounds_setting` passed all 59 tests.

## Decisions taken

- [agent] Each round stores `recurring_findings`. Entries use a string `number`, sorted repository-relative `files`, and `earlier` references with `round` and `number`. A suffix match records the longer spelling. An unnumbered heading uses its position for the recurrence reference.
- [agent] Text collect writes one notice per finding to stderr. JSON collect includes those notices in `messages`.
