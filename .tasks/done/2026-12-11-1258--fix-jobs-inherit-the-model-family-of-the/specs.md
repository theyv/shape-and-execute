# Spec: Fix jobs inherit the model family of the job they fix

## Summary

Fix routing chooses a harness first. The selected harness's routing table then
chooses model and effort for the fix job. The owner can change the harness for
all fixes of one writer or for all fixes in the task. The orchestrator can see
when the viewer supplied a model or effort for a pending job.

## Requirements

### [FIX-HARNESS] Inherit the writer's harness

A fix of a writer job defaults to the harness on the writer's latest recorded
dispatch attempt. When the writer has no recorded dispatch, the fix defaults to
the orchestrator's harness. Re-evaluate the default at dispatch.

Acceptance:
- [ ] A writer dispatched on Codex by override gets a Codex fix by default in a Claude task.
- [ ] A writer dispatched on Claude gets a Claude fix by default in a Codex task.
- [ ] A writer first dispatched on Claude and resumed on Codex gets a Codex fix.
- [ ] A fix of a writer with no dispatch shows the orchestrator harness as its default.

### [FIX-PAIR] Route model and effort from the fix's own context

Apply the existing routing rules for the chosen harness and the fix job. Preserve
explicit model and effort overrides on the fix itself.

Acceptance:
- [ ] A mechanical Claude fix uses the model and effort in the mechanical cell,
  even when the writer used a different Claude model and effort.
- [ ] A harness-only override uses the new harness's table for both model and effort.

### [FIX-OVERRIDES] Allow job and task harness overrides

The owner can set a harness for all fixes of a writer job and for all fixes in
the task. The writer-specific rule takes priority over the task fix setting.
A writer-specific rule can also pin the model, effort, or both for its fixes.
When either value is left to routing, the chosen harness's table supplies it
for each fix. Explicit combinations must be valid for the chosen model.
If routing later produces an incompatible pair, show an actionable error
before dispatch.
An override for a single fix takes priority over both rules. A model or effort
override without an explicit harness belongs to the harness selected when the
override is saved. A per-dispatch harness flag takes priority. When it selects
a different harness, use that harness's table for model and effort.

Acceptance:
- [ ] A writer-specific rule covers pending and future fixes of that writer.
- [ ] A writer-specific model pin inherits effort from each fix's routing cell.
- [ ] A writer-specific effort pin inherits model from each fix's routing cell.
- [ ] The output identifies the writer rule and the incompatible model or effort
  when a pinned value and the table cannot be combined.
- [ ] With the task fix setting set to Codex, fixes use Codex while writer jobs keep
  their ordinary routing.
- [ ] A writer-specific Claude rule sends that writer's fixes to Claude in that task.
- [ ] Clearing the writer-specific rule restores the task fix setting or the
  inherited harness.
- [ ] A Sonnet override on a single fix retains Claude after a task rule sends
  other fixes to Codex.
- [ ] An effort-only override keeps the harness selected when it was saved.
- [ ] Dispatching the Claude fix with `--harness codex` uses the Codex table
  and leaves the saved override in place.

### [FIX-PROVIDER-SETTINGS] Choose a Fix provider in Settings

Add Fix provider beside Review provider in the Task, Project and Global tabs.
Offer Inherit job, Claude and Codex with the same segmented control used
for Review provider. Inherit job uses the normal fix harness defaults.
An explicit provider selects the harness and uses its routing table.
Project and Global set the defaults copied when a task is created.
Project settings take precedence over Global settings for new tasks.

Acceptance:
- [ ] The initial setting is Inherit job when no Fix provider is configured.
- [ ] A new task uses the Project Fix provider when one is set. Otherwise,
  it uses the Global default.
- [ ] Changing the Task setting applies to pending fixes at their next dispatch.
- [ ] Changing Project or Global defaults does not change existing tasks.

### [VIEWER-FIX-OVERRIDE] Edit all fixes of a writer in the job popover

Add a separate fixes section to the existing override popover for a writer
and for its job review. Both entry points edit the same writer rule and label
it with the writer's ID. Use the existing segmented control for Default, Claude
and Codex. Default clears the writer rule and shows the effective fallback
source. Claude or Codex reveals Model and Effort selectors side by side,
styled like the routing controls in Settings. Each selector initially shows
From routing table. Offer model and effort values from the chosen harness.
When a model is pinned, offer efforts supported by that model.

Acceptance:
- [ ] Choosing Codex alone routes fixes through the Codex table.
- [ ] Choosing Sonnet with effort from routing pins Sonnet and keeps the effort
  choice tied to the fix difficulty.
- [ ] Choosing Sonnet and Medium pins both values for that writer's fixes.
- [ ] Returning to Default clears the writer-specific harness, model and effort.
- [ ] The writer and its review keep their own routing after a change to the fix rule.

