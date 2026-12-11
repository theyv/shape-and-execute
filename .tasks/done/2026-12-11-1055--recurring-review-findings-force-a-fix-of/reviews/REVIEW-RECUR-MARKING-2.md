---
target: RECUR-MARKING
verdict: changes-required
---

# Review: REVIEW-RECUR-MARKING-2

## Findings

### 1. The test-name filter drops valid file basenames in prose — major

**Evidence:** `review_findings.py:139–143`. A read-only probe extracted no path from `See test_reviews.py for the case.` even though `tests/test_reviews.py` exists. The positive basename fixture in `test_review_recurrence.py:24–31` creates `view.py` at the repository root.

**Breaks:** EVIDENCE-PATHS requires paths in prose and component-based suffix matching.

**Expected:** A basename in prose can match a directory-qualified citation for the same file.

**Actual:** The existence check looks for the basename at the checkout root. An earlier citation to `tests/test_reviews.py:20` and a later reference to `test_reviews.py` produce no recurrence mark.

**Suggested fix:** Corroborate an ambiguous basename against repository paths or a directory-qualified citation from the same target’s review history. Test the prose basename and the qualified test name together.

### 2. A numeric title still collides with an explicit finding number in triage — minor

**Evidence:** `fix_loop.py:257–261` and `fix_loop.py:292–306`. A read-only probe with headings `### 1 — major` and `### 1. Slow cache — major` produced distinct recurrence references. Triage rejected `--let-go 1` as ambiguous, and its stored-decision lookup maps `1` only to the numbered finding.

**Breaks:** The job requires recurrence and triage to use the same finding identity.

**Expected:** Triage can select either finding represented by a recurrence mark, and the decision keeps that identity when the fix job reads it.

**Actual:** Selecting `Slow cache` by title works. The unnumbered finding titled `1` has no unambiguous selector and cannot be set aside.

**Suggested fix:** Give triage an explicit title selector for ambiguous input and preserve the reference type in the recorded decision. Add a mixed-round regression that sets aside each finding independently.

## Notes

- Read-only probes confirmed that the original qualified test name is excluded in prose and inline code, and that both quoted line-range formats preserve `src/old view.py`. The layout and suffix-matching tests passed. The CLI replay suite requires temporary writes and was not rerun.
- [beyond Project Stakes] Round-one finding 4 remains set aside as recorded. An unreadable historical review can interrupt collection, with task state preserved.