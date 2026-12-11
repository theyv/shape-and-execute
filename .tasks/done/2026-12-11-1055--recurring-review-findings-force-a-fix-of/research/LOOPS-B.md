---
status: done
confidence: medium
---

# Research: LOOPS-B

Five past tasks, anonymised. Task B1: a service. Tasks B2 to B5: a web app each. Target of every
task: the integration review. "Round k" is the k-th integration review of that task. "Fix k" is the k-th
fix job of the task. Only blocking and major findings are discussed; minor ones are counted where named.
Evidence is read from review results, fix prompts, fix results and the task state. No file paths of the
tasks are quoted. Findings and fixes are described in generic words only.

Sample size: 50 findings (43 major, 1 blocking, 6 minor) in 32 integration reviews, 25 fix jobs.

Headline facts:

- "4 or more fix jobs" overstates the loops. Per task, the longest chain of recurring findings was 3
  rounds (B1, B2, B4) or 2 (B3); B5 had no chain. Every chain ended with a reviewer pass, before any
  round limit (limits: B1 4 then raised to 10, B2 6, B3 3, B4 6, B5 6). B4 had a second, unrelated
  chain at rounds 6 and 7.
- The proposed file rule fires 17 times in 23 later-round major or blocking findings: 14 true
  recurrences, 3 false positives. It misses 1 of 15 true recurrences.
- All 3 false positives occur in rounds that review new work (state field `limit: changes`). All 14
  true positives occur in rounds that review only the earlier findings and their fixes (`limit: findings`).
- No fix prompt or result of the five tasks holds the approach paragraph or an "Approach proposal"
  (the mechanism came later, 2026-11-22). Question 6 therefore has no direct data; the nearest
  equivalent (an orchestrator-written "rule plus list every place" instruction) is reported.

## Answers

### 1. Rounds
**Answer:** Tables per task. Fix jobs are numbered per task. "Record" means a stored item; "a state" means
one of the conditions such a record can be in.

**Task B1 (a service), 5 fix jobs, 3 finding rounds, pass at round 4**

| Round | Blocking and major findings | What the answering fix changed |
|---|---|---|
| 1 | F1 revised items reach approval without the final check. F2 approval ignores the owner's saved decisions when a stored record is missing. F3 a lookup takes an item's position number as its original id and picks the wrong original. | Fix 1 (F1+F3): the revision path runs the standard check before filing; an explicit mapping is recorded, with a provable fallback for old items, else refuse. Fix 2 (F2): three states kept apart (none / readable / reference present but record lost), approval refused in the last, a new "recorded" flag so a lost record is not rebuilt empty. |
| 2 | F1 an item saved mid-flow by the older worker skips the check (state written before the fix). F2 an exposed record with no flag (old records, swallowed write failures) is rebuilt empty after the store is lost. | Fix 3: check before every filing, rebuild the old saved item from checked data. Fix 4: "never exposed" decided from durable evidence only, flag written before the link leaves, a failed write raises. |
| 3 | F1 a flag-read error is treated as "recorded", so the write is skipped and the link leaves untracked. | Fix 5: "may it be rebuilt?" (fail closed) and "is it durably recorded?" (only a read or write that succeeded) kept apart. |
| 4 | none | |
| 5 (later delta) | one minor (a developer instruction selects the wrong root); filed as a finding, not fixed | |

**Task B2 (a web app), 9 fix jobs plus 1 merge job, finding rounds 1, 2, 3, 5, 7; passes at 4, 6, 8**

