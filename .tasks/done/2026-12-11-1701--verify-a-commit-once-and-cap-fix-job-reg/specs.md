# Spec: Verify a commit once and cap fix-job regression tests

## Summary

A job's verify commands run once per commit. The worker runs them through a new command,
`sae verify`, which records the commit and the outcome; `sae collect` trusts that record when the
job branch has not moved. Workers add a test only when it protects behavior from the spec or a
defect that hits normal use, one per defect class. Reviewers stop asking for a test per finding.
This repository's own suite is trimmed of tests that add no value.

## Domain language

**Verify record** — what `sae` stores for a job after each verify run (by `sae verify` or by
`sae collect`): HEAD at the start and at the end of the run, whether the worktree was clean, the
ordered list of commands that ran, the outcome, and the time. Only `sae` writes it. Only the
latest record of a job counts.
_Avoid:_ verified commit (in the result file), worker claim

**Clean worktree** — no uncommitted changes outside `.tasks/`. Files under `.tasks/` are task
records that `sae` and workers write during a run; they never make a worktree unclean.

**Defect class** — the rule that a defect breaks. Several findings or places that break the same
rule are one class.

## Scope

### In scope
- `sae verify` and the verify record; the skip in `sae collect`; a forced re-run.
- Worker and reviewer role text about verify and about tests.
- Trimming `tests/` of this repository.

### Out of scope
- A reviewer rule to group findings by defect class or to search the whole area per round. The
  existing `Also in` field, the Project Stakes grade and the recurring-finding cause fix cover it
  (DECISION-NO-REVIEWER-GROUPING). Rejected, no backlog item.
- A fixed number cap on new tests (DECISION-NO-HARD-CAP).
- Trimming the suites of other projects.

## Requirements

### [VERIFY-COMMAND] `sae verify` runs a job's verify commands once and records the outcome
`sae verify <task> <JOB>` runs the job's verify commands in the job's workdir, one after the
other, each once, with the configured verify timeout. It stops at the first failure. It records a
verify record for the job and prints the outcome; on a failure it prints the failed command, its
exit code and the log path, and exits with a non-zero code. A job without verify commands gets a
short message and exit 0.

Acceptance:
- [ ] Two commands run in order, each once; no command runs in parallel with another.
- [ ] The record holds HEAD of the job's workdir at the start and at the end of the run, whether
      the worktree was clean, the ordered command list, and the outcome. It is written through
      `sae`, never by the worker.
- [ ] A second `sae verify` for the same job while one runs refuses at once and says a run is
      active. The guard ends when the first process ends, also when it is killed. Other `sae`
      commands, and `sae verify` for other jobs, are not blocked.
- [ ] A failure writes `jobs/<JOB>.verify.log` as collect does today and exits non-zero.
- [ ] The command does not hold the task lock while the verify commands run; other `sae`
      commands on the task work during a long run.
- [ ] A failure of `sae verify` does not count toward the verify-failure limit of `sae collect`.

### [COLLECT-SKIP] `sae collect` does not re-run verify on a recorded passing commit
When a done writer or validation job is collected and its latest verify record is a pass with
HEAD the same at the start and the end of the run and equal to HEAD now, a clean worktree then and
now, and the same ordered command list as the job has now, collect does not run the verify
commands. It prints one line saying verify passed at that commit and was not re-run. In every
other case collect runs them as today, and writes a verify record for that run.

Acceptance:
- [ ] A pass record at HEAD with a clean worktree: no command runs; the output names the commit.
- [ ] A new commit after the record: the commands run.
- [ ] Uncommitted changes outside `.tasks/`: the commands run.
- [ ] Uncommitted changes only under `.tasks/` (the normal final-validation case in the task
      checkout): the skip still applies.
- [ ] HEAD moved during the recorded run (start and end differ): the commands run.
- [ ] The job's verify command list changed since the record: the commands run.
- [ ] The latest record is a failure: the commands run.
- [ ] No record (the worker did not use `sae verify`): the commands run, as today.
- [ ] The skip is visible in the events, so a later reader sees which commit was verified and by
      which command.

### [COLLECT-REVERIFY] The user can force the re-run
`sae collect <task> <JOB> --reverify` runs the verify commands even when a matching pass record
exists.

