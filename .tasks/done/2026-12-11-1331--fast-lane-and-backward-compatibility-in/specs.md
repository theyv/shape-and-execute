# Spec: Fast lane for mini tasks, and backward compatibility in Project Stakes

## Summary

Part A: shape-and-execute gets a fast lane for small tasks. The agent proposes it at intake, or
the owner asks for it. The orchestrator writes a short spec and the jobs itself, stops once with
a plain-words summary, and the owner's "ok" approves spec and plan together and starts execution.
Execution, the integration review and finish work as in the full flow. The fast lane is a stored
task setting, so a fresh session continues it.

Part B: the Project Stakes template gets an optional sixth line, `Backward compatibility:`. The
stakes question asks it. `sae status` asks about any template line that an existing profile
lacks, until the owner writes it.

## Domain language

**Fast lane** — the short path of the skill for a small task: no planner, spec and plan reviews
off unless the owner asks for them at the one stop, job reviews off, one approval for spec and
plan. Stored as the task setting `lane=fast`.
_Avoid:_ quick mode, mini mode, express.

**Full flow** — the normal path (shape.md, plan.md, execute.md). Stored as `lane=full`.

**One stop** — the single point in the fast lane where the orchestrator shows the plain-words
summary (requirements and job list) and waits for the owner.

**Switch message** — the short message at a proposal, entry or exit of the fast lane.

## Scope

### In scope
- `references/modes/fast.md`: criteria, flow up to `sae start`, the one stop, switch messages,
  leaving the fast lane.
- `sae`: the `lane` setting, `sae new --fast`, `sae approve <task> spec plan`.
- Pointers in SKILL.md (mode table) and shape.md (when to propose the fast lane).
- Viewer: a fast-lane mark; the Plan card keeps its current "planned inline" display.
- Project Stakes: the `Backward compatibility` line in the template, the stakes question, the
  viewer help and the missing-line question in `sae status`.
- This repository's profile uses the new line.
- README updated for both parts.

### Out of scope
- A command to finish a task from the shaping phase. The fast lane removes the case that needed
  it [human].
- A merged "Shape & Plan" card in the viewer [human].
- An extra rule in `reviewer.md` about old saved data [human].
- A `FIRST-RUN-WALKTHROUGH` job [human].
- The friction that after `sae start` the task folder exists only in the task worktree. It is
  not specific to the fast lane.

## Requirements

### [LANE-SETTING] The fast lane is a stored task setting
A task has the setting `lane` with the values `fast` and `full`. A new task gets `full`, unless
it is created with `sae new --fast`. `sae set <task> lane=fast` and `lane=full` switch it in the
phases `shaping` and `planning`, until the plan is approved. Approvals already recorded stay. The settings card shows the lane only when it is `fast`, so the
card of a full-flow task does not change.

Acceptance:
- [ ] `sae new "<title>" --fast` and `sae new "<title>" --from <file> --fast` create a task with
      `lane=fast`; `sae status` shows it in the settings card.
- [ ] A task created without `--fast` has `lane=full`; its settings card has no lane line.
- [ ] A task whose `settings.json` has no `lane` key reads as `lane=full`.
- [ ] `sae set <task> lane=...` after plan approval, or in phase `executing`, `done` or
      `abandoned`, is refused with a message that names the reason.

### [LANE-REVIEW-POINTS] Review points follow the lane
Entering the fast lane (`sae new --fast` or `sae set <task> lane=fast`) sets the review points
to `integration` only: spec review, plan review and job reviews are off. Leaving it
(`sae set <task> lane=full`) restores the default review points of the project, as a new task
would get them. The owner may still turn any review point on or off with `sae set <task>
review=...` while the task is in the fast lane; that does not change the lane.

Acceptance:
- [ ] After `sae new --fast`, the review points are `integration`.
- [ ] After `sae set <task> lane=full`, the review points equal those of a new full-flow task in
      the same repository.
- [ ] `sae set <task> review=spec,integration` on a fast-lane task keeps `lane=fast` and makes
      `REVIEW-SPEC` due, as in the full flow.