| Round | Findings | Fix |
|---|---|---|
| 1 (9 majors, mostly unrelated) | F1 a new period inherits the previous period's session. F2 a screen shows planned values instead of actual values after a session. F3 background work holds the lock of the owner's requests. F4 one invalid item blocks unrelated items. F5 starting a session disables a required recompute. F6 applying a proposal fails after unrelated changes elsewhere. F7 a deduction ignores unit conversion. F8 explicit overrides are lost when a default matches them. F9 a transport limit is below the supported backup size. | Fixes 1-5 in parallel, one per area (F5+F8; F1+F4+F7; F2+F6; F3; F9), scope-fenced against each other. |
| 2 (limited to round-1 fixes) | F1 a moved item restores outdated values (actual values keyed by original dates). F2 an invalid grouped item still blocks unrelated items (single items exempted, group gate kept). F3 overrides in data saved before the fix are lost. | Fix 6: values derived per current date; per-item blocking inside the session and the screen; a migration derives the flag from saved data. |
| 3 (limited to round-2 fixes) | F1 a missing resource still blocks unrelated items (whole-session check overrides per-item blocking). F2 a resumed session after a swap offers blocked steps (the screen reads the current plan, the engine reads the session's plan). F3 finishing valid work changes a value that belongs to the blocked item. | Fix 7: one shared "which items are blocked" rule on the session's own plan; 8 consumers of the rule moved to it and listed; one test per consumer. |
| 4 | none | |
| 5 (review of new work) | F1 an agent reads summary numbers with fewer inputs than the screen. F2 a saved summary lost per-day figures. | Fix 8: inputs built inside the shared function; callers listed; one test per other caller found. |
| 6 | none | |
| 7 (review of new work) | F1 a plan check compares objects by serialised key order, so valid plans with an estimated value fail import. (F2 minor: exports lose the estimate mark.) | Fix 9: compare by data at about 11 sites, listed. |
| 8 | none | |

**Task B3 (a web app), 6 fix jobs, 2 finding rounds, pass at 3**

| Round | Findings | Fix |
|---|---|---|
| 1 | F1 an item of one kind maps to an unmarked item of mixed kind. F2 a live service call once failed on its first request (not reproduced). F3 a sync keeps shipped sample records under an exception that the spec forbids. | Fix 1: mark as substitute, kind rule in matching, test over all entries. Fix 2: not reproduced in 7 live runs; the orchestrator rewrote the job to expose a safe error code, no retry. Fix 3: samples removed unconditionally, uncovered slots reported. |
| 2 | F1 the first-call failure "remains unresolved". F2 migrated markers (old field kept, old version kept) skip the cleanup fix. F3 the kind rule knows only some kinds; the test over all entries silently skips the rest. | Fix 4: one bounded retry before any side effect. Fix 5: the migration drops an old marker that has kept slots. Fix 6: full table of kinds, the test fails on an unclassifiable entry. |
| 3, 4 | none | |

**Task B4 (a web app), 5 fix jobs, 12 reviews, finding rounds 1, 2, 3, 6, 7 (+ minors in 10, 11)**

| Round | Findings | Fix |
|---|---|---|
| 1 | F1 a cancelled pre-action claim permanently blocks later work and handoff to the owner. F2 a partial execution discards the per-target confirmations. | Fix 1 (both): metadata separates definite non-dispatch from uncertainty; per-target confirmation derived independently. |
| 2 (limited) | F1 the next ordinary poll erases the confirmations kept by fix 1. | Fix 2: keep the result through polling and reconciliation. Prompt asked for "the smallest state transition change". |
| 3 (limited) | F1 a confirmation is retained after a later read contradicts it. | Fix 3: drop contradicted confirmations during reconciliation. Prompt asked for "a minimal handler change". |
| 4, 5 | none (5 = review of new work) | |
| 6 (review of new work) | F1 an unrelated manual edit drops an alternative's observed evidence and reason. | Fix 4: restore the canonical stored choice on unchanged resubmission; refuse when the context differs. |
| 7 (limited) | F1 the guard added by fix 4 blocks fresh preparation after any unrelated change; the user cannot clear it. | Fix 5: separate restoring facts from reusing an old approval. |
| 8-12 | pass or minors (two minors in 10-11 concern new work) | |

**Task B5 (a web app), 4 fix jobs, 1 finding round that was fixed**

| Round | Findings | Fix |
|---|---|---|
| 1 | F1 one generation path bypasses the shared fitting step. F2 a failure of an external service discards the user's chosen alternative. F3 a scope selects members by their category, not by where they are used. F4 a value entered later does not reach saved records. | Fixes 1-4 in parallel, one per finding, each prompt phrased as "the rule: ... before you change code, list every caller ... one shared function". |
| 2 | none (all four resolved) | |
| 3 (review of new work since an earlier base) | F1 (blocking) a session started from an older plan makes the new backup unrestorable. F2 a grouped item can exceed a hard limit and still pass. F3 a generator rejects a result that the fitting step could make feasible. F4 a sign-in flow can attempt an automated challenge after pausing. (F5 minor.) | No fix job in this task answers them; the task state shows it ended after this review. |

**Confidence:** high for the content of the findings and fixes (read in full). Medium for "what the fix
changed" in B2 fix 1-5 (read prompts and results of 2, 3, 7 in full, others by summary).

### 2. Recurrence rule
**Answer:** The rule (round k >= 2, blocking or major finding whose Evidence names a file named by a
blocking or major finding of an earlier round of the same target) was applied by script to all 50
findings and checked by hand.

Result: 23 blocking or major findings sit in rounds >= 2. The rule fires on 17.

| Task | Fires (round, finding) | True recurrence (same cause) | False positive | Miss |
|---|---|---|---|---|
| B1 | R2F1, R2F2, R3F1 | all 3 | 0 | 0 |
| B2 | R2F1, R2F2, R2F3, R3F1, R3F2, R3F3 | all 6 | 0 | 0 (R5 and R7 do not fire, correctly: new work) |
| B3 | R2F2, R2F3 | both | 0 | R2F1 |
| B4 | R2F1, R3F1, R6F1, R7F1 | R2F1, R3F1, R7F1 | R6F1 | 0 |
| B5 | R3F1, R3F3 | none | R3F1, R3F3 (R3F3 is arguable) | 0 |

First round at which the rule fires: round 2 in B1, B2, B3 and B4 (first chain); round 7 (true) in B4's
second chain, with a false fire at round 6; B5 never fires truly (false fires at round 3).

Precision 14 of 17 (82%); recall 14 of 15 (93%) in this sample. Small sample; treat as indicative.

**False positives (same file, unrelated cause):**
- B4 round 6, finding 1: new-work review; the finding (an evidence-dropping edit path) shares two hub
  files with the earlier confirmation chain. One of the two shared files is the module that holds every
  server handler of that feature.
- B5 round 3, finding 1: new-work review; a backup-restore defect shares one engine entry file with the
  round-1 finding about a generation path (39 lines apart).
- B5 round 3, finding 3 (arguable): a generator versus a limit check shares a creator file with a
  round-1 finding about the fitting step. Same file, 4 lines apart; a plausible neighbour, but the round
  reviews a new feature.
- Overlaps that do not change the outcome, because the finding fires anyway: B2 round 3 finding 2
  shares a screen file with an unrelated round-1 finding (the session lookup by period); B2 round 3
  finding 1 shares an edit file with the round-2 override finding.

**Misses (same cause, other file):**
- B3 round 2, finding 1: same cause as round 1 finding 2 (the first-call failure). Round 1's Evidence
  names a spec and a job result, no source file. Round 2's Evidence names a job result, a task
  finding and an error-sanitising file. No shared path. The reviewer labelled it "remains
  unresolved" in the title.
- No other miss in 15 true recurrences. Near miss: B3 round 2 finding 3 fires only through a data
  file (a generated data set), not through the code file the fix touched.

**Observed discriminator (a fact, not a proposal):** the review job's `limit` field in the task state.
Rounds with `limit: findings` (only the earlier findings and their fix diff are reviewed): B1 R2-R3,
B2 R2-R3 and R4/R6/R8, B3 R2, B4 R2-R4, R7-R8. In these, 14 of 14 fires are true recurrences, and the
only miss is B3 R2F1. Rounds with `limit: changes` (a diff of new work since an earlier base): B2 R5,
R7; B4 R5-R6, R9-R12; B5 R3; B3 R4. All 3 false positives are there, and so are 2 true negatives (B2 R5,
B2 R7). In a `findings` round every non-pass finding is a recurrence by construction, so the file rule
there only picks which earlier finding to cite.

**Line numbers:** for 12 true pairs I measured the distance between the closest cited lines in the
shared file: 0, 0, 0, 0, 0, 1, 2, 7, 15, 28, 29, 35. Exact line overlap catches 5 of 12; within 2 lines
7 of 12. A fix shifts lines.
It would not remove the false positives either (distances 4, 22 and 39 lines). File-only matching is
the better choice.

**Other signal present in 14 of 15 true recurrences:** the reviewer's "Affects" line names the earlier
finding ("prior finding 2", "round-one finding 4", "the correction to round 6 finding 1"). Absent in the
one miss and in all 3 false positives.

**Confidence:** high for the per-finding table (checked by script and by hand); medium for "true vs false"
labels of three cases (B5 R3F3, B2 R3F2 and R3F3 ties); low for generalising rates.

### 3. Evidence field
**Answer:** A script can extract a path from every finding.

- 50 of 50 findings hold at least one file path with a line range. 49 of 50 hold at least one source-code
  path (the exception names only a spec and a job result).
- 38 of 50 (76%) hold two or more distinct paths: 2 paths in 20, 3 in 16, 4 in 2; 12 hold one.
- 6 of 50 (12%) hold a non-source path as well: a spec file (all three round-1 findings of B3), a job
  result, a task finding file, a docs file, a developer runbook. Three of these hold the same spec path
  in one round. A raw path rule would match two findings that both cite the spec.
- Formats seen:
  - Backticked list `path:lines` separated by `;` or `,`, a comma list of ranges per path, en dash or
    hyphen between line numbers: 42 of 50 (84%) (B1, B2, B5 fully; B4 partly).
  - Continuation form: the path once, later ranges as bare `:34`, `:42-45`: 2 of 50 (B4 minors).
  - Prose: the path sits inside a sentence, with spec IDs in square brackets, "lines 56-65", a verb after
    the path: 8 of 50 (16%) (all 6 of B3, 2 of B4).
  - Section names or prose with no path: none.
- Layout varies: bold label on its own line or inline, blank line before the next label or none, label
  repeated with a trailing period or none.
- Paths are always repo-relative (a few start with a dot directory). No absolute paths. No
  directory-less names except spec file names.

**Confidence:** high (read all 50; counted by script and checked on the irregular ones).

### 4. Cause
**Answer:** Four chains were true loops; they shared one cause each, but the cause was named late and
rarely by the fix worker.

| Chain | Shared cause (my reading) | Named, round, by whom | What ended it |
|---|---|---|---|
| B1 record state (R1F2, R2F2, R3F1) | A record's state is read as "fine" when it is missing, unflagged or unreadable (fail-open); each round closed one of those states | Never as one sentence. Round 3's correction says "separate conservative detection from confirmed recording"; the orchestrator's prompt for fix 5 repeats it ("keep two questions apart") | Reviewer pass at round 4, after fix 5 |
| B1 revision check (R1F1, R2F1) | A check was added at one place of a flow, not at the point where every path files | Not named; round 2's title is the symptom | Pass at round 3 (fix 3) |
| B2 blocking (R1F4, R2F2, R3F1-3) | Blocking decided from the whole plan and whole session instead of per item, in several consumers (a screen, session start, a resource check, a deduction) | Orchestrator, in the prompt of fix 7, after round 3: "third review round on one area ... Fix the rule, not one more path" | Cause fix, pass at round 4 |
| B2 overrides (R1F8, R2F3) | Not a recurring cause: the job's own instruction said old data reads as "follows the default", wrong for data saved before the new flag | The orchestrator, in fix 6, wrote that its earlier instruction "was wrong" | Fix 6 |
| B2 actual values (R1F2, R2F1) | Actual values keyed by the session's original dates | Not named; fix 3's result recorded the matching rule as a decision | Fix 6, round 3 confirms |
| B4 confirmation (R1F2, R2F1, R3F1) | The lifecycle of "confirmed" evidence was handled one transition at a time (result, then next poll, then contradicting read) | Round 3's correction states the invariant ("retain confirmation only while no later evidence contradicts it"); no one named it as the cause | Pass at round 4 after a third patch |
| B4 provenance (R6F1, R7F1) | The fix of round 6 introduced a guard that blocks fresh preparation | Round 7's reviewer ("separate restoration of provenance from reuse of approval") and the orchestrator's prompt for fix 5 | Pass at round 8 |
| B3 (R1F1, R2F3), (R1F3, R2F2), (R1F2, R2F1) | Three unrelated pairs: a rule covering only some members; a cleanup that skips state written before the fix; an unreproduced failure | Not named | Pass at round 3 |

The fix worker saw the next case in advance in several chains, but its scope kept it a note:
- B2 fix 6 filed a finding "a deduction still counts a blocked item". That is round 3 finding 3, one
  round later.
- B2 fix 1 recorded as a decision that old data reads as "follows the default" (round 2 finding 3).
  Fix 3 recorded "match by date, slot and version" (round 2 finding 1). Fix 2 recorded "a grouped item
  blocks the whole session, because the schedule is one unit" (round 2 finding 2). All three round-2
  findings were visible as [agent] decisions of the round-1 fixes.
- B1 fix 2's Risks section describes round 2 finding 2 almost word for word (a record lost before its
  first sync has no flag and "would be rebuilt empty").
