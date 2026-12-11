---
target: integration
verdict: changes-required
---

# Review: REVIEW-INTEGRATION

## Findings

### 1. The fast lane checks the job graph after the owner’s approval — major

**Evidence:** `references/modes/fast.md:96,112–125,139–141`, `scripts/sae_lib/graph.py:463–471`, `scripts/sae_lib/planning.py:221–227`.

**Breaks:** [FAST-MODE-FILE], [DECISION-ONE-STOP]. The owner should see the requirements and a checked job list at the one stop.

**Expected:** Check job coverage, dependencies and objectives before asking the owner to approve.

**Actual:** In `shaping`, the prescribed `sae check` checks only the spec. A valid spec and a job that covers the wrong requirement pass that check. The combined approval then refuses after the owner’s “ok.” If fixing the graph changes the job list, the prompt requires another approval.

**Suggested fix:** Expose the combined lint as a read-only check and run it before the summary. Keep the same checks in the approval command.

### 2. A review from the full flow can still block a fast-lane approval — major

**Evidence:** `scripts/sae_lib/planning.py:59–73,138–141,183–187`, `references/modes/fast.md:102–108,125–140`.

**Breaks:** [LANE-REVIEW-POINTS], [FAST-MODE-FILE]. Entering the fast lane sets review points to integration only, and the no-review path should proceed after the owner’s approval.

**Expected:** An unfinished review that the lane switch turns off has a defined path that preserves its record and allows approval.

**Actual:** If the full flow has already materialized `REVIEW-SPEC`, switching to `lane=fast` leaves that job in place. The settings card shows only `integration`, and `fast.md` skips spec review, but approval still refuses until the existing review is collected. A pending review can be removed manually. A failed review cannot be removed through `sae job remove`.

**Also in:** An existing `REVIEW-PLAN` can block plan approval when the owner switches in `planning`. See `scripts/sae_lib/planning.py:183–187,360–375`.

**Suggested fix:** Define how a lane switch retires unfinished gate reviews that it disables. Preserve completed reviews and attempt history, and make the approval and job-readiness rules honor that transition.

### 3. The optional plan review has no path for a finding that changes the spec — major

**Evidence:** `references/modes/fast.md:121–133`, `scripts/sae_lib/reviews.py:665–675`, `scripts/sae_lib/planning.py:178–198`.

**Breaks:** [FAST-MODE-FILE], [DECISION-ONE-STOP]. The optional review covers the spec and jobs together, and the owner approves the requirements that execution will follow.

**Expected:** If the orchestrator agrees with a finding that changes a requirement, return the proposed spec and job changes to the owner before starting.

**Actual:** The plan-review path tells the orchestrator to fix jobs for findings it agrees with and to consult the owner about disputed findings. For an agreed finding that changes required behavior, that path can leave the defect in the approved spec or put different behavior in the worker instructions. A collected `changes-required` verdict does not stop plan approval.

**Suggested fix:** Keep inline fixes for findings about the jobs. Route findings that change requirements through the existing revised-summary approval step.

## Notes

`git diff --check` passed. Read-only probes reproduced the lint mismatch and the review blocker after switching lanes. The full suite was not run because its fixtures write files.