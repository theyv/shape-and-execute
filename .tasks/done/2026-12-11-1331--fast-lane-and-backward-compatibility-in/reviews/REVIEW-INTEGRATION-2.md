---
target: integration
verdict: changes-required
---

# Review: REVIEW-INTEGRATION-2

## Findings

### 1. The pre-approval check still passes an empty fast-lane plan — major

**Evidence:** `skills/shape-and-execute/references/modes/fast.md:90–101,139–145`, `skills/shape-and-execute/scripts/sae_lib/planning.py:196–209,239–252`, `skills/shape-and-execute/scripts/sae_lib/graph.py:388–393,463–471`.

**Breaks:** [FAST-MODE-FILE], [DECISION-ONE-STOP]. The owner should see a checked job list before approving it.

**Expected:** The check before the summary catches missing job coverage, including when the sole proposed job was removed during a revision.

**Actual:** With zero planned jobs in `shaping`, `sae check` falls back to spec-only lint and reports success. The combined approval then rejects the same graph for uncovered requirements. Adding a job changes the summary and requires another approval.

**Suggested fix:** Give the fast-lane checkpoint an explicit read-only plan check that runs even with zero jobs. Keep the spec-only check available while drafting.

### 2. A dispatched review can still block approval after its review point is turned off — major

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/planning.py:76–88,156–159,201–205,381–386`, `skills/shape-and-execute/references/modes/fast.md:52–58`, `skills/shape-and-execute/scripts/sae_lib/reviews.py:540–556`, `tests/test_fast_lane.py:208–214`.

**Breaks:** [LANE-REVIEW-POINTS], [FAST-MODE-FILE]. Entering the fast lane should leave a path to approval when the owner has turned off the gate review.

**Expected:** Preserve the review and its attempts while allowing the owner to proceed if the disabled review cannot be collected.

**Actual:** The switch handles undispatched reviews. If a dispatched `REVIEW-SPEC` exits without a result, it stays `running` and collection refuses. Approval still requires it to finish even though its review point is off. The regression test explicitly expects that block.

**Also in:** `REVIEW-PLAN` when switching lanes in `planning`. The same retirement and approval rules apply.

**Suggested fix:** Add a way to retire an uncollectable gate review whose point is off. Preserve its attempt history and make approval and job readiness honor the retirement.

## Notes

The optional plan-review path now requires a revised summary and fresh owner approval when a finding changes a requirement. Read-only probes confirmed both remaining findings, and `git diff --check` passed. The test suite was not rerun because its fixtures write files.