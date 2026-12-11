---
target: PROMPT-TEXT
verdict: changes-required
---

# Review: REVIEW-PROMPT-TEXT

## Findings

### 1. The approval flow can call a gate that is already closed — major
**Evidence:** `fast.md:70,99–136`, `planning.py:103–110`, `jobs/LANE-CLI.md:43–55`.

**Breaks:** [FAST-MODE-FILE] and [LANE-SETTING]. The fast lane must work in `planning` before plan approval, including after a session reset or a lane switch.

**Expected:** With the spec already approved, continue to any outstanding plan review and approve only the plan. With plan review already enabled, the owner's “ok” should take the review path.

**Actual:** The “yes” path always calls `sae approve <task> spec`, which is refused in `planning`. The “ok” path points to the combined approval, which requires an unapproved spec and is refused when the `plan` review point is on. Steps 5 and 6 give conflicting instructions for “ok” when that point is already enabled.

**Suggested fix:** Select the approval path using recorded approvals and the current review points. Run only outstanding reviews, add `plan` only when the owner requests it and it is off, and use the combined call only when both gates are open and plan review is off.

### 2. Spec-review changes can leave the inline jobs out of date — major
**Evidence:** `fast.md:87–106,113–129`, `shape.md:118–128`, `graph.py:451–455`.

**Breaks:** [DECISION-ONE-STOP]. The owner approves the requirements and the jobs that deliver them together.

**Expected:** If the owner accepts a spec-review finding that changes a requirement, update the affected jobs and present the revised spec and jobs together for approval.

**Actual:** The jobs are written before spec review. The referenced shape procedure updates only `specs.md` and `intent.md`. A finding can change a requirement while keeping its ID, so coverage checks can pass even though a worker still receives the old instruction.

**Suggested fix:** Apply accepted spec-review findings to the intent, spec and affected jobs. Show the revised summary and obtain approval when the accepted changes alter what the owner saw.

### 3. The review instructions omit the collection commands and external launch path — major
**Evidence:** `fast.md:74–79,104–106,123–129`, `planning.py:118–122`, `reviews.py:364–370,540–556`.

**Breaks:** [FAST-MODE-FILE] and the job's standalone walkthrough. Both supported review paths must reach approval using the commands named in the mode.

**Expected:** The orchestrator can launch and collect either review when dispatch returns a subagent prompt or an external `COMMAND`.

**Actual:** Both review paths say “spawn, collect” without naming the `sae collect` command or telling the orchestrator to run a returned `COMMAND`. If the reviewer is routed externally, there is no subagent prompt to send. The approval stays blocked until the review is collected.

**Suggested fix:** State the shared dispatch and collection procedure once in `fast.md`, including `COMMAND` handling and `sae collect <task> <ID>`, and use it for research and both reviews.

### 4. The router gives fast-lane tasks multiple matching modes — minor
**Evidence:** `SKILL.md:29–40`.

**Breaks:** [FAST-ENTRY] and the mode-router decision in “One skill with five modes.”

**Expected:** A direct fast-lane request or an existing `lane=fast` task before plan approval selects `fast.md`. An approved plan selects `execute.md`.

**Actual:** The first row also matches explicitly requested new fast-lane tasks and resumed fast-lane tasks in `shaping`. The generic `planning` row also matches fast-lane tasks and tasks with an approved plan.

**Suggested fix:** Make the rows mutually exclusive or state their precedence explicitly.

### 5. The switch copy promises worktrees and lane changes that are unavailable — minor
**Evidence:** `fast.md:27–39,144–150`, `README.md:55–62`, `lifecycle.py:172–186`.

**Breaks:** [LANE-SETTING] and the worktree decision in “sae creates job worktrees from the task branch.”

**Expected:** The entry message gives the plan-approval cutoff. The proposal describes the workspace behavior for a single writer, parallel writers and folders without git accurately.

**Actual:** The entry example says the owner can switch “at any time,” although the CLI refuses after plan approval. The proposal promises separate job worktrees, although a single writer uses the task worktree and a folder without git has no worktrees.

**Also in:** `README.md:59` promises a separate worktree for each worker.

**Suggested fix:** Say that the owner can switch until plan approval. Describe the preserved behavior as a fresh worker per job, with workspace handling following the normal execution rules.

## Notes

`git diff --check` passed. This review used the branch diff and a static walkthrough. The test results in the job result were not rerun.