### [APPROVE-BOTH] One call approves spec and plan
`sae approve <task> spec plan` records both gates in one call, in that order. It applies every
check that the two single approvals apply. When any check fails, it records neither gate. It
works in the full flow too. `sae approve <task> spec` and `sae approve <task> plan` work as today.

Acceptance:
- [ ] On a shaping task with a clean spec and at least one job, the call records both approvals
      and the task is in phase `planning` with the plan approved, ready for `sae start`.
- [ ] When the plan check fails (for example no jobs), the call exits 3 and the task stays in
      phase `shaping` with no spec approval.
- [ ] When a due `REVIEW-SPEC` or `REVIEW-PLAN` is not collected, the call is refused, as the
      single approvals are.

### [FAST-MODE-FILE] One reference file covers the fast lane up to execution
`references/modes/fast.md` lets the orchestrator run a fast-lane task from intake to `sae start`
without loading shape.md or plan.md. It holds:
- when to propose the fast lane and when to leave it (the criteria accepted on 2026-11-03,
  intent.md);
- the flow: intake → optional research → short spec → jobs written inline (no planner, no
  `plan.md` for one or two jobs) → the one stop → `sae approve <task> spec plan` → `sae start`;
- the one stop: a plain-words summary of the requirements and the job list, and one question:
  "a review before the start?". On "yes", one review runs: the plan review, which sees the spec
  and the jobs together. The orchestrator turns the `plan` review point on, approves the spec,
  collects the review, fixes the jobs itself (there is no planner) and brings disputed findings
  to the owner; then it approves the plan and starts. On "no", `sae approve <task> spec plan`
  and the start follow at once;
- the switch messages (proposal, entry, exit), each in the frame: what the fast lane is → what
  it skips and what it keeps → why now → how to change your mind. They are in English;
- how to leave: `sae set <task> lane=full`, then continue with shape.md or plan.md; what is
  written so far stays.
fast.md runs `sae start` itself, right after the approval, in the same session: the owner's
"ok" at the one stop covers the start card, which the orchestrator shows without waiting. Then
the orchestrator follows execute.md from its Loop. execute.md does not change, so the full flow
is not affected. A session that resumes after a context reset, before `sae start`, follows
execute.md as usual and waits for the start card once more.

Acceptance:
- [ ] An orchestrator that reads SKILL.md and fast.md only can take a fast-lane task to
      `sae start` with every `sae` command it needs named in fast.md.
- [ ] fast.md never tells the agent to switch lanes alone: proposal and exit wait for the
      owner's word.
- [ ] fast.md keeps the rule that every task gets a spec.
- [ ] After the owner's "ok" at the one stop, the first worker starts with no further owner
      response, when the owner asked for no review.

### [FAST-CHECK-QUIET] No plan.md warning in the fast lane
In a fast-lane task, `sae check` and the approvals do not warn about a missing `plan.md` or a
missing "Riskiest assumptions" section, whatever the number of jobs.

Acceptance:
- [ ] A fast-lane task with two jobs and no `plan.md` passes `sae approve <task> spec plan` with
      no warning about `plan.md`.

### [FAST-ENTRY] The agent proposes, the owner decides
SKILL.md's mode table sends a fast-lane task in phase `shaping` or `planning` to fast.md. shape.md
tells the agent, at intake, to load fast.md and propose the fast lane when the task looks small
by fast.md's criteria. The owner may also ask for it directly. The agent never enters or leaves
the fast lane without the owner's word.

Acceptance:
- [ ] SKILL.md's mode table has a row for the fast lane.
- [ ] shape.md names the proposal at intake in at most three lines and points to fast.md for the
      criteria and the message.

### [FAST-JOB-REVIEW-NOTICE] The owner hears once that job reviews are off
In a fast-lane task with job reviews off, when the first job is dispatched, the owner is told
once that job reviews are off in the fast lane and that they can ask to turn them on.

Acceptance:
- [ ] The notice appears once per task, at the first job dispatch, not at later ones.
- [ ] A fast-lane task whose owner turned job reviews on gets no notice.
- [ ] A full-flow task gets no notice.