- B1 fix 4's decision "an unreadable flag still counts as recorded" is the line that round 3 finding 1
  attacks.
- B3 fix 1 reported "no other entry broke the rule"; its own test over all entries skipped kinds it could
  not classify (round 2 finding 3).

No record shows the owner naming a cause in any chain. The owner had granted extra rounds (recorded in
B2 and B4 prompts, and the B1 limit raised from 4 to 10). No chain reached a limit. The orchestrator
wrote "this is the last review round before the task stops for the owner" in B2 fix 7, 8 and 9.

**Confidence:** medium. Cause naming is read from prompts and results; the orchestrator's thinking is
not recorded.

### 5. Loop kind

| Loop | Kind | Evidence |
|---|---|---|
| B1 record state | (a) with (c) | Three states of one cause (missing record, missing flag, unreadable flag). Round 2 and 3 findings are gaps at the edge of the new mechanism (data from before, failed read). |
| B1 revision check | (c) | Fix 1 covered new revisions and one old state; the round-2 finding is another old state (an unfiled saved item), found by an in-memory probe. |
| B2 blocking | (a), with (d) at the start | Round 1 asked for "only the invalid item blocks"; the fix worker decided grouped items block the whole session; each later round found another consumer still on the old whole-plan rule. |
| B2 overrides | (d) | The job instruction itself was wrong for old data. |
| B2 actual values | (a)/(c) | The fix keyed by date; the next round moved an item. |
| B2 rounds 5 and 7 | (b) | New work each time; fixed "at the root" with a caller list; next round passed. |
| B3 | (b) in round 1; round 2: (e) unreproducible failure, (c) migration gap, (a) incomplete rule | Parallel jobs; round 2 findings point at the round-1 fixes (old marker kept; table of kinds short). |
| B4 confirmation | (a) | Three transitions of one evidence lifecycle, one patch each. |
| B4 provenance | (c) | A guard from the round-6 fix strands an ordinary flow. |
| B5 | (b) | Four unrelated findings, all closed in one round; round 3 reviews new work. |

