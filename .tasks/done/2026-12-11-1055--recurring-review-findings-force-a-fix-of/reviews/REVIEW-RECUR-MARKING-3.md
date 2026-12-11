---
target: RECUR-MARKING
verdict: changes-required
---

# Review: REVIEW-RECUR-MARKING-3

## Findings

### 1. Prose basenames still miss recurrence in tasks without Git — minor

**Evidence:** `review_findings.py:148–152,233–242`. A read-only probe with `git=False` returned no mark for an earlier `README.md:20` citation and a later `See README.md for the wording.` Both refer to an existing file at the project root.

**Breaks:** EVIDENCE-PATHS requires file paths in prose to count toward recurrence.

**Expected:** The later finding is marked recurring and links to the earlier finding.

**Actual:** The corroboration step checks directory-qualified citations and Git-tracked paths. In this case, it discards the prose basename, so the next fix receives no Cause instruction for that finding.

**Suggested fix:** Let a valid line citation corroborate the same basename in prose. Add a regression for the no-Git replay alongside the qualified test-name exclusion.

## Notes

- A read-only probe confirmed that `See test_reviews.py for the case.` now matches `tests/test_reviews.py:20` and that `CacheTests.testRetry` produces no mark. The CLI replay requires temporary writes and was not rerun.
- [beyond Project Stakes] Round-two finding 2 remains set aside as recorded. The collision requires a mixed review with an unnumbered title identical to another finding’s number.