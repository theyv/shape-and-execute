# Intent: Verify a commit once and cap fix-job regression tests

## Problem

[human, 2026-12-11] In a task in another project the last steps took close to an hour, and the owner asked why there
are so many tests and runs. Two causes are in sae itself.

1. **The same commit is verified more than once.** A worker runs its verify commands (often the
   full suite) and reports them as passed. Then `sae collect` runs the same verify commands
   again on the same commit. In that task the full suite (about 5,200 tests, 5.5 minutes alone,
   about 15 minutes under load) ran in FINAL-CHECK twice in parallel, then again at collect,
   and again after a re-dispatch. Every collect of a fix job re-ran its suite too. The
   repetition, not the size of the suite, cost most of the time and the owner's CPU.
2. **Fix jobs add one regression test per review finding.** MERGE-CODE went through six review
   rounds; each fix added new edge-case tests, most for old saved state that the project no
   longer needs to support. The suite grows with every fix round.
3. **This repository's own suite holds tests that add nothing.** [human, 2026-12-11] The owner
   asked to reduce the number of tests in this repository that add no value. Today `tests/`
   holds 507 tests in about 13,000 lines.

   The handoff reports 746 seconds for `python3 tests/run.py` on `main`, at a system load
   of about 115. The repo profile says "about 1 minute." Use a fresh passing run as the
   baseline for the trim.

## Goal

A commit is verified once, and fix jobs add as few tests as the fix needs.

### Success means
- When the worker's result records that the verify commands passed on commit X, and the job
  branch is still at X, `sae collect` does not run the same commands again. It runs them when
  the branch moved, when the result does not record a pass, or when the user asks.
- A fix job adds at most one test, or one case in an existing parametrized test, per class of
  defect it fixes; not one per finding or per edge case. The worker role (which fix jobs read)
  say so, and it respects the project's own test rules (for example an AGENTS.md rule).
- A validation worker does not run two full suites at the same time.
- This repository's suite (`tests/`) is smaller: tests that add no value are removed or merged.
  The full suite passes before and after the trim.

## Constraints
- A job that a worker reports as passed but that fails on re-run must still be caught somewhere:
  the cheap path needs a reliable record of the commit the worker verified.
- The owner's word that a review finding is beyond Project Stakes still drops the test with it.

## Decisions so far
- [human, 2026-12-11] The worker runs `sae verify <task> <JOB>`. `sae` runs the job's verify
  commands once, in order, and records the commit and the outcome. `sae collect` skips the re-run
  when the job branch is still at that commit and the worktree is clean.
- [human, 2026-12-11] No fixed number cap on new tests: a large task can need many. The goal is
  that workers add tests with judgement. A worker adds a test only when it protects behavior from
  the spec or a defect that hits normal use under the Project Stakes; one per defect class, best
  as a new case in an existing test; none for a finding graded beyond Project Stakes. This applies
  to every worker, fix jobs included.
- [human, 2026-12-11] A reviewer's suggested fix does not ask for a new test, unless the missing
  test is itself the defect.
- [joint, 2026-12-11] No new reviewer rule for review rounds. In the task that started this, each
  of six rounds had one major finding with `Also in` filled; each fix created the next variant,
  mostly about old saved state. The Project Stakes grade and the recurring-finding cause fix
  already cover this.
- [human, 2026-12-11] Trimming this repository's suite: the agent chooses the criteria and does it
  without a hold. That job runs on Codex `gpt-6.2-sol` at medium effort (the owner first named
  Sonnet, then moved every job to Codex). It first deletes the two tests that fail on `main`
  because they read real records in `.tasks/done`. The owner's view: many tests were added for extreme
  edge cases that never happen, and the suite takes far too long for an application this small.
- [joint, 2026-12-11] After the spec review: a pass counts only when HEAD was the same at the
  start and end of the run, equals HEAD now, and the command list is unchanged; every verify run
  writes a record and only the latest counts; `.tasks/` changes never make a worktree unclean;
  a per-job guard refuses a second concurrent `sae verify`. The owner asked for the simplest
  correct version.
- [human, 2026-12-11] Every agent job of this task runs on Codex: planning, execution, fixes and
  reviews. The orchestrator stays in Claude Code.

## Related tasks

Seen in a task in another project. That project now limits new tests in its root AGENTS.md, and
its backlog has an item to trim its existing suite.