Counts: (a) 3 chains, (c) 3, (d) 1, (b) 3 task-rounds, (e) 1. No loop was a pure (b): a reviewer that
finds new unrelated things each round appears only in rounds that review new work, and those did not
match the rule (B2 R5, R7; B5 R3) except through hub files (B4 R6, B5 R3).

### 6. Approach paragraph
**Answer:** None of the five tasks' fix prompts or results shows the approach paragraph or an
"Approach proposal" (the tasks predate it). Searched all fix prompts and results of the five tasks for
"approach", "before you patch", "same area": no hit besides one unrelated phrase.

Closest equivalent, written by the orchestrator in the fix prompt:
- B5 fixes 1 to 4 each begin "The rule: ...; before you change code, list every caller ...; route them
  through one shared function" and require the result to list every site found. Round 2 passed all four.
  Fix 1's listing found a path that had never worked (a refresh that passed the whole old plan to the
  generator) and fix 3 found a label path it deliberately left, which it filed.
- B2 fix 7 (after the third round of the same area): the prompt named the cause, required one shared
  rule and "search the code for every other place ... list each place". Round 4 passed.
- B2 fix 8 and 9 repeat the pattern before any recurrence ("Fix the rule, not one call"). Passes at
  rounds 6 and 8.
- B1 fix 5 named the distinction to keep ("two questions apart"); pass at round 4.
- Contrast: B4 fixes 2 and 3 asked for "the smallest state transition change" and "a minimal handler
  change"; each fixed its case and the next round found the next case. B2 fixes 1 to 6 carried "Fix only
  the named findings. Other problems become findings."; fix 6's worker filed the next round's finding.

