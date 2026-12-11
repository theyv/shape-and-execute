---
target: integration
verdict: pass
---

# Review: REVIEW-INTEGRATION-4

## Notes

The late merge restores the baseline JSON fields for single approvals and ordinary settings changes. Combined approvals still return `gates`, and lane switches return `removed` when they retire a pending review.

`git diff --check` passed. The job result reports 91 passing tests. This read-only review did not rerun tests that require writable fixtures.