### [FIX-INTEGRATION] Route fixes of integration reviews from the orchestrator

A fix of an integration review uses the orchestrator's harness by default.
The task fix setting also applies to integration fixes.

Acceptance:
- [ ] With a Claude orchestrator and a Codex integration reviewer, a fix of that
  review uses Claude by default.
- [ ] Setting the task fix harness to Codex sends that integration fix to Codex.

### [FIX-TRACE] Show the routing choice

The ready-job list in `sae next` identifies the selected harness and its source.
A next-step card shows the same information for fixes that appear on it.
The dispatch record keeps the selected harness and its source, plus the actual
model and effort used for the run.

Acceptance:
- [ ] A ready fix shows its harness and source even when no next-step card is due.
- [ ] The ready list, applicable card and dispatch record identify inherited
  harnesses, task fix settings, writer-specific rules and explicit job overrides.

### [VIEWER-ROUTING-SOURCE] Attribute viewer changes before and at dispatch

When a pending job's effective model or effort comes from a viewer edit,
`sae next` and `sae dispatch` identify the viewer and the setting that supplied
the value. The dispatch record keeps that source with the values used.
This applies to individual job overrides and the task's routing settings,
for fixes and other jobs.

Acceptance:
- [ ] A pending job shown with Opus changes to Sonnet through a viewer job
  override. Its ready line, dispatch output and dispatch record identify the
  viewer override and Sonnet.
- [ ] A viewer edit to the task routing table that changes the selected model
  identifies the affected task routing setting as a viewer edit.
- [ ] If a later CLI edit supplies the selected value, it is attributed to the CLI.
- [ ] Clearing an override removes that override as the source for future
  dispatches. Completed dispatch records keep their original provenance.

## Scope

This task covers pending job routing. The related backlog item covers model or
effort changes within an active harness session.

## Decisions

### [DECISION-FIX-PAIR] Inherit the harness and route the pair

**Decision:** Inherit Claude or Codex. Apply the fix job's routing table for model and effort.

**Reason:** A mechanical fix can need a smaller model and lower effort than the writer job.

**Based on:** Owner clarification during shaping.

**Provenance:** [human]

### [DECISION-FIX-OVERRIDE-SCOPE] Apply a writer rule to all its fixes

**Decision:** A writer-specific rule sets the harness for every fix of that writer.

**Reason:** The owner can set the harness once across review rounds.

**Based on:** Owner choice during shaping.

**Provenance:** [human]

### [DECISION-INTEGRATION-DEFAULT] Use the orchestrator harness

**Decision:** A fix of an integration review defaults to the orchestrator's harness.

**Reason:** An integration review can cover several writer jobs. Its reviewer can
run on a different harness from the orchestrator.

**Based on:** Owner choice during shaping.

**Provenance:** [joint]

### [DECISION-WRITER-ATTEMPT] Inherit from the latest dispatch

**Decision:** Use the writer's latest recorded dispatch. Before its first dispatch,
use the orchestrator harness as the default.

**Reason:** A retry can change the writer harness. Routing can still be shown
before the writer first runs.

**Based on:** Owner choice after spec review.

**Provenance:** [human]

### [DECISION-FIX-EXPLICIT-OVERRIDE] Keep the harness of an individual fix override

**Decision:** A model or effort override for one fix keeps the harness selected
when the override was saved. It takes priority over writer and task fix rules.

**Reason:** A later rule for a group of fixes can coexist with a deliberate
exception for one fix.

**Based on:** Owner choice after spec review.

**Provenance:** [human]

### [DECISION-VIEWER-ROUTING-SOURCE] Show the viewer as the source

**Decision:** Surface manual viewer changes to pending job routing before dispatch
and preserve their source in the dispatch record.

**Reason:** The orchestrator can identify a deliberate model change from task
output.

**Based on:** Owner request after spec review.

**Provenance:** [human]

### [DECISION-FIX-VIEWER-CONTROLS] Reuse the viewer's routing controls

**Decision:** Use the existing segmented design for provider selection. Keep the
model and effort selectors optional and preselect the routing table in both.

**Reason:** The owner can switch all fixes to the other harness with one selection
and can pin model or effort when a particular writer needs it.

**Based on:** Owner feedback on the viewer design.

**Provenance:** [joint]

### [DECISION-FIX-PROVIDER-DEFAULTS] Follow Review provider settings

**Decision:** Project and Global provide defaults copied by new tasks. Task
settings control the current task.

**Reason:** The setting follows the same scope behavior as Review provider.

**Based on:** Owner request to add the provider at all three settings scopes and
the existing behavior of Review provider.

**Provenance:** [joint]