Did it help: the orchestrator-written variant was followed by a clean next round in 4 of 4 uses where a
list of sites was required; the sample has no run with the same cause fix attempted without the list,
except those with "minimal" wording, which recurred. This is correlation across different tasks, not a
test.

**Confidence:** high that the paragraph is absent in all five; medium for the reading of the equivalent.

### 7. Wording
**Answer:** What would have ended each loop earliest (fix prompt of the round that first recurred):

| Loop | Earliest useful question or instruction |
|---|---|
| B1 record state | At round 2: "List every state this record can be in (no reference, reference and record, reference without record, flag missing, flag unreadable, flag write failed) and what each does." Round 3's finding was one of those states. |
| B1 revision check | At round 1: "The same flow also runs from state written by the older code: does your gate hold there?" |
| B2 blocking | At round 2: "Name the rule (blocking per item, on the session's plan) and list every consumer of the old whole-plan rule." The prompt written for round 3 did that and ended it. |
| B2 overrides, actual values | At round 1: "Does your reading of the requirement match the spec text?" For the overrides the instruction itself was wrong; a worker told to name the cause would have had to state it. |
| B3 | At round 1: "Does your fix hold for data that exists before it (migration) and for members your rule or test cannot classify?" |
| B4 confirmation | At round 2: "Follow the state through the next poll, a restart and a contradicting read." |
| B4 provenance | At round 7: "Which flows run after an unrelated change, and does your new guard block any of them?" |

