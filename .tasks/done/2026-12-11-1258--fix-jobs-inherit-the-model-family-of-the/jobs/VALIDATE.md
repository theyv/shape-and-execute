---
id: VALIDATE
covers: []
verify:
  - python3 tests/run.py test_adr_index test_control test_external_review_tokens test_integration_fixes test_model_config test_owner_ui_changes test_review_rounds_setting test_routing test_run_fixes test_sae test_session_tokens test_task_worktree test_writer_launch
  - python3 tests/run.py test_dispatch_pointers test_findings test_fix_loop_guidance test_graph_cards test_header_overview test_levels_premium test_output_plain test_resolves test_review_flag test_routing_command test_sae_ask test_stakes test_validation_gaps
  - python3 tests/run.py test_adr_rules test_backlog_subfolders test_easy_difficulty test_fix_loop_exits test_record_privacy test_retired_terms test_reviews test_sidebar_tabs test_spec_source test_viewer_fixes test_viewer_server test_viewer_surfaces test_wait_signals test_worktree_cleanup
---

# VALIDATE

## Objective

Verify the integrated fix routing and viewer changes. The owner skipped the
manual walkthrough for this task.

## Inputs

- `specs.md`, the writer results, and the full suite command in
  `.tasks/repo/profile.md`.

## Scope

Run the full suite on the integrated branch. Check that the CLI routing,
viewer write and dispatch record acceptance cases have evidence and note
any skipped checks.

## Boundaries

Read-only validation. Route regressions to an implementation fix before
finishing.

## Expected output

The suite result and any remaining acceptance gaps.

## Validation

Run `python3 tests/run.py` and report the result.

Collection reruns the same test modules in three groups to stay within the
per-command verification timeout.
