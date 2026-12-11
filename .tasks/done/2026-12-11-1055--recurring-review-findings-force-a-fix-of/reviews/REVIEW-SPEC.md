---
target: spec
verdict: changes-required
---

# Review: REVIEW-SPEC

## Findings

### 1. A rejected cause diagnosis can fall out of the fix loop — blocking

**Evidence:** `specs.md:75–85`, `121–131`, `182–189`, `198–200`. The review template allows an artifact section as Evidence.

**Breaks:** The intent requires a fix that patches another case to be refused or sent back.

**Expected:** The next reviewer checks each assigned recurring area, including a worker’s reason for claiming “no shared cause.” A rejected diagnosis or a remaining case leads to a fix that still targets the cause.

**Actual:** The reviewer is asked to judge only claimed causes. A worker can report “no shared cause,” patch one case, and leave the diagnosis unchecked. Even if the reviewer reports a major finding, citing only the Cause section satisfies the review template and gives the file matcher nothing to link. The next fix loses the paragraph.

**Suggested fix:** Require the reviewer to check every assigned area and cite the relevant repository file in any major finding that sends it back. Add an end-to-end acceptance case where a symptom patch produces `changes-required`, is marked recurring at collect, and gets the paragraph again at dispatch.

### 2. A scope-blocked cause can consume another round before its proposal is decided — major

**Evidence:** `specs.md:121–142`, `182–189`, `230–234`. `scripts/sae_lib/reviews.py:287–313`, `316–361` schedules the next review as fixes complete.

**Breaks:** [FLOW-RECUR] puts the proposal decision before the next review, and [DECISION-NO-EXTRA-PARK] preserves the existing round limit.

**Expected:** The affected review knows whether the cause was fixed, taken forward in an authorized follow-up, or set aside with a reason.

**Actual:** The gate blocks the next fix and `finish`, but allows the next review to run while the proposal is open. A worker can follow the instruction to fix what its scope allows, then receive a major finding for leaving the very cause it was forbidden to fix. That can consume the last round while the orchestrator is still deciding.

**Suggested fix:** Decide how each proposal outcome affects review readiness. When the proposal is taken, have the affected review check the code after the authorized fix. When it is set aside, give the reviewer the decision and its reason. Keep unrelated work moving.

### 3. The proposal gate has no outcome for a decision the mode parks — major

**Evidence:** `specs.md:133–149`, `304–311`. `references/interaction-modes.md:19–32` parks spec changes in `auto` mode and puts the question in the final report.

**Breaks:** [DECISION-PROPOSAL-BY-MODE] requires proposals to follow the interaction mode.

**Expected:** In `auto` mode, a proposal that needs a spec change can wait for the owner and appear in the report through the mode’s normal park flow.

**Actual:** The spec gives proposals two outcomes, take or set aside. A parked proposal stays open, and an open proposal prevents `sae finish` from producing the report where the question is supposed to appear.

**Suggested fix:** Define a logged park outcome, what remains blocked, and how the owner sees and resumes the deferred work. Add an acceptance case for an `auto` task with a proposal that requires a spec change.

### 4. A job ID is insufficient to identify a proposal decision — major

**Evidence:** `specs.md:133–149`. `scripts/sae_lib/findings.py:115–140` logs several kinds of decisions against the same job. `scripts/sae_lib/reviews.py:582–599`, `632–646` reads the result and announces proposals before verification can send the attempt back.

**Breaks:** [PROPOSAL-DECISION] requires an explicit decision on each proposal and a reportable reason for setting it aside.

**Expected:** Only a decision on the proposal in the accepted result clears its gate. An unrelated decision or a rejected attempt has no effect on that gate.

**Actual:** The acceptance case says a decision with `--job <that fix>` unblocks dispatch. The same fix can also have a decision settling a disputed finding. A result can contain a proposal, fail verification, and be replaced by a result with a different proposal. The spec leaves both cases ambiguous.

**Suggested fix:** Open the proposal when collection accepts the writer result as done. Give the existing log command an explicit way to record a disposition and reason for that proposal. Check that an unrelated same-job decision leaves it open and that a rejected attempt leaves no open proposal.

### 5. Splitting a round puts the Cause requirement on unrelated fixes — major

**Evidence:** `intent.md:80–82`, `108`; `specs.md:92–99`, `193–204`; `research/LOOPS-A.md:285–291`. `scripts/sae_lib/planning.py:199–230` links fixes to a job or integration review round.

**Breaks:** The intent limits the paragraph to jobs that answer a recurring finding and rules out extra ceremony for other findings.

**Expected:** If one fix answers a recurring finding and another addresses an unrelated finding from the same round, only the first receives the paragraph and needs a Cause section.

**Actual:** The split-round rule gives both fixes the full paragraph. The unrelated fix must respond to it to pass collection. The current round link alone also cannot tell which findings each fix owns.

**Suggested fix:** Make the assignment of findings to fixes explicit when a round is split. Use that assignment for the paragraph and the Cause requirement. Add a split-round acceptance case with one recurring finding and one unrelated finding.

## Notes

- `intent.md:101–104` says draft v3 still awaits the owner. `specs.md:212` and `313–318` record it as approved. Reconcile those records before the plan treats the wording as settled.