### [VIEWER-FAST-MARK] The viewer shows the fast lane
The viewer marks a fast-lane task with "⚡ fast lane" on the Shape card and in the settings view.
The Plan card keeps its current display ("planned inline" when there is no planner). A full-flow
task looks as today.

Acceptance:
- [ ] A fast-lane task shows the mark on the Shape card and in the settings view.
- [ ] A full-flow task shows no mark.

### [STAKES-BACKCOMPAT-LINE] Project Stakes ask about backward compatibility
The Project Stakes template gets an optional line `Backward compatibility:`, right after
`Acceptable breakage:`. It says how much old saved data, old formats and old configurations must
keep working after a change, and what must hold even when they do not (for example: never crash,
never block normal work). The stakes question printed by `sae status` asks it as one more
bullet, marked optional. The model answer (the game for a kid) shows it, in the template, the
stakes question and the viewer help:
`Backward compatibility: None. An old save may stop loading after an update; the game must still start.`
The `Don't build` line of the model answer becomes `Recovery for nearly impossible races.`, so
the two lines do not repeat each other. The template's help comment for the line and the stakes
question ask: "must old saved data, formats and configs keep working after a change? If not,
what must still hold?" [human, approved 2026-12-11]. The guidance says that an answer of "None"
still names what must hold, usually that old data never crashes the tool or blocks normal work
(REVIEW-SPEC finding 4).

Acceptance:
- [ ] The template, the stakes question and the viewer help list six lines in the same order
      and use the same model answer.
- [ ] The viewer's empty Project Stakes draft has the new label.
- [ ] A `Backward compatibility:` line with a value reaches every dispatch prompt; a line with no
      value does not.

### [STAKES-MISSING-LINE] sae status asks about missing template lines
When the Project Stakes are set in the profile and use the template's labelled lines, and one or
more template labels are missing as lines, `sae status` (with and without a task) prints a short
question for the owner. It names each missing label with its one-line meaning and says: write
the answer to the profile, or write the label with no value to skip it. A label line with no
value counts as present, so writing it silences the question.

Acceptance:
- [ ] A profile with the five old lines makes `sae status` ask about `Backward compatibility`.
- [ ] After the owner writes `- Backward compatibility:` with no value, the question is gone and
      the dispatch prompt is unchanged.
- [ ] A profile with the "not set" line only, and Project Stakes found in AGENTS.md or CLAUDE.md,
      get no missing-line question.
- [ ] While the stakes are not set at all, only the existing stakes question appears.

### [STAKES-OWN-PROFILE] This repository uses the new line
`.tasks/repo/profile.md` of this repository moves its backward-compatibility statement from
`Don't build` into the new line, with the same meaning [human, approved 2026-12-11]:
`Backward compatibility: None for old configs and task records (no users yet): no migrations, no legacy paths. An old record may be ignored, but it must never crash sae or block a task.`
`Don't build: Team features, deep Windows support. Small, quick Windows fixes are fine.`

Acceptance:
- [ ] The profile has a `Backward compatibility:` line, and `Don't build` no longer repeats it.

### [DOCS-README] README describes both parts
README describes the fast lane (how to ask for it, what it skips and keeps) and lists the new
Project Stakes line.

Acceptance:
- [ ] README names `--fast` or how to ask for the fast lane, and the six Project Stakes lines.

## Rules and edge cases

### [EDGE-LANE-EXIT-AFTER-JOBS] Leaving after jobs were written
When the owner leaves the fast lane after the orchestrator has written jobs, the jobs stay. The
full flow continues from the current phase; the orchestrator may add a planner or keep the jobs
as an inline plan, as plan.md already allows.

### [EDGE-STAKES-FREEFORM] Stakes in another format
Project Stakes found in AGENTS.md or CLAUDE.md, or in a profile section without any template
label line, are free-form. `sae status` does not ask about missing lines for them.

## Decisions

