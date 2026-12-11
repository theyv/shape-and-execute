---
status: done
summary: All 521 tests pass and the full suite took 60% less wall time.
validation: pass
changes: made
resolved: []
---

# Result: SUITE-SPEED

Commit `2815c9a`.

## Validation evidence

Both full runs used `python3 tests/run.py --durations 30` in sequence with the default worker count.

| Run | Passed | Workers | Wall time |
| --- | ---: | ---: | ---: |
| Before | 521 | 10 | 331.4 s |
| After | 521 | 10 | 132.7 s |

Wall time fell by 198.7 s (60%). The repo profile records the after measurement.

- The smoke test passed on its own in 4.1 s with `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish`. Its source is unchanged.
- The CLI parser inventory has 39 runnable command and subcommand paths. Each has a successful call in the retained tests.
- `git diff --check` passed. The commit only changes tests and the repo profile timing line.

## Decisions taken

- [agent] Seed approved plans and the task states needed by individual scenarios. Keep real CLI transitions and worktrees in tests that exercise those transitions. Use a no-Git sandbox for selected viewer and collection tests whose assertions do not depend on Git.
- [agent] Use one `sae next` response for assertions about several jobs at the same state. Prefer an existing Homebrew Git executable in macOS sandboxes when available. Disable automatic maintenance in the copied repository template to avoid a transient lock during copies.
- [agent] Keep all 521 test methods. Omit the repeated three-round recurrence scenario with a limit of 10. The retained run checks exact recurrence marks below and at the round limit.

## Before, 30 slowest tests

| Test | Seconds |
| --- | ---: |
| `test_routing.FixRoutingTests.test_fix_rule_precedence_and_save_time_harness` | 41.1 |
| `test_review_recurrence.RecurrenceCollectTests.test_job_rounds_mark_the_replay_and_all_earlier_references_at_both_limits` | 39.7 |
| `test_viewer_fixes.FixControlsTests.test_writer_and_review_share_one_rule_with_independent_optional_pins` | 35.9 |
| `test_viewer_server.ViewerReadinessTests.test_the_graph_shows_the_readiness_sae_computes` | 33.4 |
| `test_review_flag.ReviewFlagTests.test_review_points_keep_control_of_collection` | 30.0 |
| `test_verify.VerifyTests.test_collect_reuses_only_the_latest_matching_pass` | 30.0 |
| `test_routing.FixRoutingTests.test_latest_writer_harness_and_the_fix_difficulty` | 29.6 |
| `test_recurring_fix_loop.CauseCollectTests.test_done_with_no_changes_still_requires_a_cause` | 27.4 |
| `test_reviews.StaleCheckTests.test_late_merge_adds_a_round_and_resets_the_final_validation` | 26.2 |
| `test_reviews.StaleCheckTests.test_merge_of_the_unmerged_writer_needs_fresh_checks` | 25.9 |
| `test_sae.ExecutionTests.test_worktrees_review_verify_and_finish` | 25.5 |
| `test_recurring_fix_loop.ApproachParagraphTests.test_integration_split_waits_for_both_fixes` | 25.3 |
| `test_reviews.StaleCheckTests.test_merge_while_the_final_validation_runs_makes_its_result_stale` | 25.3 |
| `test_fix_loop_guidance.IntegrationApproachCheckTests.test_three_integration_rounds_paragraph_and_task_story` | 25.2 |
| `test_fix_loop_exits.JobDropTests.test_drop_then_the_integration_review_and_final_validation_run` | 22.9 |
| `test_fix_loop_guidance.JobApproachCheckTests.test_three_rounds_paragraph_story_and_raised_limit` | 22.3 |
| `test_graph_cards.LiveStateTests.test_the_next_integration_round_routes_as_the_round_before_it` | 21.8 |
| `test_reviews.StaleCheckTests.test_finish_meets_a_done_unmerged_writer_after_the_checks` | 21.2 |
| `test_graph_cards.ServerDataTests.test_steps_and_finish_readiness_come_from_the_cli_code_and_write_nothing` | 20.8 |
| `test_reviews.IntegrationRoundTests.test_two_integration_rounds_then_park` | 20.4 |
| `test_verify.VerifyTests.test_verify_guard_survives_interruption_and_cleans_up_timeouts` | 20.0 |
| `test_resolves.CountingCheckoutTests.test_inherited_task_records_do_not_make_a_checkout_count` | 19.9 |
| `test_fix_loop_exits.LetGoReportTests.test_triage_scenario_one_fix_one_finding_let_go` | 19.9 |
| `test_graph_cards.LiveStateTests.test_integration_card_only_with_its_review_point_and_a_ready_job_is_not_faded` | 19.8 |
| `test_routing.ResolutionTests.test_tier_project_and_task_levels_resolve_for_both_harnesses` | 18.9 |
| `test_routing.EffortAndProviderTests.test_cross_harness_review_runs_in_the_other_harness` | 18.9 |
| `test_resolves.ConflictGroupTests.test_integration_of_a_fix_group_closes_the_fix_findings` | 18.8 |
| `test_routing.FixRoutingTests.test_absent_harness_keeps_fix_harness_and_its_source_visible` | 18.2 |
| `test_sae_ask.AskSignalTests.test_unset_signal_follows_the_mode` | 17.7 |
| `test_fix_loop_exits.ReviewFixLoopExitsTests.test_let_go_names_one_finding_by_number` | 17.5 |

