---
status: done
summary: The `lane` setting, `sae new --fast`, `sae approve <task> spec plan`, the quiet plan.md check, the one-time dispatch notice and the viewer mark are in, with tests/test_fast_lane.py (41 tests).
validation: pass
changes: made
resolved: []
---

# Result: LANE-CLI

Commit `de6dd69` on `job/2026-12-11-1331--fast-lane-and-backward-compatibility-in/LANE-CLI`.

## Validation evidence
- `test -f tests/test_fast_lane.py`: ok.
- `python3 tests/run.py test_fast_lane test_sae test_output_plain test_control test_viewer_server`: 95 tests OK.
- Smoke `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish`: OK.
- Nearby modules, not the full suite (profile: FINAL-VALIDATION runs it): `test_fast_lane test_review_rounds_setting test_graph_cards test_owner_ui_changes test_header_overview test_viewer_surfaces test_stakes test_reviews test_resolves test_model_config test_task_worktree test_sae_ask`: 223 tests OK (3 skipped, as before: finished-task records absent).
- Requirements, each checked by a test in `tests/test_fast_lane.py`:
  - LANE-SETTING: `new --fast`, `--from ... --fast`, `--fast --backlog` refused; full card has no lane line; missing key reads full (and logs no `settings.changed`); `set lane=` refused after plan approval (also planning with the plan approved, i.e. after a failed start), in executing, abandoned and done.
  - LANE-REVIEW-POINTS: entering gives `integration`; leaving equals a new task's points, also with a project default; `review=spec,integration` keeps the lane and makes REVIEW-SPEC due; lane and review in one call, either order; jobs and the recorded spec approval stay after `lane=full`.
  - APPROVE-BOTH: two-job fast task, no plan.md, no warning, phase planning, both events, `sae start` works. Regression cases: job covering an unknown requirement, requirement no job covers, no jobs, open research job: exit 3, phase `shaping`, `approvals` empty, no approval events. `review=spec,integration`: refused while REVIEW-SPEC is pending or running, succeeds after a fake result is collected, `sae start` works. `review=plan,...`: refused with exit 3, names both single approvals, nothing recorded.
  - FAST-CHECK-QUIET, FAST-JOB-REVIEW-NOTICE, hints, help: tests named after them. Full-flow task: Riskiest-assumptions warning, "Then:" hint and plan.md pointer unchanged (single and combined approval).
  - VIEWER-FAST-MARK: node test over the real server's `/api/task` data: mark on the Shape card (SVG, once), tooltip, editable and read-only task settings card; none for a full-flow task or after `lane=full`; Plan card keeps "planned inline".

## The dispatch notice
Printed in the `sae dispatch` header (after the ROUTING line, before PROMPT or COMMAND), and as `owner_notice` in `--json`; never inside the worker prompt. Exact text:

```
NOTICE FOR THE OWNER (pass it on once, in your next message): this task runs in the fast lane, so job reviews are off: each job merges without a review of its own, and the integration review at the end still checks the whole change. They can ask you to turn job reviews on; on their word only, run: sae set <task-id> review=<current points plus all-jobs, in canonical order>
```
(for example `review=all-jobs,integration`).

"First job" is derived from `events.jsonl`, with no stored field. The notice is printed when all hold: `lane=fast`; phase `executing`; job reviews off (neither `selected-jobs` nor `all-jobs`); the job is not a decision job; this is its first attempt; and since the first `execution.started` event no other non-decision job has a `job.dispatched` event. Research dispatched in shaping, a decision job, and a `--resume` of the first job therefore do not consume or repeat it. Code: `progress.fast_lane_notice`.

## Decisions taken
- [agent] Every new task writes `"lane": "full"` or `"fast"`; a missing key still reads as full (`config.lane_of`). `lane` is not in `flatten_settings` (next-step card snapshots and the viewer's sources would list it for every task); `settings_diff` adds it, so `settings.changed` events carry it.
- [agent] `lane=<same lane>` changes only the key, so an owner's `review=` customisation survives; a switch to the other lane sets or restores the points. Refused after plan approval even for the same value, as the spec words it. Entering the fast lane needs no user config; leaving it loads the config like `sae new`.
- [agent] One validation path: `graph.check_lint(task, plan_too)` (spec lint plus `plan_lint`, deduplicated), `planning.plan_refusal` and `uncollected_review` serve both `approve plan` and `approve spec plan`. The pair logs `spec.checked` and `plan.checked`, one `session.snapshot` ("approve spec plan", phase before `shaping`), exit 3 for gate refusals (including the plan review point), exit 1 for wrong order or phase.
- [agent] The `plan` review point refuses the pair before any check; a spec review point works (REVIEW-SPEC is materialised by the first call, as with `approve spec`).
- [agent] Hints naming fast.md: `sae new --fast` ("Fast lane: load references/modes/fast.md."), the line after a single `approve spec`, and `Next:` in `sae status`/`sae next` for shaping and planning (it proposes `approve <task> spec plan` unless the plan review point is on). Full-flow text is unchanged.

## Risks
- The viewer's Settings tab, Task section, shows no lane mark: the job limits `settings.js` to the task settings card. One row in `sxDefaults("task")` would add it, if the owner reads "settings view" as that tab.
- If `execution.started` is missing from the events (hand-edited record), the notice is not printed; no crash.
- `cli.py` `ARGUMENT_HELP["gate"]` is now unused (the argument is `gates` with inline help); cli.py was outside this job's scope.

## For PROMPT-TEXT (fast.md)
- The "yes, a review" path must run `sae set <task> review=plan,integration` before `sae approve <task> spec`; then the single approvals, since the pair is refused while the plan review point is on.
- Research jobs added in shaping must be done before `approve spec plan` (the pair applies the plan rule on open research jobs).
- The notice comes from `sae dispatch` output; fast.md and execute.md need not carry it.
