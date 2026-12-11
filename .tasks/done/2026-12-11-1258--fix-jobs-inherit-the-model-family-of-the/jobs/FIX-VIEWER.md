---
id: FIX-VIEWER
covers: [FIX-PROVIDER-SETTINGS, VIEWER-FIX-OVERRIDE, VIEWER-ROUTING-SOURCE]
verify:
  - python3 tests/run.py test_viewer_server test_viewer_surfaces test_viewer_fixes test_graph_cards test_owner_ui_changes
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - README.md
  - skills/shape-and-execute/assets/viewer/**
  - skills/shape-and-execute/scripts/sae_lib/server.py
  - tests/test_graph_cards.py
  - tests/test_owner_ui_changes.py
  - tests/test_viewer_fixes.py
  - tests/test_viewer_server.py
  - tests/test_viewer_surfaces.py
---

# FIX-VIEWER

## Objective

Expose the task's Fix provider and the writer's fix rule through the viewer.

## Inputs

- The requirements in this job's `covers` and [FIX-OVERRIDES] in the spec.
- `jobs/FIX-ROUTING.result.md` for the backend contract.
- The Review provider and routing controls in `settings.js`, the job
  popover in `task-views.js`, and the CLI bridge in `server.py`.

## Scope

- Add Fix provider beside Review provider in Task, Project and Global
  Settings. Follow the existing scope-specific save and reset behavior.
- Add the fixes section to both a writer and its job review popover. Label it
  with the writer ID. Use the same writer rule for both entry points,
  including when the regular override is read-only for a completed writer.
- Display the effective fallback under Default. Keep the two selectors
  independent and derive available values from the chosen harness and model.
- Reuse the existing viewer actor for writes. Describe fix routing and
  the viewer controls briefly in `README.md`.
- Keep independent entries visible in the Next view when a fix has a routing
  error. Show the existing status bypass notice for pending cross-harness fixes.

## Boundaries

Consume the shared resolver and backend writer rule. Keep the existing
settings pages, save flow and ordinary job controls in use.

## Expected output

Working Settings and popover saves, backed by the CLI and covered by viewer
tests. The README describes inheritance and where to change it.

## Validation

Use the existing Node viewer harness and server tests to check saving at
all three settings scopes and resetting Project to Global. Cover a
harness-only rule, a single pin, two pins, changing harnesses, and clearing
back to the effective fallback from either entry point. Reload saved state
and verify the writer's and review's regular choices stay independent.
Exercise a real viewer job override and task table save and check their
sources in the CLI.
Check the viewer data for a ready fix with an incompatible pin and another
ready job, and confirm the existing status notice displays a cross-harness
fix before its first dispatch.
