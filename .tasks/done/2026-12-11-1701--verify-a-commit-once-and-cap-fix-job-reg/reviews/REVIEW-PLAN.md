---
target: plan
verdict: changes-required
---

# Review: REVIEW-PLAN

## Findings

### 1. Killing the verifier can leave the suite running — major

**Evidence:** `jobs/VERIFY-ONCE.md:56–58`, `skills/shape-and-execute/scripts/sae_lib/reviews.py:65–81`

**Breaks:** VERIFY-COMMAND and WORKER-VERIFY-ONCE. A resumed worker must be able to retry without starting a second suite alongside the first.

**Expected:** Interrupting verification stops the running command or keeps the job guarded until that command exits.

**Actual:** The plan checks that killing the verifier releases its guard. The existing runner launches a separate shell process. Killing the Python process can release its lock while the shell and suite continue, so an immediate retry can launch another suite.

**Suggested fix:** Specify how verification handles its child processes on interruption. Validate that an immediate retry after interruption cannot overlap the first command.

### 2. Merge-conflict workers miss the shared verification and test rules — major

**Evidence:** `jobs/VERIFY-ONCE.md:7–13,30–35`, `skills/shape-and-execute/scripts/sae_lib/prompts.py:310–313`, `skills/shape-and-execute/references/roles/integration-worker.md:6–12`

**Breaks:** WORKER-VERIFY-ONCE and TEST-JUDGEMENT. Both apply to writers, including workers that resolve merge conflicts.

**Expected:** Merge-conflict workers follow the shared test rule and run any declared verify commands through `sae verify` after committing.

**Actual:** Dispatch sends these workers to `integration-worker.md`. That protocol directs them to run validation before committing and never references the shared worker rules. VERIFY-ONCE leaves that file outside its scope.

**Suggested fix:** Have the integration-worker protocol refer to the shared verification and test rules. Include the edit in VERIFY-ONCE and its existing owner hold.

### 3. FINAL-CHECK asks for metrics its verify command may discard — minor

**Evidence:** `jobs/FINAL-CHECK.md:20–28`, `specs.md:41–46`, `skills/shape-and-execute/scripts/sae_lib/reviews.py:65–81`, `tests/run.py:106–109`

**Breaks:** The plan’s single-run final validation. The job must be able to produce its stated evidence from that run.

**Expected:** The final result can be written from one suite run through the shipping CLI.

**Actual:** FINAL-CHECK requires a test count and elapsed time. The existing runner captures successful output and discards it. VERIFY-COMMAND requires an outcome but does not require successful command output, so a conforming implementation can leave the worker without the requested metrics.

**Suggested fix:** Require FINAL-CHECK to record the checked HEAD and outcome. Keep the count and timing comparison in SUITE-TRIM.

### 4. The trim’s documented model override uses an unconfigured name — minor

**Evidence:** `plan.md:34–36`, task state under `task.overrides.SUITE-TRIM`, `skills/shape-and-execute/scripts/sae_lib/config.py:191–209`

**Breaks:** DECISION-TRIM-MODEL. The plan-gate command must select the configured Codex entry at medium effort.

**Expected:** The gate verifies or applies the override using the configured entry `sol`, which resolves to the requested model.

**Actual:** The saved override already uses `sol`. The plan tells the orchestrator to apply `--model gpt-6.2-sol`, which the local model list rejects because overrides match configured entry names exactly.

**Suggested fix:** Correct the command to `--model sol` and have the gate confirm the existing override when it already matches.