**Wording that would keep a worker patching:**
- "Fix only the named findings; other problems become findings" (B2 fix 1 to 6): the worker filed the
  neighbour instead of fixing it (B2 fix 6).
- "Smallest", "minimal", "small direct comparisons", "prefer a small handler correction" (B4 fixes 2 to 4).
- Scope fences between parallel fix jobs of one round (B2 fix 1 and 2, B1 fix 1 and 2, B1 fix 3 and 4):
  a shared cause is cut in two.
- A yes or no question ("Do the findings share one cause?") with an escape ("if your job forbids it,
  patch and propose"): B2 fix 6 shows that workers satisfy the fence first.
- A reviewer's per-finding "Correction" text: in B2 round 3 all three corrections were case-level.

**Wording that would make a worker over-engineer** (loops of kind (b) or (c), or a recurrence the file rule
fired on falsely: B4 R6, B5 R3):
- "Typical approach: one function that every place calls" as the default answer. In B2 overrides the
  right fix was to correct a wrong instruction; in B4 provenance it was to remove a guard.
- A "Cause" duty with no exit. 3 of 17 fires had no shared cause.
- "List every place" without a limit to the cause: in B2 fix 9 it touched about 11 sites; fine there
  because every site shared the cause (order-dependent comparison) and the next round passed.

**Draft paragraph (8 lines):**

```
1 This finding repeats an area: {file(s)} appeared in {earlier finding refs}. Read those findings and
  the results of the fixes that answered them, including their "Decisions taken" and "Risks".
2 Write under "## Cause" one sentence: the rule or value that is wrong, not the case that failed.
  If the findings share no cause, write "no shared cause" and why.
3 The cause may be the earlier fix itself (a guard, check or migration) or a requirement read
  narrower or wider than the spec. Say which.
4 List every place with this cause: other callers, screens, the path after a restart or upgrade, the
  error path. Fix them in this job with the approach you judge best. For these places this overrides
  "fix only the named findings".
5 One test over the whole class, which fails on a member it cannot classify instead of skipping it.
6 Test the state over time: the next poll, a restart, data written before your fix, a failed read or write.
7 If the earlier fix caused the problem, correct that fix; do not add a layer beside it.
8 Leave places without this cause as they are.
```

Support per line:

| Line | Evidence |
|---|---|
| 1 | B2: all three round-2 findings were visible in the round-1 fix results as [agent] decisions; B1 fix 2's Risks section describes round 2 finding 2; B2 fix 6 filed the round-3 finding. Reviewers cite the earlier finding in "Affects" in 14 of 15 true recurrences; the paragraph can carry those refs. |
| 2 | The three named causes (B2 blocking, B4 provenance, B1 record state) were one-sentence rules. "No shared cause" exit: 3 false fires of 17 (B4 R6, B5 R3 twice), plus B3 R2F1 (unreproducible, no code cause). |
| 3 | B4 R7 and B3 R2F2 and B1 R2F1: the earlier fix is the cause. B2 fix 2 narrowed the spec (group gate kept), B2 fix 6 corrected a wrong job instruction. Kind (c) is 3 chains, kind (d) 1. |
| 4 | B5 fixes 1 to 4, B2 fix 7, 8, 9: listing sites found extra ones (B5 fix 1 found a broken refresh path; B2 fix 7 moved 8 consumers) and the next round passed. B2 fix 6 filed instead of fixing. "Approach chosen freely": the owner decision. |
| 5 | B3 R2F3: the test over all entries skipped kinds it could not classify. B2 fix 7 needed a test per consumer. |
| 6 | B4 R2 and R3 (the composed test checked only the moment after the result), B1 R2 and R3 (older saved state, failed read), B3 R2F2 (state saved before the fix), B2 R3F2 (resume after a swap). At least 8 of the 14 true recurrences. |
| 7 | B4 round 7; B1 fix 5 separated two meanings of one function. |
| 8 | Guards against over-engineering after false fires and kind (b) or (c) rounds (B4 R6, B5 R3). No loop of this sample was made worse by a wide fix; B2 fix 9 touched about 11 sites and passed. The line is therefore weakly evidenced. |

Not covered by the paragraph: the line "this overrides 'fix only the named findings'" assumes the fix
prompt carries that fence. The current worker protocol says "What lies outside the job's scope becomes a
finding: report, do not fix". The paragraph must say it wins for places with the cause; fences between
parallel jobs of one round are a separate problem (B1 fix 1 and 2, B2 fix 1 and 2).

**Confidence:** medium. The wording lines rest on 4 chains; no test of wording against outcomes exists.

## Options and tradeoffs

- Trigger on the file rule alone: simple; 82% precision here; false fires come from rounds that review
  new work.
- Trigger on the file rule and `limit: findings` of the review job: 14 of 14 here, same recall; needs the
  rule to read a field that the state already holds. Not an owner decision yet; it differs from the
  owner's current direction only by one extra condition.
- Cite earlier findings in the paragraph by the file match (the worker gets the pointers) or by the
  reviewer's "Affects" line (14 of 15): the file match is already the owner's choice; the "Affects"
  line is a cross-check, not a classification by the reviewer.
- A short paragraph with a "no shared cause" exit costs the worker little on false fires; a long one
  costs every false fire a section.

## Open questions

- Would the reviewer's `Evidence` format stay as stable in other projects (backticked `path:lines`
  lists)? Here 84% were pure lists; one reviewer configuration (B3) wrote prose every time.
