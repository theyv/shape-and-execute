---
target: integration
verdict: changes-required
---

# Review: REVIEW-INTEGRATION

## Findings

### 1. Collect can reuse a pass for a different commit than it merges — major

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/reviews.py:640–657,244–248`, `skills/shape-and-execute/scripts/sae_lib/verification.py:61–71`

**Breaks:** COLLECT-SKIP. The passing record must cover the current tip of the job branch.

**Expected:** Before accepting verification, collect confirms that the job worktree is on the expected branch and that the branch tip matches the checked commit.

**Actual:** Collect discards the branch returned by `workspace_of` and compares the record only to the worktree’s `HEAD`. If a job branch has commits A and B, and the worktree is detached at A while diagnosing a regression, a passing run at A can satisfy collect. The merge then uses the named branch at B.

**Suggested fix:** Check that the worktree is on the expected branch before reusing a record or running fallback verification. If the checkout differs, ask the caller to restore the expected branch before collecting.

### 2. A worker’s failed verification can enter the public task history — major

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/verification.py:100–122,144–152`, `skills/shape-and-execute/scripts/sae_lib/lifecycle.py:583–591,621–638`

**Breaks:** The public repository rule against committing raw logs.

**Expected:** Failed verification output stays available locally for diagnosis and stays out of the committed task record.

**Actual:** A standalone failure writes raw command output to `jobs/<JOB>.verify.log`. A later pass leaves that file in place, and `sae finish` stages the entire task record after removing only recognized harness logs. A failure during routine worker iteration can therefore leave private test output in the commit even when collect succeeds on the first attempt.

**Also in:** `skills/shape-and-execute/scripts/sae_lib/reviews.py:659–669` uses the same log writer for fallback verification.

**Suggested fix:** Keep generated verification logs out of task-record staging while retaining the local log path and retry diagnostics.

## Notes

- `SKILL.md:67` still describes exit 5 solely as a collect re-run failure. Standalone `sae verify` also returns exit 5 and leaves the worker to fix and retry. The execution-mode guidance already scopes its resume instruction to collect.
- `git diff --check` and `sae verify --help` passed. The suite-speed result reports 521 passing tests and a reduction from 331.4 s to 132.7 s with 10 workers. This read-only review did not rerun tests that write fixtures. The planned `FINAL-CHECK` still needs to confirm reuse through the integrated CLI.