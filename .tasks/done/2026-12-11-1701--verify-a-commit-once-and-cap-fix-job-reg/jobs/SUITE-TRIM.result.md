---
status: done
summary: Removed 54 cases from the passing baseline and retained every CLI main path.
validation: pass
changes: made
resolved: [.tasks/findings/2026-12-11-1723--viewer-tests-fail-on-an-abandoned-task-r.md]
---

# Result: SUITE-TRIM

Commit `a2c5e19`.

## Validation evidence

| `python3 tests/run.py` | Tests | Passed | Skipped | Wall time | Workers |
|---|---:|---:|---:|---:|---:|
| Baseline after the two required deletions | 571 | 568 | 3 | 508.4 s | 10 |
| After the trim | 517 | 517 | 0 | 565.4 s | 10 |

- The first full run followed only the two specified deletions in `test_graph_cards.py` and `test_header_overview.py`.
- The completed full runs ran in sequence on the same machine with the default runner settings. Background load varied. The post-trim run took 57.0 s longer. The repo profile records the measured post-trim time.
- The smoke command passed in 14.4 s. `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish`
- Seven focused tests passed. The retained suite has successful invocations for all 38 runnable CLI command and subcommand paths. `git diff --check` passed.

## Decisions taken

- [agent] Drop migration guarantees for old configs and records, checks tied to archived task data, cosmetic assertions, and duplicate or unusually narrow scenarios. Keep graceful rejection of an old config, current-task coverage, and protections for user work and task state.
- [agent] Fold the review-limit boundary, graph hover links, finished card rendering, and approved spec review mark into existing tests that already build the required state.
