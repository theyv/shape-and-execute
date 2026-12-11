---
target: spec
verdict: changes-required
---

# Review: REVIEW-SPEC

## Findings

### 1. Bind a passing record to the inputs the commands actually checked — major

**Evidence:** `specs.md:36–49`, `specs.md:52–57`, `specs.md:177–180`, `skills/shape-and-execute/scripts/sae_lib/reviews.py:65–81`, `skills/shape-and-execute/scripts/sae_lib/reviews.py:285–302`, `skills/shape-and-execute/scripts/sae_lib/tasks.py:440–442`

**Breaks:** VERIFY-COMMAND and COLLECT-SKIP. A pass must show that the current verify commands passed on the commit being collected.

**Expected:** A run that sees HEAD or relevant worktree changes during verification cannot produce a reusable pass. If the job’s verify command list changes, collect runs the current list.

**Actual:** The spec does not say when to capture HEAD and cleanliness or require them to be checked after the run. A writer can merge while final validation is running, and a pass recorded against the ending HEAD could then be reused on the next dispatch even though the previous result was marked stale. A job file can also supply a different command list at collect while the job commit stays the same.

**Suggested fix:** Define which inputs a pass certifies. Require the run to start and end on the same clean commit, and require collect to match the exact ordered command list that ran.

### 2. A failed forced re-run can leave an older pass eligible — major

**Evidence:** `specs.md:52–73`, `specs.md:125–126`, `skills/shape-and-execute/scripts/sae_lib/reviews.py:558–576`, `skills/shape-and-execute/scripts/sae_lib/reviews.py:659–673`

**Breaks:** COLLECT-REVERIFY and the intent’s requirement to catch a failure on re-run.

**Expected:** Once collect observes a failure, a later collect cannot reuse a pass that predates that failure.

**Actual:** The spec defines the record as something `sae verify` writes. If `collect --reverify` fails below the retry limit, the job stays running and the same result remains available. A plain collect can then skip verification using the older pass and accept the job.

**Suggested fix:** Require any failed collect run to supersede or invalidate the prior pass. Check the sequence of worker pass, forced collect failure, and plain collect on the same commit.

### 3. Routine task records can disable the skip for final validation — major

**Evidence:** `specs.md:45–46`, `specs.md:52–64`, `skills/shape-and-execute/scripts/sae_lib/workspaces.py:42–48`, `skills/shape-and-execute/scripts/sae_lib/workspaces.py:65–71`, `skills/shape-and-execute/scripts/sae_lib/lifecycle.py:280–289`, `.tasks/.gitignore:1`

**Breaks:** COLLECT-SKIP and the intent’s goal of avoiding a second final suite run.

**Expected:** The normal task and result files written by `sae` and the worker leave a validation job eligible for the skip. Uncommitted project files still force a re-run.

**Actual:** Validation runs in the task checkout, which contains the live, uncommitted task folder. The result is written there after verification. A plain Git cleanliness check therefore makes the normal final validation path run its suite again.

**Also in:** Chain-layout writers share the task checkout. `skills/shape-and-execute/scripts/sae_lib/workspaces.py:42–48`

**Suggested fix:** Define cleanliness for verification so routine task records do not count as project changes. Exercise the skip in a real task checkout after writing the validation result.

### 4. A retry can start a second suite while the first is still running — major

**Evidence:** `specs.md:43–50`, `specs.md:75–83`, `specs.md:125–126`, `skills/shape-and-execute/scripts/sae_lib/progress.py:421–428`, `skills/shape-and-execute/scripts/sae_lib/progress.py:475–487`, `skills/shape-and-execute/scripts/sae_lib/reviews.py:659–673`

**Breaks:** WORKER-VERIFY-ONCE and the intent’s requirement to avoid overlapping full-suite runs.

**Expected:** Verification for the same job has one active run, and a superseded attempt cannot publish a result that takes precedence over its replacement.

**Actual:** Dispatch can resume a running job. With verification outside the task lock, a replacement worker can start the suite while the original run is still active. The spec leaves both runs free to publish, so completion order can determine which outcome collect trusts.

**Suggested fix:** Specify how `verify` and collect coordinate when a run is already active for the job, and which runs may publish after a re-dispatch. Keep unrelated task commands available.