---
status: done
confidence: medium
---

# Research: LOOPS-A

Five past tasks, anonymous: Task A1 (an agent workflow CLI tool), Task A2 (agent rule texts
plus a measuring script), Task A3 (agent skills plus code), Task A4 (an external-service connector), Task A5
(a checking pipeline). All evidence comes from the review rounds, the fix results and the event log
of each task. Nothing was run. "Rule" below means the proposed recurrence rule: in round k >= 2, a
blocking or major finding is recurring when its Evidence names a file that a blocking or major finding
of an earlier round of the same target named.

Counts come from a throwaway script that extracts file names from the Evidence of every finding and
applies the rule (matching by file basename). The cause judgements ("same cause", "new cause") are my
reading of the findings and fix results; mark them medium confidence.

Fix-job counts mislead: they measure parallel jobs, not loops. Rounds are the better unit.

| Task | Target | Review rounds | Fix jobs | What the fix count hides |
|---|---|---|---|---|
| A1 | integration | 4 (owner accepted round 4) | 11 | 3 jobs answered round 1, 3 round 2, 2 round 3; 3 more came from owner decisions and a walkthrough, not from findings |
| A2 | one big implementation job | 7 (round 7 pass) | 8 | 2 were records of fixes made before the task was set up; 1 was an owner amendment |
| A3 | integration | 9 (rounds 6 and 9 pass) | 4 named fixes plus 7 other fix jobs | the 4 named fixes cover rounds 1 to 3 only; later rounds got differently named jobs |
| A4 | integration | 3 (round 3 pass) | 4 | round 1 had 4 independent findings, so 3 jobs in one round; only round 2 repeated an area |
| A5 | one implementation job | 7 (round 7 pass) | 6 | one fix per round, one finding per round after round 1 |

## Answers

### 1. Rounds
**Answer:** Per task, blocking and major findings in generic words, and what the answering fix changed.
Minor findings are left out unless they matter.

**Task A1** (the same two areas come back; the other areas never recur)

| Round | Findings (blocking or major) | What the answering fix changed |
|---|---|---|
| 1 | 1 blocking: saving a hand-edited document section can delete the next section when a code fence is open. 2 major: a recovery command cannot resume a worker that left edits. 3 major: a parked job resumes through an active hold. 4 major: a proposal changes 14 existing settings with no spec amendment. 5 major: an advisory job made from a plan review cannot run during planning. 6 major: a triage argument that mixes a title and a reason picks the wrong finding when a title holds a colon | Fence: refuse the save when the new text or the stored section leaves a fence open (fence-count parity). Findings 2, 3, 5: one targeted change each. Finding 4: owner decision and spec amendment, a separate job later. Finding 6: take the longest title that the argument starts with |
| 2 | 1 blocking: an open fence stored earlier still deletes the next section (a later fenced example looks like a heading). 2 major: with titles "X" and "X: Y" the longest-title guess picks the wrong finding | Fence: the worker dropped all fence parsing; a section ends at the next heading, and fence lines are refused in the text. Titles: finding and reason become two separate arguments, no guessing |
| 3 | 1 blocking: a fenced example that holds the section heading, placed before the real section, is read as the real one and overwritten. 2 major: a title that starts with a number collides with a numeric selector | Heading: more than one heading line makes the section ambiguous, so the save is refused and lookup says so. Selector: a number only when the whole argument is one; a double match is refused |
| 4 | 1 blocking: when the only heading line sits inside a fenced example, lookup and save still use the example | Not fixed. The owner accepted the round (limit raised 3 to 4) because the case needs a hand-pasted example in a generated document; it went to a finding |

**Task A2** (one wide target; many findings per round; one script keeps recurring)

