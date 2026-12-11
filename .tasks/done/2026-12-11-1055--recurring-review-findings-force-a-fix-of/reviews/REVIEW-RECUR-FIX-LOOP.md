---
target: RECUR-FIX-LOOP
verdict: changes-required
---

# Review: REVIEW-RECUR-FIX-LOOP

## Findings

### 1. `changes: none` bypasses the Cause check — major

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/fix_answers.py:155–169`, `tests/test_recurring_fix_loop.py:245–257`.

**Breaks:** [CAUSE-REQUIRED], [EDGE-DISPUTED], and [EDGE-RECORDED-AFTER]. The result’s `changes` field describes what the worker changed. It cannot establish when the fix happened.

**Expected:** A done fix that received the paragraph needs a non-empty `## Cause`, including when the worker disputes every recurring finding. A job that records earlier work skips the paragraph at dispatch.

**Actual:** Any done result with `changes: none` skips the check and can advance the round. The recorded-work test dispatches a regular recurring fix, confirms that it gets the paragraph, and treats `changes: none` on resume as proof of earlier work.

**Suggested fix:** Identify work recorded after the fact before dispatch. Store whether the paragraph was sent and use that decision for resume, collect, and the next review’s pointers.

### 2. A proposal can be deferred to a review that will never run — major

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/fix_answers.py:172–176`, `skills/shape-and-execute/scripts/sae_lib/reviews.py:120–124, 326–332`, `skills/shape-and-execute/scripts/sae_lib/planning.py:54–96`.

**Breaks:** [CAUSE-CHECK]. Collect must surface the proposal as a decision when no same-target review will follow.

**Expected:** When the owner turns off integration reviews before collecting a running integration fix, collect reports its proposal as a decision.

**Actual:** The fix’s link to the earlier integration round is enough for collect to say the next review will judge the proposal and to defer the decision. The review scheduler honors the new setting and creates no round.

**Suggested fix:** Use the review scheduler’s eligibility rule when choosing the collect notice. Cover the setting change between dispatch and collect.

### 3. An open review captures fixes for owner amendments — major

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/fix_answers.py:31–39, 89–98, 201–207`, `tests/test_recurring_fix_loop.py:125–137`.

**Breaks:** [APPROACH-PARAGRAPH]. An amendment or walkthrough fix must stay outside the recurrence rule.

**Expected:** If the owner narrows a requirement while a job’s recurring round is still open, a fix registered solely to implement that amendment gets no approach paragraph.

**Actual:** Every `--fix-of <writer-job>` registered while its latest round is changes-required is bound to that round. The amendment fix inherits the review’s findings and can be refused for a missing Cause. The test only covers an amendment added when a newer round is already pending.

**Suggested fix:** Give registration an explicit way to record a fix that uses the writer’s workspace without answering its review. Use that stored choice for the prompt and proposal routing.

### 4. A proposal-only review has conflicting scope instructions — major

**Evidence:** `skills/shape-and-execute/references/roles/reviewer.md:68–75`, `skills/shape-and-execute/scripts/sae_lib/prompts.py:292–298, 387–410`.

**Breaks:** [CAUSE-CHECK]. A sound proposal must enter triage as a major finding even when the fix had no Cause requirement.

**Expected:** If a fix resolves the previous round’s findings and its proposal holds, the reviewer raises a major finding and cites the affected code and the earlier finding’s file when applicable.

**Actual:** The proposed approach is described as the `Suggested fix` of a finding, and the major-finding rule sits under the Cause instructions. A proposal-only prompt also says to check *only* the previous round’s findings. Once those findings are resolved, the reviewer can return a pass and leave the deferred proposal without a triage decision.

**Suggested fix:** Make the proposal check independent of the Cause check and state that it applies in findings-only rounds.

### 5. The fix prompt omits the default selection after triage — minor

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/fix_answers.py:74–98`, `skills/shape-and-execute/scripts/sae_lib/prompts.py:278–289`, `tests/test_recurring_fix_loop.py:192–215`.

**Breaks:** [APPROACH-PARAGRAPH] and the job’s requirement to carry the selected findings into the prompt and preserve them on resume.

**Expected:** If triage sets aside finding 1 and the default selection keeps finding 2, the dispatch and resume prompts identify finding 2 as the work to address.

**Actual:** The stored selection is correct, but the worker sees the whole review as the review to address. The prompt prints finding numbers only for an explicit `--findings` selection.

**Suggested fix:** Render the stored finding selection in the fix prompt for both default and explicit selections.

## Notes

- `[beyond Project Stakes]` `fix_answers.py:59–70` can reinterpret a canonical finding number as another finding’s title. For example, `--let-go '#1'` stores `1`, which can be remapped to finding 2 if its title is exactly `1`. This needs an unusual numbered review with a bare numeric title.
- The worker’s recorded results cover the CLI suite. This read-only review used source inspection and in-memory checks and did not rerun tests that create worktrees or task files.