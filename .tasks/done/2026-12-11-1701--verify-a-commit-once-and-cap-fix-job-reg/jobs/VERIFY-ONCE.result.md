---
status: done
summary: "Record job verification against its commit and reuse matching passes at collect."
validation: pass
changes: made
resolved: []
---

# Result: VERIFY-ONCE

## Validation evidence

- The updated CLI ran both declared checks through `sae verify` after commit
  `8bc802900405d638da6ff8032c6464d3d4da4784`. The record shows a pass with the same HEAD
  and a clean worktree at both ends.
- The focused tests cover command order and early failure, timeout and group cleanup,
  immediate retry after interruption or kill, concurrent commands on the task, the collect
  race, forced verification, skip events, no-git runs and retry accounting. They exercise
  each condition that prevents reuse and confirm ordinary `.tasks/` writes allow reuse.
- The worktree smoke test covers writer dispatch, resume, collection and final validation.
  The merge-conflict regression passed with a declared verify command run after the merge
  commit. Checked the shared role pointers, test rules and README against the spec.
- `git diff --check` passed. The integrated full suite belongs to FINAL-CHECK.

## Decisions taken

- [agent] Replace the previous record before starting commands so an interrupted run cannot
  leave an earlier pass eligible for reuse.
- [agent] Give the command supervisor a copy of the job lock. If the CLI dies, the supervisor
  detects EOF and kills the command group before releasing its copy.
