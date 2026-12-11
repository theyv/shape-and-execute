---
status: done
summary: Verify waits for captured output to close and records only attempted commands.
validation: pass
changes: made
resolved: []
---

# Result: VERIFY-ONCE-FIX-1

## Validation evidence

- Finding 1. The shared runner waits for the shell to exit and both output pipes to close
  under one deadline. The `sleep 2 &` probe with a 1 s timeout exited 124. The CLI
  regression checks the timeout in both standalone verify and collect. A child that
  completed within the deadline returned its stdout and stderr.
- Finding 2. The regression pauses cleanup and waits for the CLI PID to exit. The retry
  is refused while the original command group is still alive. Temporarily removing the
  supervisor's inherited lock made both SIGKILL cases fail. Restoring it made them pass.
- Finding 3. Both paths record the attempted commands in order, through the failed command.
  The existing failure test now checks the recorded list in standalone verify and collect.
- `sae verify` ran `python3 tests/run.py test_verify` and the worktree smoke test.
  Both passed at `60df342c5b2f70e5fa646588c38001f63dca4678` with a clean worktree
  before and after. `git diff --check` passed. FINAL-CHECK owns the full suite.

## Decisions taken

- [agent] Kept the supervisor as the lock owner during cleanup. Command-side lock
  inheritance alone provides no process to stop the group when the CLI dies.
