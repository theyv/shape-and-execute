---
target: spec
verdict: changes-required
---

# Review: REVIEW-SPEC

## Findings

### 1. Which writer attempt supplies the inherited harness? — major
**Evidence:** `specs.md:11–18`. `progress.py:419–425,465–488` records a new harness on each dispatch or resume. `launch.py:133–164` supports resuming on the orchestrator's harness after a command fails. `planning.py:199–230` also allows adding a fix before the writer has an attempt.

**Breaks:** FIX-HARNESS. A Claude writer can fail and complete on Codex after fallback. Choosing its original route sends the fix back to the harness that failed. A fix added ahead of the writer also has no recorded harness to inherit yet.

**Expected:** Define the source for a writer with multiple attempts and the behavior while no attempt exists. **Actual:** The spec covers a writer dispatched once on either harness.

**Suggested fix:** Use the latest recorded dispatch attempt for a writer that has run. Check the fallback case where the retry changes harness. Define provisional routing before the writer has a dispatch, including what happens if a fix can start in that state.

### 2. What happens to a model-only fix override when its default harness changes? — major
**Evidence:** `specs.md:20–42`. `planning.py:351–361` allows an override with a model and no harness. `routing.py:177–204` applies the stored model to the natural harness unless a per-dispatch flag changes it, then validates the resulting pair.

**Breaks:** FIX-PAIR and FIX-OVERRIDES. An owner can set a Claude model override on a pending fix and then set the task's fix harness to Codex. Keeping the override on the newly selected harness can make both the ready listing and dispatch fail validation. Dropping it silently conflicts with preserving explicit overrides.

**Expected:** State which harness a model or effort override belongs to and how conflicts with a later harness change are resolved. **Actual:** The spec requires both an effective harness rule and preservation of explicit overrides without defining their interaction.

**Suggested fix:** Pin a model override to the harness against which it was set. Let a per-dispatch flag take priority and use the chosen harness's table when that flag switches harness. Give an individual fix override priority over the writer and task rules. Check this with a model-only override followed by a task harness change.

### 3. Where does a ready fix show its harness source? — minor
**Evidence:** `specs.md:54–61`. `control.py:35–58,162–171` excludes ordinary implementation jobs from next-step cards after execution starts. `planning.py:205–208` makes every fix an implementation job. `progress.py:333–349` already shows ready fixes in `sae next`.

**Breaks:** FIX-TRACE. Most fixes arise after the execution card. Adding the source only to card rows leaves the owner without the source before dispatch in the normal fix flow.

**Expected:** Decide whether ready fixes show their source in the ordinary `sae next` ready list, or whether ready fixes also trigger a next-step card. **Actual:** The spec requires a card to display the source without specifying when it exists for a fix.

**Suggested fix:** Require the ready-job line to show the chosen harness and its source for every ready fix. Show the same information on a card when a fix appears there under the existing card rules.

## Notes
