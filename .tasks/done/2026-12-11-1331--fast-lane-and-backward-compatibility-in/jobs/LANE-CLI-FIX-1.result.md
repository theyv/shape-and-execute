---
status: done
summary: The first-dispatch notice mentions the integration review only when it is on, and the combined approval logs each gate's own check counts
validation: pass
changes: made
resolved: []
---

# Result: LANE-CLI-FIX-1

## Validation evidence
- `python3 tests/run.py test_fast_lane test_sae test_output_plain test_control test_viewer_server`: 96 tests, OK. `git diff --check` is clean.
- **Finding 1** (FAST-JOB-REVIEW-NOTICE, LANE-REVIEW-POINTS): `progress.fast_lane_notice` adds the integration-review clause only when `integration` is among the review points. With `review=off` the notice ends "...without a review of its own. They can ask you..." and suggests `sae set <task> review=all-jobs`, so it no longer implies an integration review. New test `test_with_review_off_the_notice_names_no_integration_review`. The existing exact-text test still covers the default case (`integration` on), and its text is unchanged.
- **Finding 2** (APPROVE-BOTH): the new `graph.gate_lints` returns `(gate, errors, warnings)` for each check. `run_check` writes one `<gate>.checked` event per gate with that gate's own counts. `merged_lints` merges the diagnostics only for the CLI report and `sae check`. The invalid-job test now asserts `[("spec.checked", 0), ("plan.checked", 1)]`. The viewer timeline (`task-views.js:641`) renders `e.errors` per event, so it now shows no spec-check error for a clean spec.

## Decisions taken
- [agent] The plan event counts the full plan-phase lint (`plan_lint`). That lint repeats any spec errors, the same way `sae check` does in planning. With a clean spec, as in the finding, the plan count holds only the job error.
- [agent] Finding 3 was left alone, as the job file says.