| Round | Findings (blocking or major), grouped | What the answering fix changed |
|---|---|---|
| 1 (15 findings: 2 blocking, 7 major) | Test kit: parallel workers can see each other; the scoring setup is missing and blinding can leak; the worker prompt and fixtures hand the tested rules to the control arm; change requests cut to fit the rules. Measuring script: counts ignore text moved elsewhere; the changed-since filter drops changed sentences. Rule text: new rules break their own limits and read too wide | Fixed before the task was set up in the tool; recorded afterwards as one fix job with no work |
| 2 (11: 1 blocking, 4 major) | The scorer can read the answer mapping; two rules break the size rule; word totals skip tables, headings, fences; one change request cannot show over-cutting; worker and scorer disagree about where text may live | Same: recorded after the fact |
| 3 (16: 1 blocking, 12 major) | Full review, also against the owner's conversation record. Test-kit setup stops before run 1; the scorer ignores one field; a fixture gives competing answers; a stale verdict attaches to a new copy; fenced code lost from totals; custom split broken; the check step reports a mixed median; four rule-text readings disagree; the control arm changed without a decision | One fix for the script and test-kit code (single record stream for the script, content ids for scorer state). Rule texts: the owner settled each in a discussion, a second fix applied their words verbatim |
| 4 (10: 6 major) | The check step can remove an instruction before its replacement exists; one rule still gives competing answers (the owner's own wording landed); the check step misses edits; a comparison silently chooses; changed-since omits a step whose heading changed; task records still describe superseded requirements | Script: one list-nesting pass for every unit, deletions select the line before. Texts: owner's wording again |
| 5 (2 major) | Deleting a step continuation selects the wrong step; active acceptance criteria still describe superseded rules | Deletion: look up the old file for the step that owned the text |
| 6 (1 major) | The deletion fix writes a temporary file, which a read-only checker cannot do | Parse the old blob in memory with the same parser |
| 7 | pass | |

**Task A3** (the case in the intent, plus a second recurring area and later fallout)

| Round | Findings (blocking or major) | What the answering fix changed |
|---|---|---|
| 1 | 1 blocking: seven tests still run retired plans. 2 major: one failed text step stops other groups from filing. 3 major: the owner notice hides why zero groups filed. 4 major: filing recovery mistakes a stored card for an absent one. 5 major: one skill hands back a decision that another cannot resolve | Tests moved to current plans; failed groups are skipped, others file; the notice names the groups and the resume step; recovery compares more fields; handoff text changed |
| 2 | 1 major: an answered group can still fail with no recovery notice. 2 major: filing recovery still misses a stored proposal of one kind | Notice shows the group's saved outcome through one shared formatter; recovery compares the set of item ids and treats derived fields as derived. The worker proposed storing a filing request id; the orchestrator set it aside as out of scope |
| 3 | 1 major: the source-changed notice sends the owner into a failed retry (2 minor: older stored error formats) | The first dispatch patched the two symptoms. The orchestrator stopped it and widened the job to a map from every storable failure kind to one recovery, with a test over every kind |
| 4 | 1 minor: older stored failures | Let go; the round was accepted |
| 5 | 5 major, new area: a smaller batch retries the same oversized plan; a reduced plan carries the full batch's test; a filed item shows as a suggestion; a missing tool cuts off independent steps; an offline fallback stops at the next call of the same tool | Two cause fixes: one state table for the handoff (findings 1 to 3); failure exits and tool fallbacks defined once (4 and 5) |
| 6 | pass | |
| 7 | 3 major: resuming a reduced draft reruns finished work; an unresolved input loops two phases; a summary page predates the late merge (mostly fallout of the validation fixes) | Two rules: resume reuses finished steps whose inputs match; return to an earlier phase only with a concrete repair; page refreshed once at the end |
| 8 | 1 major: a scope revision can yield two shared text sets for one option | One binding rule for every option with retained groups |
| 9 | pass | |

**Task A4** (not a loop)

| Round | Findings | Fix |
|---|---|---|
| 1 | 4 independent major findings: a live read returns zero values for a metric; a required marker is missing from comparison flags; one class of items gets no computed check (no handler registered); one run mode keeps the wrong write location | Three jobs, one per area |
| 2 | 1 major: the new code computes an overlap measure over the whole population before the comparison's filters apply (a flaw in the code that round 1's fix added) | The handler receives a scope object (population, arm); the measure is taken over the population |
| 3 | pass | |

**Task A5** (the clean loop)

