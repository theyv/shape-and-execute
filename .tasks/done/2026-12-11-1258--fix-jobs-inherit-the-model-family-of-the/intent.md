# Intent: Fix jobs inherit the model family of the job they fix

## Problem

A fix can run on a different harness from the job it fixes. This happened when a writer
ran on Codex through a job override and its fix went to Claude. The owner had to stop
the fix and change its routing.

[human] When the owner changes a job's model in the viewer before dispatch, the
orchestrator can mistake the new choice for a routing error.

## Goal

[human] A fix of a writer job uses the harness that ran the writer by default. The fix
uses its own difficulty and the chosen harness's routing table for model and effort.
It takes the harness from the writer's latest recorded dispatch. Until the writer
is dispatched, the default is the orchestrator's harness.
For example, the table can send a mechanical fix to Sonnet after Opus ran the writer.

[human] The owner can change the harness for all fixes of one writer or for every fix in the task.
A task can send all its fixes to Codex even when its writers ran on Claude.
The Codex table supplies the model and effort by default.

[human] Add Fix provider beside Review provider in Task, Project and Global
settings. Use the same three-position control in the job override popover
for the writer's fixes. When Claude or Codex is selected in the popover,
show model and effort controls styled like the routing settings. Both
default to the routing table. The owner can pin either value.

[joint] A model or effort override for one fix keeps the harness it was set on.
That fix keeps its explicit choice when a broader rule changes.

[human] Show when the model selected for a pending job comes from a manual edit
in the viewer. Keep that source with the dispatch record.

[human] A fix of an integration review uses the orchestrator's harness by default.

[joint] Show the harness and its source for every ready fix in `sae next`, including
on next-step cards when they list a fix.

## Affected users and systems

Fix job routing, job overrides, task settings, the viewer, next-step cards, and dispatch records.

## Related tasks
- [Model changes for a running or finished job](2026-10-12-2206--change-the-model-or-effort-of-a-finished.md):
  changing a running job or a job that waits for review. In the same task
  the owner asked to move a running job from high to xhigh; the orchestrator had to stop it,
  park it and set a task routing cell, because `sae job override` refuses a running or parked
  job.
