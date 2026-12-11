---
id: LANE-CLI
covers: [LANE-SETTING, LANE-REVIEW-POINTS, APPROVE-BOTH, FAST-CHECK-QUIET, FAST-JOB-REVIEW-NOTICE, VIEWER-FAST-MARK]
verify:
  - test -f tests/test_fast_lane.py
  - python3 tests/run.py test_fast_lane test_sae test_output_plain test_control test_viewer_server
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - skills/shape-and-execute/scripts/sae_lib/lifecycle.py
  - skills/shape-and-execute/scripts/sae_lib/planning.py
  - skills/shape-and-execute/scripts/sae_lib/config.py
  - skills/shape-and-execute/scripts/sae_lib/graph.py
  - skills/shape-and-execute/scripts/sae_lib/progress.py
  - skills/shape-and-execute/scripts/sae_lib/server.py
  - skills/shape-and-execute/assets/viewer/task-views.js
  - skills/shape-and-execute/assets/viewer/task-views.css
  - skills/shape-and-execute/assets/viewer/settings.js
  - tests/test_fast_lane.py
  - tests/saetest.py
---

# LANE-CLI: The fast lane in sae and the viewer

## Objective
Store the lane as a task setting with its review-point presets, add `sae approve <task> spec plan`,
quiet the plan.md warning and print the one-time job-review notice for a fast-lane task, and mark
the fast lane in the viewer.

## Inputs
- `specs.md` [LANE-SETTING], [LANE-REVIEW-POINTS], [APPROVE-BOTH], [FAST-CHECK-QUIET],
  [FAST-JOB-REVIEW-NOTICE], [VIEWER-FAST-MARK], [EDGE-LANE-EXIT-AFTER-JOBS],
  [DECISION-LANE-SETTING], [DECISION-FAST-REVIEWS].
- `brief.md` "How": the fixed interfaces (commands, the `lane` key, the notice in `sae dispatch`,
  hints that point to fast.md).
- `reviews/REVIEW-SPEC.md` findings 1, 3 and 5: the cases the spec now settles.
- Code: `lifecycle.cmd_new`; `planning.cmd_set`, `cmd_approve`, `register_approve`;
  `config.new_task_settings`, `settings_errors`, `settings_card`, `SET_KEYS`;
  `graph.lint_plan` (the "Riskiest assumptions" warning), `graph.due_reviews`;
  `progress.cmd_dispatch`; viewer `task-views.js` (the Shape card) and `settings.js` (`setPairs`,
  the task settings card).

## Scope
- `lane` in `settings.json`: set by `sae new --fast` (also with `--from`), switched by `sae set
  <task> lane=fast|full` only until the plan is approved, refused afterwards with the reason.
  Entering sets the review points to `integration`; leaving restores the project's default points,
  as a new task gets them. Jobs and recorded approvals stay. `review=...` never changes the lane.
- The settings card (`sae status`, `sae new`, `sae set`) shows a lane line only for `fast`.
- `sae approve <task> spec plan`: both gates in one call, every check of both single approvals,
  all or nothing. The plan check runs before the spec gate is recorded. When the `plan` review
  point is on, the call is refused with neither gate recorded (REVIEW-PLAN can only run in
  planning), and the message names the single approvals. Single approvals work as today.
- The plan check of the combined call is the full plan-phase check, even though the task is still
  in `shaping`: today `check_lint` runs only the spec lint in `shaping`, and `lint_plan` (invalid
  jobs, uncovered requirements) only from `planning` (`graph.check_lint`). Give both forms of
  plan approval one shared validation path, so the single and the combined approval cannot drift
  apart. A refusal leaves no approval and no `spec.approved` or `plan.approved` event; the check
  event and a materialized review may stay, as today.
- Next-step hints for a fast-lane task in `shaping` or `planning` name `references/modes/fast.md`
  (for example the line after `sae approve <task> spec`).
- No "Riskiest assumptions" or `plan.md` warning for a fast-lane task, whatever the job count.
- The job-review notice: printed by `sae dispatch` for the first execution job of a fast-lane task
  whose job reviews are off; never for later jobs, a full-flow task, or job reviews on. Derive
  "first" from the task state; add no stored field unless that is impossible.
- Viewer: "⚡ fast lane" on the Shape card and in the task settings card, only for `lane=fast`.
- Update the help and examples of `new`, `set` and `approve`.
- `tests/test_fast_lane.py` covers every acceptance item of the covered requirements, including a
  two-job fast-lane task with no `plan.md` and a full-flow task that stays unchanged, and these
  regression cases:
  - a valid spec with a nonempty but invalid plan (for example a job that covers an unknown
    requirement, or a requirement no job covers): `sae approve <task> spec plan` exits 3, the
    phase stays `shaping`, `approvals` is empty and `events.jsonl` has no approval event;
  - a fast-lane task with `review=spec,integration`: the combined call is refused while
    `REVIEW-SPEC` is due or not collected; after it is dispatched and collected (a fake result is
    enough), the combined call succeeds and `sae start` works.

## Boundaries
- No prompt text (SKILL.md, `references/`, `templates/`); `PROMPT-TEXT` writes fast.md in parallel.
  In `settings.js`, change only the task settings card; `PROMPT-TEXT` owns the `stakes` help string.
- No change to execute.md behavior or to the full flow's gates.
- Do not edit `assets/viewer/app.css` or `settings.css` (`brief.md` "Constraints").

## Expected output
Code, CLI help and `tests/test_fast_lane.py`. In the result: the exact text of the dispatch notice
and how "first job" is derived.

## Validation
- [ ] A full-flow task: settings card, `sae approve` output and viewer look as before.
- [ ] In a sandbox: `sae new --fast`, `sae job add` twice, `sae approve <task> spec plan`,
      `sae start`, `sae dispatch` of the first job shows the notice; the second dispatch does not.
- [ ] Viewer mark checked in a test (the existing node-based viewer tests show how).