| Round | Finding (major) | What the answering fix changed |
|---|---|---|
| 1 | 3 other findings (three separate checks) never recurred. Finding 3: mentioning a planned item anywhere waives an unrelated defect | Waive only when every defect clause attributes the defect to a planned item |
| 2 | The waiver still passes when a contrast names another object | Contrast words and a parenthetical make attribution ambiguous, so fail closed |
| 3 | A sentence that puts an undeclared object next to the declared one, or contrasts them, still passes | Exactly one defect predicate whose whole subject is a declared item (job text: stop patching phrases) |
| 4 | "The declared item is affected together with another object" still passes | Closed word list for the whole defect sentence (job text: no more phrase patterns); the list then grew by layout words so a 41-case replay stayed green |
| 5 | A second sentence ("So is the other object.") is ignored | The word list applies to the whole finding text, after an owner choice among three options |
| 6 | A separate sentence about an object named by an allowed layout word passes, because that word is in the list | The owner designed a different mechanism: the observer returns a structured list of affected objects, code compares it with the plan, prose is never parsed (a spec amendment) |
| 7 | pass | |

**Evidence:** reviews and fix results of each task, as summarised in the tables. Specific points:
- Task A1, round 2 finding 1 and round 3 finding 1 are the next case of round 1 finding 1 and round 2 finding 1.
- Task A4, round 1 finding 3 and round 2 finding 1 are the same feature, but the second is a defect in new code.
- Task A5, rounds 2 to 6: one finding each, each the previous finding's next phrasing.
**Confidence:** high for what broke and what each fix changed; medium for the one-line generalisations.

### 2. Recurrence rule
**Answer:** The rule fires first in round 2 in every task that has a recurrence. In these five tasks it
fires on 47 of 50 blocking or major findings of round 2 or later; of the 47, I judge about 41 to be
the next case of an earlier finding's problem, and about 6 to be a different cause in the same file.
It missed 3 findings, none of them a recurring-cause loop.

| Task | Blocking or major at round >= 2 | Rule fires | First fire | Same area or cause (my reading) | False positives | Misses |
|---|---|---|---|---|---|---|
| A1 | 5 | 5 | round 2 (two findings) | 5 | 0 | 0 |
| A2 | 27 | 27 | round 2 (all five) | about 22 | about 5: new findings of a full review in files that every finding touches (rule texts, the spec, the readme) | 0 |
| A3 | 12 | 9 | round 2 (two findings) | 8 | 1: a round 5 finding fires through a worker file named by round 1 to 3 findings, cause differs | 3 (below) |
| A4 | 1 | 1 | round 2 | 1, weak: a flaw in code added by the previous fix | 0 | 0 |
| A5 | 5 | 5 | round 2 | 5 | 0 | 0 |

