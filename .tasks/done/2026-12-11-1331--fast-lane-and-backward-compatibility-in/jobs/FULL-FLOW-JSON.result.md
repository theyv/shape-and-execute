---
status: done
summary: Single approvals and an ordinary sae set return their c7a3a01 JSON fields again; gates and removed appear only when they apply.
validation: pass
changes: made
resolved: []
---

# Result: FULL-FLOW-JSON

## Validation evidence
- `python3 tests/run.py test_fast_lane test_sae test_output_plain test_control`: 91 tests, OK. This includes the smoke test `test_worktrees_review_verify_and_finish` in `test_sae`.
- JSON key sets, before this job and after it (c7a3a01 is the baseline):
  - `approve <task> spec` / `plan`: before, `approved, by, gates, phase, warnings`. After, `approved, by, phase, warnings`, the same as c7a3a01.
  - `approve <task> spec plan`: `approved, by, gates, phase, warnings`. Unchanged.
  - Ordinary `set` such as `interaction=auto`: before, `changes, removed, settings`. After, `changes, settings`, the same as c7a3a01. `settings.lane` stays.
  - A `set lane=fast` that removes a pending gate review still returns `removed`, and `entry_message` too.
- New tests in `tests/test_fast_lane.py`:
  - `test_single_approvals_keep_their_json_fields` checks both single approvals.
  - `test_an_ordinary_settings_change_keeps_its_json_fields` checks `set interaction=auto`, including `settings.lane == "full"`.
- Existing tests still cover the rest. `test_the_json_answer_names_both_gates` checks `gates` on the combined call. `test_a_switch_in_planning_removes_a_pending_plan_review` checks `removed`.
- Text output did not change: only the JSON data dict in `planning.py` changed.

## Decisions taken
- [agent] `removed` is left out when the list is empty, including after a lane switch that removed nothing. The job asks for `removed` "only when the lane switch removed a gate review".
