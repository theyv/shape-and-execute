---
target: LANE-CLI
verdict: changes-required
---

# Review: REVIEW-LANE-CLI

## Findings

### 1. The dispatch notice promises an integration review even when it is off — major

**Evidence:** `progress.py:541–554`, `reviews.py:321`, `tests/test_fast_lane.py:412–415`

**Breaks:** [LANE-REVIEW-POINTS], [FAST-JOB-REVIEW-NOTICE]. The owner can turn off any review point in the fast lane. The first dispatch must describe the review coverage the task will get.

**Expected:** With `review=off`, the first dispatch tells the owner that job reviews are off and how to enable them. **Actual:** It also says an integration review will check the whole change, even though `sae` will skip that review. The suggested `review=all-jobs` command preserves the integration setting, so following it still leaves integration review off.

**Suggested fix:** Include the integration-review sentence only when `integration` is enabled. Add a first-dispatch test with `review=off` alongside the default case.

### 2. Combined approval records plan errors as spec errors — minor

**Evidence:** `graph.py:463–474`, `graph.py:509–519`, `task-views.js:639`, `tests/test_fast_lane.py:266–275`

**Breaks:** [APPROVE-BOTH]. The combined call runs distinct spec and plan checks, and the task record labels them separately.

**Expected:** A clean spec with an invalid job records zero spec errors and reports the job error under the plan check. **Actual:** Both events get the merged error and warning counts. For a job that covers an unknown requirement, the viewer timeline says the spec check found an error even though `sae approve <task> spec` accepts that same spec.

**Suggested fix:** Keep each gate’s counts for its event and merge the diagnostics only for the CLI report. Extend the existing invalid-job test to assert both event counts.

### 3. Single-gate approval changes the JSON response — minor

**Evidence:** `planning.py:200–202`, `tests/test_fast_lane.py:222–238`, `brief.md` “Invariants”

**Breaks:** [APPROVE-BOTH]. Single approvals must retain their existing behavior, including the full-flow approval output.

**Expected:** `sae approve <task> spec --json` and `sae approve <task> plan --json` keep their existing response fields. **Actual:** Both gain a `gates` field. The regression test for single approvals checks text output only.

**Suggested fix:** Add `gates` only for the combined call and check the response fields for both single-gate commands.

## Notes

- `git diff --check` passed. A read-only probe reproduced finding 1 against the job branch. The sandbox test suites were not rerun because they create files.