## After, 30 slowest tests

| Test | Seconds |
| --- | ---: |
| `test_viewer_fixes.FixControlsTests.test_writer_and_review_share_one_rule_with_independent_optional_pins` | 19.0 |
| `test_verify.VerifyTests.test_collect_reuses_only_the_latest_matching_pass` | 16.4 |
| `test_verify.VerifyTests.test_verify_guard_survives_interruption_and_cleans_up_timeouts` | 12.3 |
| `test_sae.ExecutionTests.test_worktrees_review_verify_and_finish` | 11.3 |
| `test_fix_loop_exits.JobDropTests.test_drop_then_the_integration_review_and_final_validation_run` | 9.2 |
| `test_sae_ask.AskSignalTests.test_unset_signal_follows_the_mode` | 9.2 |
| `test_routing.FixRoutingTests.test_fix_rule_precedence_and_save_time_harness` | 9.1 |
| `test_worktree_cleanup.JobWorktreeTests.test_doctor_protects_running_jobs_but_offers_discard_after_failure` | 8.0 |
| `test_task_worktree.HooksOffTests.test_post_merge_hook_that_rewrites_a_tracked_file_does_not_block_job_merges` | 7.6 |
| `test_reviews.IntegrationRoundTests.test_two_integration_rounds_then_park` | 7.6 |
| `test_routing.ResolutionTests.test_tier_project_and_task_levels_resolve_for_both_harnesses` | 7.5 |
| `test_reviews.StaleCheckTests.test_late_merge_adds_a_round_and_resets_the_final_validation` | 7.5 |
| `test_routing.FixRoutingTests.test_latest_writer_harness_and_the_fix_difficulty` | 7.3 |
| `test_reviews.StaleCheckTests.test_merge_of_the_unmerged_writer_needs_fresh_checks` | 7.2 |
| `test_writer_launch.HarnessFallbackTests.test_parked_job_with_a_failed_attempt_meets_an_active_hold_through_the_fallback` | 7.1 |
| `test_worktree_cleanup.TaskWorktreeLifecycleTests.test_flow_parallel_work_from_finish_to_the_removal_of_the_worktree` | 7.1 |
| `test_graph_cards.ServerDataTests.test_steps_and_finish_readiness_come_from_the_cli_code_and_write_nothing` | 7.0 |
| `test_recurring_fix_loop.ApproachParagraphTests.test_integration_split_waits_for_both_fixes` | 6.9 |
| `test_task_worktree.StartTests.test_status_from_home_checkout_task_worktree_and_job_worktree` | 6.9 |
| `test_worktree_cleanup.DoneFolderTests.test_drafts_and_findings_made_during_execution_are_committed_by_finish` | 6.9 |
| `test_fix_loop_guidance.JobApproachCheckTests.test_three_rounds_paragraph_story_and_raised_limit` | 6.9 |
| `test_sae.ExecutionTests.test_verify_failure_limit_and_parking_and_decision` | 6.9 |
| `test_resolves.CountingCheckoutTests.test_inherited_task_records_do_not_make_a_checkout_count` | 6.9 |
| `test_writer_launch.HarnessFallbackTests.test_parked_job_without_attempts_meets_an_active_hold_through_the_fallback` | 6.8 |
| `test_worktree_cleanup.FinishedTasksReadOnlyTests.test_backlog_item_with_a_finished_source_changes_nothing_else` | 6.8 |
| `test_worktree_cleanup.TaskWorktreeLifecycleTests.test_any_later_writing_command_sweeps_but_read_only_ones_do_not` | 6.8 |
| `test_reviews.StaleCheckTests.test_merge_while_the_final_validation_runs_makes_its_result_stale` | 6.8 |
| `test_resolves.ConflictGroupTests.test_integration_of_a_fix_group_closes_the_fix_findings` | 6.8 |
| `test_viewer_fixes.FixControlsTests.test_fix_provider_settings_save_at_each_scope_and_reset` | 6.6 |
| `test_viewer_surfaces.ParkStoryTests.test_a_job_parked_at_the_round_limit_shows_its_story` | 6.6 |