- Whether the sae review prompt of the current version still produces `Evidence` and `Affects` in this
  form: the five tasks use an older review template (no "Expected" or "Also in" fields).
- B5 R3F3 is a judgement call (related or not). One case flips precision from 14/17 to 15/17.
- Two chains (B2 overrides, B2 actual values) are loops where a fix prompt was wrong or an agent decision
  narrowed the requirement. The paragraph cannot detect a wrong prompt; only the worker's reading of
  the finding against the spec can.
- No sample of a loop that ran to the round limit. Nothing here tests the raised-limit scenario of the
  intent, except B1, where the limit was raised from 4 to 10 and the chain still ended at round 4.

## Implications for the spec

- The file rule fires from round 2 in 4 of 5 tasks and on 14 of 15 true recurrences; it adds nothing
  at round 1 and misses a recurrence whose evidence names no shared file (1 of 15).
- 3 of 17 fires are false and all of them occur in rounds that review new work (`limit: changes`).
  The intent's premise "round k checks only the earlier findings and the fix diff" holds only for
  `limit: findings` rounds. The spec must say what happens in a `changes` round.
- The paragraph needs an explicit exit ("no shared cause"), and `## Cause` must accept it, or false
  fires cost the worker a pointless rewrite.
- Extracting paths: tolerate backticks, `;` and `,` separators, en dash and hyphen ranges, the
  continuation form `:34`, prose with the path inside, and drop non-source paths (spec, docs, task
  folder, job results) because they can be cited by unrelated findings (the spec in all of B3 round 1).
  Match files only; line overlap loses 5 to 7 of 12 true pairs.
- Hub files (the one file that holds every handler of a feature) cause false fires; 2 of 3 false fires
  here are on such files.
- The fix worker usually saw the next case and recorded it as a decision, a risk or a finding. The
  paragraph tells the worker to read those sections of the earlier results.
- Round limits did not matter in any of the five tasks: the longest chain was 3 rounds and every chain
  ended with a pass.
- A recurring finding is often a defect of the earlier fix itself (kind (c), 3 chains) or a
  misreading of the requirement (kind (d), 1 chain); the paragraph must not assume the cause is a
  missing shared function.
- Scope fences between parallel fix jobs cut shared causes in two (B1, B2 round 1). Not an item of this
  task, but the paragraph is read by one worker.

## Follow-up questions
