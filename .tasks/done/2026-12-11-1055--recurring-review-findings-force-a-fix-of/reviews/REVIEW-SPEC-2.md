---
target: spec
verdict: changes-required
---

# Review: REVIEW-SPEC-2

## Findings

### 1. A fix can omit one recurring area and pass review — major

**Evidence:** `specs.md:113–140`, `209–212`. `research/LOOPS-A.md:290` records a fix covering two recurring areas.

**Breaks:** The intent requires the next review to catch a symptom patch in each recurring area.

**Expected:** The reviewer checks every recurring area assigned to the fix, including any area with a missing diagnosis.

**Actual:** A worker can diagnose one area and patch a case in the other. The nonempty `## Cause` passes collect, and the next reviewer is told to judge every entry the worker wrote. The omitted area can escape the cause check.

**Suggested fix:** Give the reviewer the assigned recurring finding IDs from the existing round marks. Ask it to check each against the result and raise a major finding for a missing diagnosis. Keep the collect check simple.

### 2. A cause finding can lose its recurrence mark — major

**Evidence:** `specs.md:54–59`, `126–140`. `intent.md:69–70` calls a patched cause a major finding.

**Breaks:** [FLOW-RECUR] requires the next fix to receive the approach paragraph again when the cause survives.

**Expected:** A finding that sends a recurring fix back meets the severity and file-overlap rules.

**Actual:** [CAUSE-CHECK] asks for an ordinary finding at the relevant code. If a fix moves the faulty rule from `notice.py` to `recovery.py`, the reviewer can cite only `recovery.py` and satisfy that instruction. The finding then loses its recurrence mark. A minor follow-up also fails the severity rule.

**Suggested fix:** Tell the reviewer to make an unresolved cause a major finding and cite an already matched repository file alongside the current failure site. A revision-qualified citation can point to the earlier file after a move.

### 3. A let-go decision can be undone by the next fix or review — major

**Evidence:** `specs.md:93–95`, `173–186`, `294–298`. `scripts/sae_lib/prompts.py:348–370` sends the next reviewer to the prior round’s findings. `tests/test_fix_loop_exits.py:286–303` covers one fix and one finding let go.

**Breaks:** [DECISION-LOOP-ENFORCES] uses `--let-go` to settle a proposal. The intent rules out extra work for unrelated fixes.

**Expected:** If triage lets a recurring proposal go and keeps one unrelated finding, the single fix answers the retained finding. The next reviewer can see the disposition and its reason.

**Actual:** The spec assigns the whole round to a fix created without `--findings`. That pulls the waived proposal into the unrelated fix and triggers `## Cause`. The next review still points to the whole round and can raise the same proposal again.

**Suggested fix:** Use the existing `--let-go` record to exclude waived findings from the default fix assignment and show their reasons in the next review prompt.

### 4. A proposal still enters two decision flows — major

**Evidence:** `specs.md:126–132`, `142–152`, `294–298`. `scripts/sae_lib/park_story.py:21–23` and `references/modes/execute.md:64–65` direct the orchestrator to treat a proposal reported at collect as a decision.

**Breaks:** [DECISION-LOOP-ENFORCES] puts the decision in ordinary review triage.

**Expected:** A proposal from a review fix reaches the orchestrator for disposition through the reviewer’s finding.

**Actual:** The existing collect instruction can send a proposal to the owner immediately. The next reviewer then turns the same proposal into a finding for a second disposition.

**Suggested fix:** For proposals from review fixes, make collect point to the upcoming review. Use that review’s finding as the decision input.

### 5. The split-fix command uses the wrong target for a job review — major

**Evidence:** `specs.md:34–36`, `92–109`. `scripts/sae_lib/planning.py:199–208` and `scripts/sae_lib/graph.py:123–128` distinguish fixes of writer jobs from fixes of integration rounds.

**Breaks:** [APPROACH-PARAGRAPH] promises finding assignment for both review targets.

**Expected:** A split fix of a writer job selects findings from its review round and runs on the writer job’s branch.

**Actual:** The specified `--fix-of <round>` command works for integration rounds. For a job review, the CLI requires the writer job ID and rejects the review ID.

**Suggested fix:** Keep `--fix-of <writer-job>` for job reviews and `--fix-of <round>` for integration reviews. Define `--findings` against the round the fix answers and exercise both forms in acceptance.

## Notes

- First round finding 1 now covers explicit “no shared cause” claims and requires repository evidence. Findings 1 and 2 above cover the remaining gaps in that handoff.
- First round findings 2–4 concerned the removed proposal gate and are moot. `--findings` resolves the assignment problem in first round finding 5. Finding 5 above covers the command for job reviews.
- The intent and spec now agree that the owner approved paragraph v3.