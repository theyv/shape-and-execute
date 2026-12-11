---
id: FIX-ROUTING
covers: [FIX-HARNESS, FIX-PAIR, FIX-OVERRIDES, FIX-PROVIDER-SETTINGS, FIX-INTEGRATION, FIX-TRACE, VIEWER-ROUTING-SOURCE]
verify:
  - python3 tests/run.py test_routing test_integration_fixes test_writer_launch test_control test_model_config
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - skills/shape-and-execute/scripts/sae_lib/common.py
  - skills/shape-and-execute/scripts/sae_lib/config.py
  - skills/shape-and-execute/scripts/sae_lib/control.py
  - skills/shape-and-execute/scripts/sae_lib/launch.py
  - skills/shape-and-execute/scripts/sae_lib/planning.py
  - skills/shape-and-execute/scripts/sae_lib/progress.py
  - skills/shape-and-execute/scripts/sae_lib/routing.py
  - skills/shape-and-execute/scripts/sae_lib/setup_mode.py
  - skills/shape-and-execute/scripts/sae_lib/tasks.py
  - tests/test_control.py
  - tests/test_integration_fixes.py
  - tests/test_model_config.py
  - tests/test_routing.py
  - tests/test_writer_launch.py
---

# FIX-ROUTING

## Objective

Deliver fix routing and provenance through the existing CLI and task records.

## Inputs

- The requirements in this job's `covers` and the brief's How and Invariants sections.
- `routing.py` for current resolution, `planning.py` for task and job writes,
  and `config.py` and `setup_mode.py` for default settings.
- `progress.py`, `control.py` and `launch.py` for ready lines, cards, launch
  checks and attempt records.

## Scope

- Resolve the latest writer attempt, the no-attempt and integration defaults,
  and fix provider and override precedence in the shared routing path.
- Add a write path for a writer's fix rule. The writer and its reviews must
  be able to edit that rule after the writer has run. Validate explicit pins
  when saving and validate the effective pair for each fix before dispatch.
- Copy provider defaults once at task creation. Keep task routing table
  inheritance and review provider behavior working.
- Record the effective source for each value supplied by task routing or an
  override. Use the existing viewer actor marker. Attribute fields according
  to the setting and actor that supplied the value, including mixed
  model and effort sources. Keep older attempt records intact.
- Expose the fix harness source and viewer-selected values in ready lines,
  applicable cards and dispatch output. Report an incompatible fix pair on
  the affected entry in text and structured ready output. Include its
  selected harness, source, writer rule and incompatible value. Other ready
  jobs stay visible. Keep dispatch validation strict.
- Add pending fix routes to the existing status bypass notice. Use the same
  harness decision as dispatch and retain historical bypass entries.

## Boundaries

Keep the viewer adapter and assets for `FIX-VIEWER`. A flag for one dispatch
uses its harness's table when it switches away from the natural fix route.
It leaves saved choices available for later dispatches. Apply the existing
guard on edits to a job's own running or completed attempt.

## Expected output

The implementation and focused regressions. Record the writer-rule write
and read contract, default setting key and routing provenance fields in
the job result for `FIX-VIEWER`.

## Validation

Use sandbox tasks to cover writer retries in both harness directions, no
dispatch, an integration fix, and a mechanical fix's own cell. Cover each
layer of precedence, independent pins with valid and invalid table pairs,
the save-time harness for an effort-only override, and one-off dispatch
flags. Check project versus global defaults for newly created tasks and an
unchanged existing task. Exercise effective viewer and CLI edits, including
a later CLI edit or clear, and inspect earlier attempt records. Check a ready
list with no card and a card that lists a fix.

Put an incompatible fix beside a valid ready job after a routing table edit.
Check both jobs in `sae next` text and JSON, refusal before an attempt is
recorded, and a one-off dispatch that succeeds using the other harness's
table. Before first dispatch, check the text and structured status bypass
notice for inherited, writer-rule and Task-provider cross-harness fixes.
