---
target: RECUR-FIX-LOOP
verdict: changes-required
---

# Review: REVIEW-RECUR-FIX-LOOP-2

## Findings

### 1. Disabling integration review can strand an earlier fix’s proposal — major

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/reviews.py:120–132, 334–346, 603–605`, `skills/shape-and-execute/scripts/sae_lib/planning.py:93–100`, `skills/shape-and-execute/scripts/sae_lib/park_story.py:101–120`. The regression in `tests/test_fix_loop_guidance.py:234–243` covers disabling review before collecting a single fix.

**Breaks:** [CAUSE-CHECK] requires each proposal to reach one decision.

**Expected:** If the owner disables integration review while a proposal is waiting for the next round, surface that proposal in the decision flow. If review is later restored, keep proposals already routed to the decision flow out of the reviewer’s inputs.

**Actual:** Split an integration round into two fixes. Collect the first fix with a proposal while integration review is enabled. Collect defers the proposal, and the scheduler waits for the second fix. Disable integration review, then collect the second fix. No review runs, and neither command surfaces the first proposal as a decision. The reverse sequence can route the same proposal twice. Collect reports it as a decision while review is off, then the next reviewer receives it after review is enabled again.

**Suggested fix:** Use the existing collection and settings events to keep collect notices and review inputs consistent. When disabling integration review cancels a promised review, surface its deferred proposals through the existing decision flow. Add a split-round regression that changes the setting between collections.

## Notes

- Round-one findings 1, 4 and 5 are resolved. Finding 3 remains as the owner accepted it in the follow-up job’s boundaries.
- Verified both routing sequences in memory with the scheduler and proposal selection code. The CLI suite was not rerun in the read-only worktree.