Per task, the first fire against the cause-level instruction that actually came:
- Task A1: rule fires in round 2. The orchestrator wrote the cause instruction by hand in round 2 ("third data-loss finding on the same parser; fix the rule, not the instance"). The loop ran 2 more rounds.
- Task A2: rule fires in round 2. The first cause proposal came after round 2 (worker's approach proposal), cause fixes after rounds 3, 4 and 5.
- Task A3: rule fires in round 2. The cause-level job came after round 3, five minutes after the symptom job started. The round-count trigger (limit 3) did fire at round 2 as well.
- Task A5: rule fires in round 2. The first "stop patching" text came after round 2, and the loop ended only after the owner redesigned the mechanism after round 6.
- Task A4: rule fires in round 2 on a loop that ended at round 3 with one plain fix.

**False positives (same file, unrelated cause):**
- Hub files. In Task A2, rule files, the spec, the readme and the shared script are named by nearly every finding, so the rule fires on 27 of 27. At least five of those were new subjects found by a full review the owner had asked for in round 3 (for example "the scorer ignores one field").
- Task A3, round 5, a major finding about a reduced plan carrying the full batch's test fires only because a worker file was named by rounds 1 to 3; the cause is a handoff gap.
- Extra matches on top of a true one (Task A3 round 8 also matches two earlier findings in an unrelated file). Harmless for the verdict, but the "earlier findings" list shown to the worker would hold noise.
- Task A4, round 2: fires, and a worker would have written a `## Cause` section. The plain fix was enough. This is the cost of the rule on a first repeat that is not a loop.

**Misses (same cause, other file, or earlier finding too minor):**
- Task A3, round 7 finding 3 (a summary page predates a late merge) repeats round 5 finding 6 (page totals omit late jobs, minor). Same hand-kept figures, same file, but the earlier finding was minor. Counting earlier findings of any severity (while the current one still must be blocking or major) catches it; in these five tasks that adds exactly this one fire.
- Task A3, round 5 findings 4 and 5 share a cause with each other (per-phase exits and fallbacks) and name no earlier file. They are new, not recurring, but the orchestrator fixed them by cause anyway. Same-round siblings with one cause are outside the rule.
- Task A2, round 3 finding 1 (test-kit setup stops before run 1) is the side effect of a fix to a round 2 minor finding. The rule counts only blocking or major, so the link is invisible; it fired anyway through another file.
- Same cause, other file was not seen with certainty in these tasks.

**Other signals, for the spec:**
- Reviewers already link rounds by hand. In 21 of 50 blocking or major findings of round >= 2 the text refers to a prior finding ("Prior finding 1", "Round-three finding 1"), in Task A1 5 of 5, Task A5 5 of 5, Task A2 6 of 27, Task A3 4 of 12. Approximate: my pattern also matches loose wording.
- Line ranges. Task A1 matches on overlapping lines (margin 0) in every round. Task A5 round 2 does not: the code moved, and the lines are 20 and 26 apart, 22 apart at round 5. A line filter would need a margin of about 30 lines and would still be a hand-tuned number. Not recommended on this data.
**Evidence:** per-finding script output for all five tasks; review texts.
**Confidence:** high for the fire counts; medium for the same-cause split.

### 3. Evidence field
**Answer:** The Evidence of 105 of 107 findings holds at least one file name that a script can find. The two others are catch-all minor findings ("smaller bugs", "small text defects") with no Evidence field. Formats that occur:

| Format | Count | Task |
|---|---|---|
| Backticked `path:lines`, lines with a hyphen or an en dash, comma lists of ranges | most (all of A1, A2, A4, A5; 21 of 25 in A3) | all |
| Several paths in one Evidence | 81 of 107 (76 percent) | A2 42 of 53, A3 24 of 25, A5 7 of 9, A4 4 of 5, A1 4 of 13 |
| Markdown link `[label](path#anchor)` with an anchor or `#L<n>`, often after a prose sentence | 12 of A3's 25, all from round 5 on | A3 |
| Commit prefix before the path (`<sha>:path:lines`) | 2 | A3 rounds 3 and 4 |
| Path plus non-file items: spec ids, a section title in quotes, a live-run folder outside the repository, a test name, "compared with `<sha>`" | several per task | A1 finding 4 of round 1, A4, A2 |
| Task-record files (spec, brief, job file, event log) named next to or instead of code | several in A2, a few in A3 | A2, A3 |
| Prose only | 0 | |

- Round 5 onward of Task A3 uses the current review template (Evidence, Breaks, Expected, Actual, Suggested fix); the other four tasks use an older field set (Affects, Why it matters, Correction). Evidence kept the same meaning in both.
- Short names. Task A2's reviewer writes bare names such as `<name>.md:96`, relative to a subfolder, and the same name exists in a fixture and in the real tree. Matching by basename joins them; matching by full path misses them. The other tasks use repository-relative paths.
- A path in Evidence is not always a file the fix changes (spec files, task records, files "read only"). The rule counts it anyway.
- The template says "file:lines, or artifact section". That wording allows a section name without a file; none occurred.
**Evidence:** extraction run over every review file of the five targets; review templates in the repository.
**Confidence:** high.

### 4. Cause
**Answer:** The recurring findings mostly shared one cause per area; it was named by someone every time, but in a later round than the rule would have fired, and naming it did not end the loop by itself.

| Task, area | Shared cause | Named when, by whom | What ended it |
|---|---|---|---|
| A1, document save | A free-form hand-edited file is read by a parser; fence-aware and fence-blind parsing fail in opposite ways | The orchestrator wrote "fix the rule, not the instance" in round 2's fix. Each worker listed, under Risks, the exact case that the next review found (round 1's fix named round 2's finding; round 2's fix named round 3's) | Owner accepted round 4 at the raised limit (3 to 4) because the last case needs a hand-pasted example |
| A1, triage argument | One argument holds a number, a title or a title-plus-reason; guessing which | The orchestrator, in round 2's job text ("stop guessing where a title ends") | The last round let a minor residue go |
| A2, measuring script | Several separate streams of text, each unit built its own way; later, deletions mapped to units by line guesses | A fix worker, in the approach proposal after round 2; the orchestrator carried it into the next job; the reviewer of round 3 called it sound. Named again by workers after rounds 4, 5 and 6 | Round 7 passed. Three restructurings in a row, each opened new cases in the same script |
| A2, rule texts | Each round a worker wrote rule text the owner had not chosen; the next review found it too wide | A fix worker after round 3; the owner had already decided to settle every rule text themselves in a discussion | The owner's verbatim wording; then no more rule-text findings after round 4 |
| A2, whole target | New findings of a wide review each round | Nobody; the owner narrowed later reviews to "check only the last round's findings" after round 4 | Narrowed review scope, a limit raised to 10 at round 5, and round 7 pass |
| A3, notice | The notice knew a subset of the stored failure kinds | A fix worker after round 2 named a related cause ("one level deeper"); the orchestrator named the map after round 3, mid-run. The task's intent says the owner had to ask first; the event log shows the orchestrator's decision. I did not verify the conversation | The map fix. Round 4 had one minor finding; the round was accepted |
| A3, filing recovery | Draft values compared with values the store changes | Worker after round 2 (derived fields) | Fixed in round 2's job; no later round. A worker's proposal for a contract change (filing request id) was set aside as out of scope |
| A3, handoffs and exits | State and exit rules defined per phase, not once | The orchestrator after round 5, "per the recurring-area rule" (source of that rule unknown) | Two cause fixes; round 6 pass |
| A4 | None named; round 2's flaw was in the new code | Worker described a scope object in its decision | Round 3 pass |
| A5 | A semantic question (which object is affected) decided by parsing free text | The orchestrator wrote "stop patching phrases" after round 3; the proposed solution stayed in prose parsing (grammar, then word list, then word list over the whole text) | The owner after round 6: take the decision away from the prose (a structured field) |

- Who ended loops: owner decision in A1 (accept), A5 (new design) and A2 (scope, wording); the round limit never parked any of these five targets. In A3 the orchestrator accepted round 4 and passes came in rounds 6 and 9 after cause fixes.
- Limits were moved often. Task A2 changed the limit five times (values 3, 1, 10, 4, 5, 10); one change (10 to 4) happened in the same second the next fix job was created, and that job's result answered the paragraph's two questions. Task A3's owner raised the limit from 3 to 10 right after round 2's fix was created.
- Cause fixes that ended a loop enumerated a closed set (A3's map with a test over every kind) or took the decision off free text (A5's structured field, A1's refusal of ambiguous input). Cause fixes that restructured an open-ended parser (A2's script) each opened new cases in the next round.
**Evidence:** events, fix results and reviews of the five tasks.
**Confidence:** medium (the naming times come from the event log and results; conversations were not read).

### 5. Loop kind
**Answer:** Mostly (a), often with (c); one clean (b) and one non-loop.

| Loop | Kind | Evidence |
|---|---|---|
| A1, document save | (a) with (c): each fix swaps the failure case | The fix worker's Risks section predicted the next finding in rounds 1 and 2; each rule failed in a different input class; the last residue was accepted |
| A1, triage argument | (a), a patched parser | Rounds 1 to 3: title with colon, prefix title, numeric title; each found by probing a new input |
| A1, other 5 round 1 findings | none; independent (b) | Never recurred; rule does not fire for them |
| A2, measuring script | (a), then (c) | Same functions in rounds 1, 2, 3, 4, 5, 6; round 6 is a side effect of round 5's fix |
| A2, rule texts and spec records | (d) | The worker's text read wider than the decision; the spec kept superseded requirements that each round found elsewhere |
| A2, test kit | (b) and (c) | Round 3 asked for a full review, 5 new subjects; one finding is a side effect of a round 2 fix |
| A3, notice (rounds 1 to 3) | (a) | One notice, one new failure kind per round |
| A3, filing recovery | (a), two rounds | Fixed with a rule in round 2 |
| A3, handoffs (rounds 5, 7, 8) | (c) with (d) | New handoff text and validation fixes created the cases; round 7 findings were called "mostly fallout of the validation fixes" |
| A4, round 2 | (c) | A defect in code added by the round 1 fix; one plain fix ended it |
| A5 | (a), the textbook case, with (c) in the middle | The same finding re-found in 5 of 6 rounds; round 4's fix grew the word list to keep a replay green and round 6 failed on a grown word |

**Evidence:** tables above.
**Confidence:** medium. Kinds mix inside one task; one task has four.

### 6. Approach paragraph
**Answer:** Two tasks show the paragraph; two of its uses were useful, the rest noisy.

- Tasks A1, A4, A5: absent (A1 built it, A4 and A5 predate it). In A1 the orchestrator wrote a hand version in rounds 2 and 3 ("fix the rule, not the instance", "stop guessing"); the workers followed it by swapping rules, not by removing the weakness (see question 4).
- Task A2. The paragraph appears to have reached the fix of round 3 (its result answers both questions in the paragraph's words), the fix after round 4 and the fix after the owner's amendment (rule text). The limit was set to 4 in the same second that fix job was created; I cannot tell if that was on purpose.
  - Round 3 fix: "yes, one cause (several streams)", "yes, one list of records". Next round: the three classes of bug of round 3 did not return; new bugs appeared in the new parts (changed-since, list nesting). Helped, partly.
  - Fix after round 4 (rule text): claimed the cause was removed by the owner's verbatim wording; round 4 had just found the same family in the owner's wording. Later rounds showed no more rule-text findings, so the claim held after a second wording change.
  - Fix after round 4 (script): the worker named the shared cause and restructured. Round 5 found the deletion case that this fix patched by a one-line rule.
  - Fix jobs where the job forbade it: a worker wrote "Approach proposal" (stop patching the script by case). The orchestrator copied it into the next job as an input and it was done. The next review judged it sound.
- Task A3. Round 2's fix and the next carried the paragraph, because the limit was 3 and round 2 equals limit minus 1; the owner raised the limit to 10 just after. Evidence of what happened:
  - Round 2's worker answered the cause question accurately (two causes). One it could fix in its scope (a shared formatter, a redaction at the shared write boundary), and it did, and that was not the map; round 3 found the next failure kind. The other cause (filing recovery) needed a contract change that the job's scope forbade; the proposal was filed away.
  - Round 3's first dispatch still patched the two named symptoms with the paragraph present. The scope the orchestrator wrote listed those two findings; the paragraph came last. It took an orchestrator stop and a rewritten job (objective: remove the cause; scope item 0: enumerate every kind, one map, one test over all kinds) to produce the fix.
  - Later fix jobs (summary-page refreshes, a renumbering, an owner amendment) kept getting the paragraph (it is sticky for the target) and produced approach proposals that the orchestrator set aside or called repeats of the filed one, five times. None changed anything.
  - Cause-level jobs written by the orchestrator with a "Why" section (earlier rounds, kind of failure, "patching leaves the next one open") produced cause fixes and a pass in the next round (rounds 5 to 6; 7 to 9).
- Wording observations:
  - "Typical causes" and "typical approaches" in the paragraph match three families that did occur: values computed in several places, a function that gets a case each round, a requirement read wider. They omit the two families that ended loops: a table over a closed set, and taking the decision off free text.
  - "If your job forbids it, still make your best fix" lets the worker patch whenever the scope lists symptoms. In Task A3 that is what both jobs did.
  - "Would a different approach remove the cause" invited yes plus a stricter version of the same mechanism (Task A5, three times in a row, each time a worker or orchestrator wrote it as the rule change).
**Evidence:** worker answers under "Decisions taken" in the fix results of Tasks A2 and A3; the event log decisions on approach proposals; the current paragraph and trigger in the repository.
**Confidence:** medium (the dispatched prompt text itself is not stored in the task folders; presence is inferred from the answers and the limit values).

### 7. Wording
**Answer:** Which instruction would have ended each loop earliest:
- A1 (document save): "State what your rule still gets wrong. If that is a silent loss of data, make it a refusal." Round 1's and round 2's workers wrote the next finding into their own Risks; a rule that refuses what it cannot decide would have saved at least rounds 3 and 4.
- A1 (triage argument): "Say what the argument may hold; take one form only." Round 2's job asked for it; round 3 still overloaded one argument.
- A2 (script): a test that replays the old inputs and the old fixes' examples (the worker did compare old and new output once, after round 3). Rewrites after rounds 4 and 5 opened new cases.
- A3 (notice): "List every kind the code can store; one map; one test over all kinds." This ended the loop in one fix. It would have saved rounds 3 and 4 if given after round 2.
- A5: "Decide the question from data you control, not from text you read." This ended the loop (the owner's design) and would have saved four rounds.
- A4: nothing needed; the paragraph would have been overhead.

Wording that makes a worker patch anyway:
- "If your job forbids it, still make your best fix" (A3 rounds 2 and 3).
- A question about whether "a different approach" exists, with no test for "different" (A5, three stricter versions of one mechanism).
- Scope lists written per finding, placed above the paragraph (A3 round 3 first dispatch).
- A verify command that forces the old behaviour back: in A5 the replay forced word-list growth, which later failed.

Wording that over-engineers for kinds (b) and (c):
- Any instruction that says "restructure" or "prefer one function" without "only if there is a shared cause". In A4 round 2 and A2 round 3 (new findings), a restructure would have been wasted; in A2 three restructures in a row each opened a new bug.
- Asking for a cause section on findings that do not repeat: most round 1 findings never came back (A1 five of the six blocking or major findings, A5 three of four).

**Draft paragraph (9 lines), with the evidence behind each line:**

```
Finding {ids} of round {k} names a file that an earlier finding of {target} named: {earlier findings and their fix results}. Read them first.
1. Write `## Cause` in your result: what these findings have in common, or "no shared cause" and why.
2. If you find none, fix only this finding. Do not restructure.
3. Say what each earlier fix assumed and what case broke it. A known gap of your own fix that is of the same kind means you are patching.
4. A stricter version of the same rule, word list or pattern is not a different approach.
5. Change what the code decides from: one table over a closed set of kinds, a stored or structured value instead of re-reading free text, or a refusal where it cannot decide.
6. Test the class: one test through the whole path over every earlier example of this area and yours.
7. If you rewrite code, run the old cases against the new code; keep every earlier fix's tests green.
8. If the cause lies outside your scope or the spec, make the smallest safe fix and name the change that is needed under `## Cause`.
9. This overrides a Scope that lists only the symptoms.
```

| Line | Evidence |
|---|---|
| Intro | All five tasks; naming the earlier findings and fix results saves the worker the search (A2, A3 workers answered after reading them) |
| 1 | Cause sections written by workers in A2 and A3 were accurate; a fixed heading lets the tool check for it; findings of different causes exist (A3 round 2 had two) so each recurring finding needs its own entry |
| 2 | A4 round 2, A2 round 3 new findings, A3 round 5 findings 4 and 5 (new), A1's five non-recurring round 1 findings; guards kinds (b) and (c) |
| 3 | A1: Risks of the round 1 and 2 fixes named the next finding exactly; A5: the same for each step |
| 4 | A5 rounds 3 to 5: three stricter versions of one prose check; A1: fence-aware, then fence-blind, then ambiguity |
| 5 | A3's map (ended), A5's structured field (ended), A1's refusal (reduced the loss), A2's single record stream and old-file lookup (partial); named in the intent's own success test as "one map, one test over every kind" |
| 6 | A3's test over every map key; A5's regressions that run each earlier sentence through the whole assessment; A1's resolver tests that missed the next input |
| 7 | A2: rewrites after rounds 3, 4 and 5 each opened a new finding; one worker compared old and new output and found only the expected differences |
| 8 | A3 round 2: a contract change out of scope was set aside and recurred in later proposals; A5: the effective fix was a spec change decided by the owner |
| 9 | A3 round 3's first dispatch followed the symptom list; the orchestrator rewrote the job |

Lines 2, 7 and 9 are the ones that I could not tie to a loop that ended; they are guards derived from failures (A4 and A2 for line 2 and 7, A3 for line 9). Line 9 may conflict with the owner's rule that the worker chooses freely; it overrides the scope text only.
**Evidence:** tables of questions 1 to 6.
**Confidence:** medium. The loops that ended came from the owner or the orchestrator; no task shows a worker acting alone on this paragraph and ending the loop. Line 5 is stronger than the others: both loops that ended on a mechanism change used it.

## Options and tradeoffs

- **Earlier findings counted by severity.** Blocking or major only (as proposed) versus any severity for the earlier side. Any severity adds one true fire in five tasks (Task A3, round 7) and no false fire.
- **File match.** Basename (what my script used) versus full path versus path suffix. Task A2's bare names would break full-path matching; basename joins different files of the same name (a fixture file and the real file). Suffix matching handles both except two files of the same name in one review.
- **Hub files.** The rule fires on every finding when a target holds a few shared files (Task A2: 27 of 27). Options: accept the noise (the cost is a `## Cause` section answered "no shared cause"), or skip a hub file when it is named by more than half of the earlier findings. The second is a second rule to build and tune; the data (one task) does not demand it.
- **Same-round siblings.** Task A3 round 5 had two sets of findings with one shared cause each, no earlier overlap. A rule on repetition cannot see them. The orchestrator did the right thing without a rule.
- **Prior-finding references.** Reviewers already write "Prior finding N" in 21 of 50 relevant findings. Counting these would be an extra mechanical signal. The owner has chosen file overlap; this is a possible second source for later.

## Open questions

- Do dispatched fix prompts exist anywhere in a task folder? None of the five holds them, so which fixes carried the paragraph was inferred.
- Task A3: who named the map first, the owner or the orchestrator (intent and event log differ). Conversations were not read.
- Would the rule have changed Task A2? The target was so wide that the paragraph would have been on every fix from round 2 on. I cannot tell if workers would have answered "no shared cause" with ease, or restructured more.
- The sticky paragraph on fix jobs that answer no finding (summary-page refresh, renumbering). The owner's decision lists "each fix of a recurring round"; whether that covers every fix job of the round or only jobs that answer a recurring finding is not stated.
- Other targets of Task A4 (a per-job target parked at the round limit after three rounds; two others with four rounds) were outside my scope and I did not read them.

## Implications for the spec

- Rounds, not fix jobs, measure a loop. A fix job count of 4 or more is reached by a single round of independent findings (Task A4).
- The rule would first fire in round 2 in every task where a loop existed, so it is strictly earlier than the round-count trigger in these tasks (the limit was 3 to 4 in them), and independent of the limit (Task A3, Task A2 changed the limit freely).
- The rule needs a fix for noise in two cases: hub files, and a recurring finding whose earlier counterpart was minor. Evidence in 98 percent of findings holds a file name, but the formats vary: ranges with hyphen or en dash, links with anchors, a commit prefix, bare names, non-code artifacts. A parser must handle them, and must treat task-record files and files outside the repository as not matching.
- One fix job can answer several findings. `## Cause` must work per recurring finding or area (Task A3 round 2: two areas in one job); the paragraph should go only to fix jobs that answer a marked finding. Jobs that answer an owner amendment or a minor finding should not get it, and should not keep it by stickiness (Task A3: five set-aside proposals).
- Fix jobs recorded after the fact (Task A2 rounds 1 and 2) have no result worth a `## Cause`; a refusal of results without that section would block those records.
- The worker's own Risks section predicted the next finding in Task A1 twice. A check in the next review can use the earlier fix's Risks or Cause as input.
- The worker must be able to reach the cause. Where the cause is outside the job's scope or the spec, as in Task A3 (a contract) and Task A5 (a spec amendment decided by the owner), the paragraph needs a route (an approach proposal) that the orchestrator must act on, not file away. Three of the four loops ended by an owner or orchestrator decision, not by the worker.
- The loops that ended on a mechanism change did it by closing a set (A3), taking the decision off free text (A5), or refusing what cannot be decided (A1). The loops that restructured an open-ended parser (A2) kept finding cases for three more rounds. The paragraph's approach list should name these, and the review that judges `## Cause` should ask whether the new fix uses the same mechanism as the old.
- The loop can be raised or lowered freely; the owner moved the limit five times in one task. The new trigger must not depend on it, and parking at the limit stays as the last stop.

## Follow-up questions
