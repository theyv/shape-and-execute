# Spec: Recurring review findings force a fix of their cause

## Summary

`sae` marks a review finding as recurring when it names a file that an earlier finding of the
same target named. The fix job that answers such a round gets a new approach paragraph in its
prompt and must write a `## Cause` section; `sae collect` refuses its result without one. The
next review round judges that Cause section and any approach proposal; a wrong diagnosis or a
sound proposal becomes an ordinary finding at the code, so the review loop itself carries it
on. No new gate is added: the orchestrator triages these findings as today. The old trigger, the round count near
`max-review-rounds`, is removed; the round-limit park stays as it is.

## Domain language

**Recurring finding** — a blocking or major finding of review round k >= 2 whose Evidence names
a file that a finding of an earlier round of the same target named.
_Avoid:_ repeated finding, same-area finding.

**Target** — what a review round reviews: one job (its job review rounds) or the integration
(the integration review rounds).

**Approach paragraph** — the fixed text that `sae` adds to the prompt of a fix job that answers a
round with recurring findings (text in [APPROACH-PARAGRAPH]).
_Avoid:_ approach check, cause instruction.

**Cause section** — `## Cause` in a fix result: the diagnosis of a recurring area, or
"no shared cause" and why.

**Approach proposal** — `## Approach proposal` in any writer result: a change that would stop the
same kind of finding from coming back and that the worker may not make.

## Scope

### In scope
- Recurrence marking at `sae collect` of a review round, for job review rounds and integration
  review rounds.
- The approach paragraph in fix prompts, the required Cause section, and its check at collect.
- The Cause check in the next review round.
- The texts that must agree with this: `worker.md`, `reviewer.md`, `execute.md`,
  `templates/job-result.md`.
- Removal of the round-count trigger (APPROACH-CHECK) and its stickiness.

### Out of scope
- The round-limit park and `max-review-rounds`: unchanged.
- Same-round siblings (findings of one round with one shared cause and no earlier finding): no
  rule; the orchestrator handles them as today.
- Scope fences between parallel fix jobs of one round (a shared cause cut in two): not handled
  here.
- Hub-file filtering: false fires on files that most findings name are accepted.
- A reviewer-side classification of recurrence (a `Repeats` field): not built.

## Requirements

### [RECUR-MARK] Mark recurring findings at review collect
When `sae collect` reads a review round k >= 2 of a target, it marks each blocking or major
finding as recurring when the finding's Evidence names a file that any finding (any severity)
of an earlier round of the same target named. This holds in every round, also in a round that
reviews new work (`limit: changes`). `sae` stores the marks with the round: for each recurring
finding, its number, the shared file or files, and the earlier findings (round and number).
`sae collect` prints one line per recurring finding. `max-review-rounds` has no effect on the
marking.

Acceptance:
- [ ] A test replays the case of the intent with anonymous fixture reviews: round 1 finding 3
      and round 2 finding 1 name the same file; round 2 finding 1 is marked recurring with
      "round 1, finding 3".
- [ ] A minor finding of round 2 that names a shared file is not marked; a major finding of
      round 2 that shares a file only with a minor finding of round 1 is marked.
- [ ] A round 1 finding is never marked.
- [ ] A finding in a `limit: changes` round that names a file of an earlier finding is marked.
- [ ] With `max-review-rounds` at 3 and at 10, the marks of the same reviews are identical.
- [ ] Marks of a job's review rounds use only that job's earlier rounds; marks of integration
      rounds use only earlier integration rounds.

### [EVIDENCE-PATHS] Read file paths from Evidence
`sae` reads the file paths of a finding from its Evidence field. It accepts every format seen
in the research (research/LOOPS-A.md and research/LOOPS-B.md, question 3): backticked
`path:lines` with hyphen or en dash ranges and comma lists of ranges; several paths separated by
`;` or `,`; the continuation form (`:34` after a path); a path inside prose; a Markdown link
with an anchor (`[label](path#L12)`); a commit prefix (`<sha>:path:lines`); old and current
review templates (the field set with `Affects` and the one with `Expected`). Two paths are the
same file when one is a path suffix of the other. These do not count: files of the task record
(`.tasks/` paths, the spec, the brief, job files, results), paths outside the repository, and
items that are not paths (requirement IDs, section titles, test names). A finding without a
readable path is never marked.

Acceptance:
- [ ] A test covers each format above and extracts the expected paths.
- [ ] Two findings that share only the spec or a `.tasks/` path are not linked.
- [ ] `docs/x.md` and `x.md` in the same target are the same file; `a/x.md` and `b/x.md` are not.

