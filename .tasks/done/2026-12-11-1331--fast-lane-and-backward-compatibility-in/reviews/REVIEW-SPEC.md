---
target: spec
verdict: changes-required
---

# Review: REVIEW-SPEC

## Findings

### 1. The requested plan review has no path through combined approval — blocking

**Evidence:** `specs.md:81–102`, `graph.py:465–488`, `progress.py:408–427`, `references/modes/plan.md:30–41`

**Breaks:** [APPROVE-BOTH], [FAST-MODE-FILE]. The owner can request a plan review at the one stop, while the task is still shaping.

**Expected:** The orchestrator can dispatch and collect the requested review, resolve its findings, and approve the resulting spec and jobs together. **Actual:** `REVIEW-PLAN` only becomes due in planning. A combined approval that refuses and leaves the task in shaping cannot use the existing review path. The current plan-review procedure also sends fixes to a planner, which the fast lane skips.

**Suggested fix:** Specify how an inline plan becomes reviewable before either gate is approved and who handles findings. Add an end-to-end acceptance check in which the owner requests a plan review for a one-job task with no `plan.md`, the review requests a change, and combined approval succeeds after the change is settled.

### 2. The execution handoff asks for a second confirmation — major

**Evidence:** `specs.md:94–107`, `specs.md:209–222`, `references/modes/execute.md:21–25`

**Breaks:** [DECISION-ONE-STOP]. The owner’s approval at the summary is meant to authorize the first dispatch.

**Expected:** When the owner approves the summary and requests neither review, the first worker can start on that approval. **Actual:** The prescribed handoff to `execute.md` tells the orchestrator to show the start card and wait again. Moving the `sae start` command into `fast.md` leaves that instruction unresolved.

**Suggested fix:** State that the summary approval covers the start card for the agreed jobs. Keep showing the card and preserve the execution loop. Verify the flow through first dispatch with one owner response after the summary.

### 3. Switching lanes can leave approvals that bypass restored reviews — major

**Evidence:** `specs.md:53–77`, `specs.md:198–201`, `lifecycle.py:151–158`, `graph.py:465–488`

**Breaks:** [LANE-REVIEW-POINTS], [EDGE-LANE-EXIT-AFTER-JOBS]. Leaving the fast lane restores the full-flow review points while the task is still eligible to start.

**Expected:** If the owner exits after combined approval but before a successful start, the spec defines which restored review gates must be satisfied. **Actual:** The task is still in planning, so the switch is allowed. `sae start` only checks for the recorded plan approval, and a restored spec review is no longer due in planning. A failed start followed by a switch can therefore leave the task ready to execute without the restored reviews.

**Suggested fix:** Define how a switch affects existing approvals. Either restrict switching after approval or require approval again from the earliest gate affected by the restored review points. Cover a start failure followed by a switch and retry.

### 4. The backward-compatibility policy leaves the crash exception optional — major

**Evidence:** `intent.md:155–175`, `specs.md:145–163`, `specs.md:180–187`

**Breaks:** Part B’s constraint that old data must never crash the tool or block normal work, even when compatibility is declined.

**Expected:** A reviewer can put an old-format behavior gap in Notes while still reporting an old record that crashes or blocks ordinary work as a finding. **Actual:** The spec presents that exception as an example of what an owner might require. This repository’s approved wording says `None` and rules out migrations and legacy paths, leaving the exception unstated in the policy workers and reviewers receive.

**Suggested fix:** Make the crash and blocked-work exception explicit in the stakes guidance and this repository’s answer. Check the policy against two cases where an old record is skipped and where it prevents a review from starting.

### 5. A supported two-job fast lane warns that its plan is incomplete — minor

**Evidence:** `specs.md:99–100`, `graph.py:412–416`

**Breaks:** [FAST-MODE-FILE]. Two simple, independent jobs are a supported fast-lane case with no `plan.md`.

**Expected:** A valid two-job fast-lane plan passes its approval checks without a warning about the omitted file. **Actual:** The shared check warns about a missing `Riskiest assumptions` section whenever there are at least two planned jobs. Following the fast-lane instructions exactly produces a warning during combined approval.

**Suggested fix:** Define the check for two inline fast-lane jobs and add an acceptance case that runs combined approval without `plan.md`.

## Notes

None.