---
target: plan
verdict: changes-required
---

# Review: REVIEW-PLAN

## Findings

### 1. The fast-lane handoff skips execution setup — major

**Evidence:** `jobs/PROMPT-TEXT.md:35–50`, `references/modes/execute.md:8–25`, `jobs/FINAL-VALIDATION.md:24–29`

**Breaks:** [DECISION-FAST-FILE], [FAST-MODE-FILE]. The fast lane skips the second approval and preserves the rest of the execution flow.

**Expected:** Before the first dispatch, the orchestrator loads the interaction rules and handles the existing start checks. The summary approval covers the start card. **Actual:** The job directs `fast.md` to jump straight to the execution Loop. The skipped section loads the decision and hard-stop rules, handles repositories without Git, and tells the orchestrator to report uncommitted changes. The sandbox checks can pass without exercising any of these steps.

**Suggested fix:** Give `PROMPT-TEXT` explicit ownership of the start steps the fast lane needs. Preserve the existing Git and interaction guidance by reference, and verify that the no-review path reaches the first dispatch on the summary approval alone.

### 2. A review enabled by the owner can strand the one-stop flow — major

**Evidence:** `specs.md:67–79, 94–106`, `jobs/PROMPT-TEXT.md:43–48`, `jobs/FINAL-VALIDATION.md:24–29`, `scripts/sae_lib/planning.py:113–122`

**Breaks:** [LANE-REVIEW-POINTS], [FAST-MODE-FILE]. The owner can explicitly enable a spec review while keeping the task in the fast lane.

**Expected:** The one stop honors the current review settings and explains how to proceed when a review is already due. **Actual:** Both planned paths go straight to an approval command. With `review=spec,integration`, either command refuses until `REVIEW-SPEC` is collected. The CLI job tests that the review becomes due, but neither end-to-end case covers how the orchestrator gets past it.

**Suggested fix:** Have `fast.md` check the current review settings before applying the default one-stop branches. Validate a task with an explicitly enabled spec review through dispatch, collection, approval, and start.

### 3. The combined approval test can pass without testing plan lint — major

**Evidence:** `specs.md:81–92`, `jobs/LANE-CLI.md:48–61`, `scripts/sae_lib/planning.py:103–136`, `scripts/sae_lib/graph.py:346–393, 451–456`

**Breaks:** [APPROVE-BOTH]. Combined approval must run the same checks as both single approvals and leave both gates unrecorded on failure.

**Expected:** A valid spec paired with a nonempty but invalid plan is refused, with the phase still `shaping` and neither approval recorded. **Actual:** The specified failure example has no jobs. An implementation could pass that test with a job-count guard while still skipping plan lint. The existing shared check runs spec lint in `shaping`, so it would miss an invalid job or an uncovered requirement in that phase.

**Suggested fix:** Specify a shared plan-phase validation path for both forms of approval. Add a regression case with a valid spec and a nonempty invalid plan, and assert that neither the approvals nor the approval events were written.

### 4. The missing-stakes question may stay in CLI output — minor

**Evidence:** `jobs/STAKES-MISSING-LINE.md`, `jobs/PROMPT-TEXT.md:43–50`, `references/modes/shape.md:24–30`

**Breaks:** [STAKES-MISSING-LINE] and the intent to tell owners of existing repositories about the new line.

**Expected:** During ordinary intake, the orchestrator relays a missing-line question even when the profile already has Project Stakes. **Actual:** The status job prints the question, but the full-flow intake prompt only relays it when stakes are unset. A five-line profile can pass the CLI test while its owner never hears the question.

**Suggested fix:** Give `PROMPT-TEXT` a small edit to the existing intake instruction so it relays either question printed by `sae status`. Check the five-line profile through ordinary full-flow intake.

## Notes

None.