### [APPROACH-PARAGRAPH] Fix prompts of recurring rounds carry the approach paragraph
A fix job gets the approach paragraph when it answers at least one recurring finding. A fix job
answers every finding of the round it answers, except the findings set aside with `--let-go`;
when the orchestrator splits a round, it answers only the findings it names with
`--findings <numbers>`. The numbers refer to the round the fix answers, in both forms of
`sae job add`: `--fix-of <writer-job>` for a job review (the job's last changes-required round)
and `--fix-of <round>` for an integration round. The fix job gets the approach
paragraph in its dispatch prompt (text in "Technical contract"), filled in with the recurring
findings, the earlier findings and the shared files, followed by the paths of the earlier
review results and of the results of the fix jobs that answered them. The paragraph comes
after the job's own scope text in the prompt. A fix job of a round without recurring findings
does not get it, also when an earlier fix of the same target got it (no stickiness). Fix jobs
that answer an owner amendment or a walkthrough, not a review round, never get it.

Acceptance:
- [ ] The fix job of the replayed round 2 gets the paragraph with "round 1, finding 3" and the
      shared file; the fix job of a round 3 without recurring findings does not.
- [ ] In the prompt, the paragraph follows the job's scope text.
- [ ] A round split into two fix jobs, one with `--findings` naming the recurring finding and
      one naming only an unrelated finding: only the first gets the paragraph and needs a
      Cause section. Tested for a job review (`--fix-of <writer-job>`) and for an integration
      round (`--fix-of <round>`).
- [ ] A recurring finding set aside with `--let-go`: a fix of the round without `--findings`
      does not answer it and gets no paragraph for it.
- [ ] The paragraph text in the prompt equals the text in "Technical contract", with only the
      fill-ins changed.

### [CAUSE-REQUIRED] Collect refuses a fix result without a Cause section
When the prompt of a fix job carried the approach paragraph, `sae collect` of its `done` result
refuses with exit 3 while `## Cause` is missing or empty. The message names the section and
prints the resume command. "no shared cause" with a reason is a valid Cause section. A
`parked` or `failed` result is not refused for this. A result of a fix job without the
paragraph needs no Cause section.

Acceptance:
- [ ] A `done` result without `## Cause` of a fix with the paragraph: exit 3, nothing merged,
      the message names `## Cause` and the resume command.
- [ ] The same result with `## Cause` "no shared cause: <reason>" is collected.
- [ ] A fix without the paragraph is collected without a Cause section.

### [CAUSE-CHECK] The next review round judges the Cause section and the proposal
The prompt of review round k + 1 of a target points the reviewer to the Cause section of every
fix result that answered round k and carried the paragraph, as it points today to an approach
proposal. The prompt lists the recurring findings that each fix answered (from
the marks of [RECUR-MARK]), and the findings of round k set aside with `--let-go`, with their
reasons. The reviewer checks each listed recurring finding against the Cause section, "no shared
cause" included: is there a diagnosis, is the cause removed, or are only the named cases
patched? A missing or wrong diagnosis, a patched cause, or an approach proposal that holds
becomes a major finding whose Evidence names the code it concerns and the file of the earlier
finding (also when the fix moved the code), so that [RECUR-MARK] links it. The reviewer does not
raise a finding set aside with `--let-go` again unless the reason no longer holds.

An approach proposal is decided once. When a review of the same target follows the job (always
for a fix of a review round), `sae collect` says that the next review judges the proposal, and
asks for no decision now; the decision is the triage of the finding that review raises. When no
review follows, `sae collect` reports the proposal as a decision, as today.

Acceptance:
- [ ] The prompt of the round after the replayed fix contains a pointer to its Cause section.
- [ ] `reviewer.md` tells the reviewer, in one or two sentences, to check every listed
      recurring finding against the Cause section, and to make such a finding major and cite
      the code and the earlier finding's file.
- [ ] A fix that answers two recurring findings and diagnoses one: the next round's prompt
      lists both.
- [ ] `sae collect` of a fix result with an approach proposal says that the next review judges
      it; of a writer result with a proposal and no review to follow, it reports a decision as
      today.
- [ ] An end-to-end test: a fix that patches one case with "no shared cause" → the next round,
      with a finding at the same code file, is `changes-required` and the finding is marked
      recurring → its fix gets the paragraph again.

### [TEXTS-AGREE] Protocol texts agree with the mechanism
- `worker.md`: the rule "what lies outside the job's scope becomes a finding" yields when the
  prompt says otherwise (the approach paragraph does). A change the spec or a boundary forbids,
  named under `## Approach proposal`, is not a reason to park; an ambiguity or contradiction in
  the spec still is.
- `templates/job-result.md`: a `## Cause` section, required only when the prompt carries the
  approach paragraph, deleted otherwise.
- `reviewer.md`: the Cause check of [CAUSE-CHECK].
- `execute.md`: recurring findings in the triage step; a fix job for recurring findings names
  the area and its findings, not only the symptoms, and never asks for the "smallest" or
  "minimal" change; `--findings` when a round is split; an approach proposal that a review
  will judge is not a decision at collect.

Acceptance:
- [ ] Each of the four files carries the change above, in at most a few lines each.
- [ ] No text in the skill still describes the round-count trigger.
- [ ] Every text change of this requirement passes a review against the agentic-systems
      guidelines before the owner reads it [human, 2026-12-11]: the owner keeps the skill texts
      hand-crafted and reads each change, the execute.md line on "smallest" and "minimal"
      included.

### [OLD-TRIGGER-GONE] Remove the round-count trigger
The approach check by round count (`approach_check`, `mark_approach_check`, the stored
`approach_check` flag, the old `APPROACH_PARAGRAPH` text) is removed. The round-limit park
(`limit_park`) and its park story stay as they are.

Acceptance:
- [ ] A fix of round N - 1 without recurring findings gets no paragraph.
- [ ] The round-limit park behaves as before (existing tests pass).

## Key flows

### [FLOW-RECUR] A recurring area
Review round 2 → `sae collect` marks finding 1 recurring (round 1, finding 3) → the orchestrator
adds the fix job → `sae dispatch` adds the approach paragraph after the scope → the worker
writes `## Cause`, fixes the cause, maybe an `## Approach proposal` → `sae collect` checks
`## Cause` → round 3 judges the Cause section and the proposal → pass, or a finding at the code
(wrong diagnosis, patched cause, or a proposal that holds) that recurs by file → the
orchestrator triages it as today (fix, or `--let-go` with a reason, which the final report
lists) → the next fix gets the paragraph again → the round limit parks as today.

## Rules and edge cases

### [EDGE-SPLIT-ROUND] A round split into several fix jobs
Only a fix job whose `--findings` include a recurring finding gets the paragraph, listing only
its own recurring findings. Without `--findings`, a fix job answers the whole round, minus the
findings set aside with `--let-go`.

### [EDGE-DISPUTED] A recurring finding the worker disputes
The worker lists it under `## Disputed findings`, as today, and writes "no shared cause:
disputed" for it under `## Cause`.

### [EDGE-RECORDED-AFTER] Fix jobs recorded after the fact
A fix job that is recorded for work done before it was registered gets no paragraph; the round
it answers is marked as usual.

### [EDGE-RESUME] A resumed fix job
A resumed fix job keeps the paragraph it was first dispatched with.

## Technical contract

### Interfaces
The approach paragraph, settled by the owner (draft v3, `prototypes/approach-paragraph-v3.md`).
`{...}` are fill-ins:

```
Finding {ids} repeats an area: {earlier findings} named {file}. Read those findings and the
results of the fixes that answered them, with their Decisions taken and Risks.

1. Write `## Cause` in your result, one entry for each area. State the rule, value or
   assumption that is wrong in this finding and the earlier ones, not the case that failed.
2. If they share no cause, write "no shared cause" and why. Then fix the named findings as
   usual and do not restructure.
3. The cause may be an earlier fix, or a requirement read wider or narrower than the spec.
   Then correct that fix or reading. Do not add a layer beside it.
4. A stricter version of the same rule, word list or pattern is the same fix again. Examples
   of what ended such loops before, not orders: one table over a closed set of kinds; a stored
   or structured value instead of re-read text; a refusal where the code cannot decide.
5. Before you finish, ask what case of the same kind your fix leaves open. If you can name
   one, you are still patching: change the fix.
6. Fix every place that has this cause, not only the named findings, and leave other places
   alone. This overrides a job scope that lists only the findings, and the rule that other
   problems become findings. It does not override the spec or a boundary of the job.
7. If removing the cause needs a change that the spec or a boundary forbids, do not make it.
   Fix what you may, and describe the needed change under `## Approach proposal`.
8. Test the class, not the case: run every earlier example of this area through the changed
   code. Where the cause is a set of kinds, cover every kind; the test fails on a kind it
   cannot classify and never skips it. Where state is involved, cover data written before your
   fix, a restart, and a failed read or write.
```

### Technical constraints
- `sae` stays Python 3.9+, standard library only (AGENTS.md).
- Changes to prompt text (`references/`, `templates/`, the paragraph in `prompts.py`) are made
  by one job with a hold after it (AGENTS.md).
- No migration of old task records (Project Stakes).
- Every fixture and test text is anonymous: generic paths and domains only (public repository).

## Decisions

### [DECISION-FILE-TRIGGER] Recurrence is detected by file overlap, by `sae`
**Decision:** `sae` marks a finding recurring by a shared file in Evidence; the reviewer does
not classify recurrence.
**Reason:** The owner found the reviewer-side classification and a prescribed fix shape too
rigid, and suggested touching the same files as the signal. Research: the rule fires in round 2
in every real loop; about 14 of 17 (group B) and 41 of 47 (group A) fires are true.
**Based on:** user decision; research/LOOPS-A.md; research/LOOPS-B.md
**Provenance:** [human]

### [DECISION-WORKER-FREE] The worker chooses the fix
**Decision:** The paragraph asks for a diagnosis (`## Cause`) and gives examples, never a
required shape (no "one file and function", no required class test shape).
**Reason:** The owner: a worker that finds a better solution must be free to use it.
**Based on:** user decision
**Provenance:** [human]

### [DECISION-NO-EXTRA-PARK] Parking stays at the round limit
**Decision:** A repeated recurrence does not park the target; each fix of a recurring round
gets the paragraph again; the target parks only at `max-review-rounds`.
**Reason:** The owner rejected a fixed park on the second or third repetition.
**Based on:** user decision
**Provenance:** [human]

### [DECISION-ALL-ROUNDS] The rule runs in every round and for both targets
**Decision:** Job review rounds and integration rounds; rounds that check earlier findings and
rounds that review new work.
**Reason:** Both kinds of target loop; restricting to finding-only rounds would miss a real
loop found in a full review (group A).
**Based on:** user decision; research/LOOPS-A.md
**Provenance:** [human]

### [DECISION-RULE-DETAILS] Severity, matching and noise
**Decision:** The current finding is blocking or major; the earlier one may have any severity.
Paths match by suffix; task-record files and paths outside the repository do not count. Hub
files are accepted as noise.
**Reason:** Any earlier severity adds one true fire and no false one; bare names break
full-path matching; a false fire costs one "no shared cause" answer.
**Based on:** research/LOOPS-A.md; research/LOOPS-B.md
**Provenance:** [agent]

### [DECISION-NOT-STICKY] Only fixes of recurring rounds get the paragraph
**Decision:** No stickiness; the paragraph follows the recurrence of the round being fixed.
**Reason:** The sticky paragraph produced five empty proposals on unrelated fixes in one task.
**Based on:** research/LOOPS-A.md
**Provenance:** [agent]

### [DECISION-ONE-HOME] Cause is the diagnosis; Approach proposal is the blocked change
**Decision:** `## Cause` holds only the diagnosis. A change the worker may not make goes to
`## Approach proposal`, in every job, as today.
**Reason:** The owner saw a logic gap in a draft that put the blocked change in two sections
with different handling.
**Based on:** user decision
**Provenance:** [joint]

### [DECISION-LOOP-ENFORCES] The review loop carries causes and proposals; no proposal gate
**Decision:** No gate, state or log command for approach proposals. The next reviewer turns a
wrong diagnosis or a sound proposal into a finding at the code; it recurs by file, and the
orchestrator triages it as any finding: fix, or `--let-go` with a reason (listed in the final
report), deciding within the interaction mode as today.
**Reason:** The spec review found four gaps in a proposal gate (an open proposal used up a
round, no park outcome, no way to name the decided proposal, rejected attempts). The owner
asked for a simpler design without new ceremony. One mechanism instead of two.
**Based on:** user decision; reviews/REVIEW-SPEC.md
**Provenance:** [joint]

### [DECISION-PARAGRAPH-TEXT] The paragraph text
**Decision:** The text in "Technical contract", draft v3.
**Reason:** Built from both research drafts; checked against the agentic-systems guidelines;
the owner approved it.
**Based on:** user decision; research/LOOPS-A.md; research/LOOPS-B.md
**Provenance:** [joint]

## Research basis
- [research/LOOPS-A.md](research/LOOPS-A.md) — five past fix loops: rule results, Evidence formats,
  loop kinds, the old paragraph in use, a wording draft.
- [research/LOOPS-B.md](research/LOOPS-B.md) — five more loops: the same questions; the
  `limit: changes` observation; wording that kept workers patching.

## Amendments

- **[AMEND-1]** — [EDGE-RECORDED-AFTER] changes: a fix job recorded for work done before it was
  registered gets the paragraph like any other fix of a recurring round, and answers it with
  "no shared cause: work recorded after the fact". There is no `changes: none` exemption and no
  separate registration option for such fixes. Reason: one rule without a new CLI option; the
  case is rare. Provenance: REVIEW-RECUR-FIX-LOOP findings 1 and 3, owner's choice [human].
