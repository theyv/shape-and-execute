---
target: integration
verdict: changes-required
---

# Review: REVIEW-INTEGRATION-2

## Findings

### 1. The job branch can advance after collect accepts a pass — major

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/reviews.py:658–663,315–321,717–724,244–249`; `skills/shape-and-execute/scripts/sae_lib/verification.py:61–71`

**Breaks:** COLLECT-SKIP. The passing record must cover the job branch tip that gets merged.

**Expected:** The merge uses the commit whose verification collect accepted. If the branch advances, the new tip must be verified before it can merge.

**Actual:** The detached-worktree case is fixed. With job review enabled, collect can reuse a pass for commit A and queue the review. If the owner commits B on the job branch while the review is running, collecting the passing review merges B. The merge resolves the branch again and never compares its tip with the accepted commit.

**Also in:** `skills/shape-and-execute/scripts/sae_lib/reviews.py:665–684` records both HEADs during fallback verification but accepts a successful run after the tip changes on the same branch. This can happen when the owner commits while a long suite is running.

**Suggested fix:** Carry the accepted commit to the merge and refuse a moved tip with a retry instruction. Accept a fallback run only when its start and end commits match the expected branch tip.

## Notes

- Finding 2 is resolved. `sae finish` excludes standalone and fallback verification logs from staging and keeps them on disk. The fix job reports that its regression tests passed. This read-only review ran `git diff --check` and did not rerun tests that write fixtures.