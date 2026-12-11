---
target: VERIFY-ONCE
verdict: changes-required
---

# Review: REVIEW-VERIFY-ONCE

## Findings

### 1. A verify command can pass after its unfinished work is killed — major

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/verify_process.py:15–37`, `skills/shape-and-execute/scripts/sae_lib/verification.py:92–111`

**Breaks:** VERIFY-COMMAND and COLLECT-SKIP. A premature pass can become the record that lets collect skip verification.

**Expected:** A verify command that still has a child holding its output open remains subject to the configured timeout.

**Actual:** The supervisor treats the shell’s exit as completion, kills the remaining group, and reports the shell’s exit code. In a read-only probe, `sleep 2 &` with a one-second timeout reported exit 0 in about 0.08 seconds. The previous runner timed out.

**Also in:** `skills/shape-and-execute/scripts/sae_lib/reviews.py:659–664` uses the same runner for collect.

**Suggested fix:** Track the shell exit and the end of captured output under the same deadline. Kill the group on timeout or interruption.

### 2. The kill regression waits for cleanup before trying again — major

**Evidence:** `tests/test_verify.py:173–195`, `skills/shape-and-execute/scripts/sae_lib/verification.py:76–85`

**Breaks:** VERIFY-COMMAND and the job’s immediate-retry validation. The test can pass even if killing the CLI releases the guard while the original command group is active.

**Expected:** The retry tests lock ownership after the CLI dies and before the supervisor finishes cleanup.

**Actual:** The test calls `communicate()` before retrying. The supervisor inherits the CLI’s captured stderr, so `communicate()` waits for the supervisor to close that pipe. Removing the supervisor’s inherited lock would still let this sequence pass.

**Suggested fix:** Wait for the CLI PID without draining its pipes. Use a controlled cleanup delay so the retry can reliably check that the guard still refuses it while the original group is active.

### 3. Failure records list commands that never ran — minor

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/verification.py:67–72,92–111`

**Breaks:** VERIFY-COMMAND. The spec defines the record’s ordered list as the commands that ran.

**Expected:** When a command fails, the record lists the commands attempted through that failure.

**Actual:** The record starts with the whole declared list and retains it after an early failure. A three-command job that fails on its first command records all three under `commands`.

**Suggested fix:** Have the runner return the attempted commands in order and store that list in the completed record.

## Notes

`git diff --check` passed. The CLI test suite was not rerun because its fixtures write files.