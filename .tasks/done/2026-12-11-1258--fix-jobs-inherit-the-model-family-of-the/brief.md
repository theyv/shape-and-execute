# Brief: Fix routing and viewer attribution

## Why

Fixes can run on a different harness from the writer they repair. The owner
also needs the orchestrator to recognize a deliberate model or effort change
made in the viewer before a job runs.

## What

Fixes select a harness before resolving their model and effort. The owner can
control the selection through task defaults, writer rules and individual fix
overrides. The CLI shows where the selection came from and records it for each
attempt.

## How

- Use the existing routing resolver for CLI output, dispatch and viewer data.
  Read the precedence and save-time rules in [FIX-OVERRIDES] in the spec.
- Keep provider choice, model choice and effort choice traceable to their
  effective settings. Values may come from different settings.
- Follow the existing settings save paths and job override popover. Add a
  writer rule shared by the writer and its job reviews.

## Invariants

- Writer defaults come from the latest dispatch attempt. The fix's own
  routing context supplies any unpinned value.
- A per-dispatch harness choice affects that attempt. Recorded attempts
  retain the values and provenance from the time they were dispatched.
- A fix's invalid pair stays visible in its ready entry. Independent jobs
  remain visible. The bypass notice reflects pending cross-harness fix routes
  and historical bypass requests.
- Project and Global provider choices are defaults copied at task creation.
  The Task provider choice controls future dispatches in that task.

## Domain terms

- **Writer rule** means the harness and optional pins for every fix of one
  writer job.
- **Integration fix** means a fix that answers an integration review round.
- **Routing provenance** means the effective setting that supplied a value and
  the actor, when an edit supplied it.

## Constraints

Work on pending routing. Keep regular writer and reviewer routing, existing
configuration without this setting, and the current tier and free routing
modes working. Use the existing classifier for review targets and fix links.

## Validation

Use the repository smoke and full suite commands in `.tasks/repo/profile.md`.
Exercise saved edits through CLI and viewer entry points. Compare the ready
line, an applicable card, the dispatch output and the saved attempt.
