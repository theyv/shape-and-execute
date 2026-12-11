---
status: done
summary: Collect checks the expected branch tip, and finish keeps verify logs local.
validation: pass
changes: made
resolved: []
---

# Result: INTEGRATION-FIX-1

- Finding 1. Collect requires the expected branch and checks its tip before reusing a pass. A detached checkout gets a `git switch` command. The regression verifies the newer tip after the branch is restored and confirms that tip is merged.
- Finding 2. Finish excludes standalone and fallback verify logs from the task-record commit. The regression checks that both logs retain their original bytes on disk and that both verify records are committed.

## Validation evidence

- `sae verify` passed on clean commit `30fef7e`. It ran all six verify tests and the worktrees smoke test.
- All 25 adjacent record-privacy and worktree-cleanup tests passed. `git diff --check` passed.

## Decisions taken

- [agent] Ignore retained logs under finished task records so Git reports a clean checkout after finish. The smoke test caught the untracked logs before the ignore rule was added.

## Risks

- Use the task-branch CLI to finish this run. An earlier CLI can stage the retained log from a failed validation attempt.

## Findings filed

- `.tasks/findings/2026-12-11-1845--clarify-exit-5-for-standalone-verify-in.md`