Acceptance:
- [ ] With `--reverify` the commands run despite a matching pass record.
- [ ] A failed collect run (forced or not) is the latest record, so a later plain collect on the
      same commit runs the commands again.

### [WORKER-VERIFY-ONCE] Workers verify through `sae verify`
The worker role says: run the job's verify commands only through `sae verify`, as the last check
before reporting `done`; do not run them again by hand; never run two full-suite runs at the
same time. A validation job's worker follows the same rule.

Acceptance:
- [ ] `references/roles/worker.md` says this in a few lines; the old line "sae re-runs your
      verify commands" is replaced.
- [ ] The dispatch prompt of a writer or validation job names the exact `sae verify` command.

### [TEST-JUDGEMENT] Workers add tests with judgement
The worker role says: add a test only when it protects behavior from the spec or a defect that
can hit a user in normal use, as the Project Stakes define it. One test per defect class, best as
a new case in an existing test. A finding graded `[beyond Project Stakes]` gets no test. The
project's own test rules (AGENTS.md, CLAUDE.md) win. It applies to every worker, fix jobs
included.

Acceptance:
- [ ] `references/roles/worker.md` holds the rule in a few lines.
- [ ] Fix jobs read it through the same role file; no separate fix-job text repeats it.

### [REVIEWER-NO-TEST-DEMAND] Reviewers do not ask for a test per finding
The reviewer role says: a `Suggested fix` does not ask for a new test, unless the missing test is
itself the defect (important behavior that nothing protects).

Acceptance:
- [ ] `references/roles/reviewer.md` holds the rule in one or two lines.

### [SUITE-TRIM] This repository's suite drops tests that add no value
Tests in `tests/` that add no value are removed or merged into existing tests. Examples: extreme
edge cases that cannot happen in normal use, backward compatibility for old configs or task
records (Project Stakes: do not build it), duplicates of another test, several tests that check
one behavior where one parametrized test would do. The worker chooses the criteria and applies
them; no hold.

Acceptance:
- [ ] The two tests that fail on `main` because they read real records in `.tasks/done`
      (`test_graph_cards` "every finished task renders…" and `test_header_overview` "old tasks
      render their phase rows…") are deleted first. The job's `resolves` names the finding
      `.tasks/findings/2026-12-11-1723--viewer-tests-fail-on-an-abandoned-task-r.md`.
- [ ] Then the worker runs the full suite and confirms it passes before other changes.
- [ ] The full suite passes after the trim.
- [ ] The smoke test in the repo profile still exists and passes.
- [ ] Every `sae` command keeps at least one test of its main path.
- [ ] Only files under `tests/` change (and the timing line in the repo profile).
- [ ] The result reports the test count and the suite time before and after, measured the same
      way, and the criteria used.
- [ ] The repo profile's full-suite time matches the new measurement.

## Rules and edge cases

### [EDGE-NO-GIT] A task without git
Without git there is no commit to record; `sae verify` still runs the commands, and collect always
re-runs them.

### [EDGE-RESUMED-WORKER] A resumed worker
A worker resumed after a failed collect runs `sae verify` again; only the latest record counts.
If the old worker's run still holds the job's guard, the new `sae verify` refuses until it ends.

## Technical contract

### Technical constraints
- `sae` stays Python 3.9+, standard library only.
- Prompt-text changes (`references/roles/worker.md`, `references/roles/reviewer.md`, and any
  dispatch-prompt text) are made by one job with a hold after it (AGENTS.md).
- `README.md` is updated if it lists the worker's commands or the collect flow (repo profile,
  "Docs in sync").

## Decisions

### [DECISION-SAE-RECORDS-VERIFY] `sae` records the verified commit, not the worker
**Decision:** The worker runs `sae verify`; `sae` runs the commands and stores the verify record.
Collect trusts only that record.
**Reason:** A worker's own claim in the result file is not a reliable record. The intent requires
that a job reported as passed but failing on re-run is still caught. This keeps a single source
of truth for "verified at commit X".
**Based on:** user decision (round 1, Q1 B)
**Provenance:** [human]

### [DECISION-NO-HARD-CAP] No number cap on new tests
**Decision:** No fixed limit. Workers add tests by the rule in TEST-JUDGEMENT.
**Reason:** A large task can need many tests; the goal is judgement. The owner was not sure a
hard cap fits.
**Based on:** user decision
**Provenance:** [human]