### [DECISION-FAST-FILE] A separate mode file, execution unchanged
**Decision:** The fast lane lives in `references/modes/fast.md`, which covers shaping and
planning in short form. Execution follows execute.md.
**Reason:** The friction was loading three mode files to find what to skip. The execution loop
is the same, so a copy would drift.
**Based on:** user decision (2026-11-03 mechanism, 2026-12-11 Q4)
**Provenance:** [human]

### [DECISION-ONE-STOP] One stop, one approval
**Decision:** One stop shows requirements and jobs together; the owner's "ok" approves both gates
through `sae approve <task> spec plan` and starts execution. Spec and plan files stay separate.
**Reason:** The owner wanted one stop: "Show me the spec summary before starting the job." Separate
files keep `sae` and the viewer unchanged.
**Based on:** user decision (2026-12-11 Q3, Q5, Q6)
**Provenance:** [human]

### [DECISION-LANE-SETTING] The lane is stored
**Decision:** `lane` is a task setting; review points follow it.
**Reason:** A fresh session after a context reset or a handoff must know which mode file to load.
**Based on:** user decision (2026-12-11 Q7)
**Provenance:** [human]

### [DECISION-FAST-REVIEWS] Review defaults in the fast lane
**Decision:** Spec and plan reviews off. At the one stop, one question "a review before the
start?"; "yes" runs the plan review only, which sees spec and jobs together. Job reviews off,
with a one-time notice at the first dispatch. Integration review on.
**Reason:** A small task saves on reviews; the final integration review covers the jobs.
**Based on:** user decision (2026-11-03, 2026-12-11 Q7, Q9; REVIEW-SPEC finding 1)
**Provenance:** [human]

### [DECISION-STAKES-LINE] A sixth Project Stakes line
**Decision:** An optional `Backward compatibility:` line, without a reviewer.md rule.
**Reason:** In another repository, compatibility with old saved records multiplied one merge job
into six review rounds. The owner's view: such a statement belongs in the Project Stakes, and a
project that is not in production must move fast. A separate line makes the owner answer it once
per repository; reviewers already grade findings against the stakes.
**Based on:** user decision (2026-12-11 Q1)
**Provenance:** [human]

### [DECISION-MISSING-LINE] Answering silences the question
**Decision:** `sae status` asks about each missing template line; writing the label, even with no
value, silences it. No config flag, no doctor check.
**Reason:** The owner wanted existing repositories to learn about the new line without
overbuilding. The existing "not set" question already works this way.
**Based on:** user decision (2026-12-11 Q2)
**Provenance:** [joint]

### [DECISION-NO-WALKTHROUGH] No owner walkthrough job
**Decision:** This task gets no `FIRST-RUN-WALKTHROUGH` job, although the profile rule covers
questions after an update.
**Reason:** The owner judges the change too simple for it.
**Based on:** user decision (2026-12-11 Q2)
**Provenance:** [human]

## Amendments

### [AMEND-1] Fast-lane criteria in SKILL.md, entry message from sae, switch messages in the conversation language
- SKILL.md says in a few lines what the fast lane is and when to propose it, so the router can
  judge a new task without loading fast.md. shape.md points to these criteria and no longer to
  fast.md for them; fast.md keeps the full criteria and the leave signals. The owner still
  confirms every proposal.
- `sae new --fast` and `sae set <task> lane=fast` print the entry message (what the fast lane
  skips and keeps, the one stop, switching until plan approval), derived from the review-point
  presets. The orchestrator relays it. fast.md no longer carries the entry model. The proposal
  and the exit messages stay agent-written in the fast.md frame, because their core is a
  task-specific reason.
- Switch messages are written in the conversation language. "They are in English" in
  [FAST-MODE-FILE] meant the models in the file.

**Reason:** owner review at the hold after PROMPT-TEXT: the router names the fast lane without
saying what it is, shape.md sent the agent to fast.md only to judge whether to load fast.md, and
the entry text must not drift from the presets in code. · **Provenance:** [human] ·
**Affects:** FAST-ENTRY, FAST-MODE-FILE, LANE-SETTING, LANE-ENTRY-AND-CRITERIA