### [DECISION-RULE-FOR-ALL-WORKERS] The test rule applies to every worker
**Decision:** TEST-JUDGEMENT is in the worker role, not only in fix-job text.
**Reason:** Otherwise ordinary jobs grow the trimmed suite again. Fix jobs read the same role.
**Based on:** user decision (round 2, Q2c A)
**Provenance:** [human]

### [DECISION-NO-REVIEWER-GROUPING] No new reviewer rule for review rounds
**Decision:** No change to how reviewers search or group findings.
**Reason:** In the task that started this, each of six review rounds had one major finding with
`Also in` filled: the reviewer searched. Each fix created the next variant, mostly about old saved
state. The Project Stakes grade (`[beyond Project Stakes]`) and the recurring-finding cause fix
already address that.
**Based on:** that task's review files; existing architecture
**Provenance:** [joint]

### [DECISION-TRIM-MODEL] The suite trim runs on Codex `gpt-6.2-sol` at medium effort, without a hold
**Decision:** The SUITE-TRIM job runs on Codex, model `gpt-6.2-sol`, effort medium (a job
override), and has no hold after it. It first deletes the two tests that fail on `main`.
**Reason:** The owner leaves the criteria to the agent: "many tests were added for extreme edge
cases that never happen, and the suite takes far too long for an application this small." The
owner first named Sonnet, then moved every job of this task to Codex. Judging which test adds no
value needs judgement, so the normal-difficulty routing, not the cheapest. The two failing tests
depend on live task records, the kind of test this job removes.
**Based on:** user decision
**Provenance:** [human]

### [DECISION-ALL-ON-CODEX] Every agent job runs on Codex
**Decision:** Planner, workers, fixes and reviews of this task run on Codex. The orchestrator
stays in Claude Code.
**Based on:** user decision
**Provenance:** [human]

### [DECISION-VERIFY-RECORD-BINDING] A pass counts only for the exact inputs it checked
**Decision:** The record holds HEAD at start and end and the ordered command list; collect skips
only when both match now. Every verify run, also in collect, writes a record, and only the latest
counts. `.tasks/` changes never make a worktree unclean. A per-job guard refuses a second
concurrent `sae verify` for the same job.
**Reason:** REVIEW-SPEC findings 1 to 4. "Only the latest record counts" is one rule that covers a
failed forced re-run and a resumed worker; a guard per job is simpler than attempt numbers. The
`.tasks/` exception is needed because final validation runs in the task checkout, where task
records are always uncommitted. The owner asked for the simplest version that is correct, without
overkill.
**Based on:** reviews/REVIEW-SPEC.md; user decision (Q1); owner delegated Q2 to Q4
**Provenance:** [joint]

### [DECISION-SAE-VERIFY-OUTSIDE-LOCK] `sae verify` does not hold the task lock while it runs
**Decision:** The verify commands run outside the task lock; only writing the record takes it.
**Reason:** A full suite can take minutes; holding the lock would block other jobs' `sae`
commands.
**Based on:** existing architecture
**Provenance:** [agent]

## Amendments

### [AMEND-SUITE-SPEED] The suite trim also targets run time
**Change:** New requirement SUITE-SPEED. After SUITE-TRIM, the slowest tests are shortened, merged
or removed so that the full suite runs clearly faster. Each scenario test builds only the state
its assertion needs (for example a prepared task state instead of driving the whole flow through
the CLI), or merges with another scenario that already builds that state. A scenario that only
repeats what a faster test already proves is removed. The same guards as SUITE-TRIM hold: the
suite passes, the smoke test stays, every `sae` command keeps a main-path test, only `tests/` and
the timing line in the repo profile change. The result reports the 30 slowest tests and the
suite time before and after, measured the same way (`python3 tests/run.py --durations 30`).
**Reason:** SUITE-TRIM removed 54 of 571 tests, but the suite time did not drop (about 456 s
after the trim, under load). Thirty scenario tests take 25 to 74 s each; they drive whole
task flows with git worktrees. The owner's main complaint was the time: the suite "takes far too
long for an application this small".
**Provenance:** [agent] (full-auto; the owner delegated the trim criteria)
