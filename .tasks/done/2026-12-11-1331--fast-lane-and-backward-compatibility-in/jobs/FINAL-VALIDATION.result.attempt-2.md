---
status: failed
summary: The suite and three fast-lane walkthroughs passed. Existing full-flow JSON responses changed.
validation: fail
changes: none
resolved: []
---

# Result: FINAL-VALIDATION

## Validation evidence

- `python3 tests/run.py` exited 0 on `0b789ef`. It ran 536 tests in 601.9 seconds with 10 workers. 533 passed and 3 were skipped.
- `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish` passed.
- `git diff --check c7a3a01..HEAD` passed.

### Sandbox walkthroughs

- No review. Created a task with `sae new --fast`, wrote two inline jobs, ran `sae check`, `sae approve <task> spec plan`, `sae start <task>` and `sae next <task>`. The task entered `executing` and two `sae dispatch` calls succeeded. Only the first printed the owner notice.
- Plan review requested. Ran `sae set <task> review=integration,plan`, `sae approve <task> spec`, `sae check` and `sae next`. Both listed `REVIEW-PLAN` as due or ready. Dispatched it, wrote a synthetic `pass`, collected it, approved the plan, started and dispatched the first implementation job.
- Spec review enabled before the one stop. Ran `sae set <task> review=spec,integration`, `sae check` and `sae next`. Dispatched `REVIEW-SPEC`, wrote a synthetic `pass` and collected it. Combined approval, start and first implementation dispatch succeeded. The spec review dispatch had no execution notice.
- Dirty checkout and no git. Starting with an uncommitted edit warned about it and kept the edit in the sandbox home checkout. The task worktree had the committed version. A separate no-git sandbox reached dispatch after combined approval and printed the no-git start message.

### Acceptance items

Fast-lane tests are in `tests/test_fast_lane.py`. Project Stakes tests are in `tests/test_stakes.py` unless named otherwise.

| Requirement | Acceptance item | Evidence |
| --- | --- | --- |
| LANE-SETTING | New fast tasks, with and without `--from`, store `fast` and show it in status. | `LaneSettingTests.test_new_fast_makes_a_fast_lane_task_with_integration_review_only` and `test_new_fast_works_with_from`. |
| LANE-SETTING | New full tasks store `full` and show no lane line. Old settings without the key read as full. | `LaneSettingTests.test_a_task_without_fast_is_full_and_its_card_has_no_lane_line` and `test_a_settings_json_without_the_key_reads_as_full`. |
| LANE-SETTING | Switches after plan approval or in executing, done or abandoned name the refusal. | `LaneSettingTests.test_a_switch_is_refused_after_plan_approval_and_in_later_phases` and `test_a_switch_is_refused_in_a_finished_task`. |
| LANE-REVIEW-POINTS | Fast starts with integration only. Switching to full restores the defaults of a fresh task in that repo. | `LaneSettingTests.test_new_fast_makes_a_fast_lane_task_with_integration_review_only` and `LaneReviewPointsTests.test_entering_sets_integration_and_leaving_restores_the_defaults_of_a_new_task`, plus `test_leaving_restores_the_project_defaults_not_the_global_ones`. |
| LANE-REVIEW-POINTS | Setting `review=spec,integration` keeps the fast lane and makes the spec review due. | `LaneReviewPointsTests.test_review_changes_never_change_the_lane_and_make_the_review_due` and the spec-review walkthrough. |
| APPROVE-BOTH | Both approvals are recorded in order. The task is in planning with the plan approved and can start. | `ApproveBothTests.test_both_gates_in_one_call_for_a_two_job_fast_lane_task_without_plan_md` and the no-review walkthrough. `test_the_combined_call_works_in_the_full_flow_and_keeps_its_warning` covers the full flow. |
| APPROVE-BOTH | A plan check failure exits 3 and leaves zero gate approvals. | `ApproveBothTests.test_no_jobs_refuses_with_exit_3_and_records_nothing` and `test_a_valid_spec_with_a_job_covering_an_unknown_requirement_is_refused`. |
| APPROVE-BOTH | Uncollected spec or plan review prevents the pair. | `ApproveBothTests.test_a_spec_review_blocks_the_pair_until_it_is_collected` and `test_a_plan_review_point_refuses_the_pair_and_names_the_single_approvals`. The plan-review walkthrough confirms the two single approvals. |
| APPROVE-BOTH / full-flow invariant | Existing single approvals preserve their behavior. | **Failed for JSON.** The text path retains the plan-mode hint and Riskiest assumptions warning (`ApproveBothTests.test_the_full_flow_keeps_its_warning_and_single_approvals_work_as_before`). The baseline comparison below shows the response change. |
| FAST-MODE-FILE | The orchestrator can reach `start` using the fast reference and its pointers. | Read `SKILL.md`, `fast.md` and `execute.md` Start. All named CLI forms and flags were checked against CLI help or the walkthroughs. `fast.md` points to the planner role for job registration, and to Execute Loop after start. |
| FAST-MODE-FILE | A lane change requires the owner's word, and every task gets a spec. | `fast.md` criteria and Leave sections require confirmation. Step 3 requires a spec, and the shaping checks and approval enforce it. |
| FAST-MODE-FILE | The first worker can start after a single owner response on the no-review path. | `fast.md` steps 6–7 and Execute Loop have no second wait on that path. The sandbox reached first dispatch. The no-git offer is at the one stop, interaction rules and the dirty-checkout warning are in step 7, and the start card is shown without a wait. |
| FAST-CHECK-QUIET | Two fast jobs without `plan.md` pass check and approval without plan-file warnings. | `ApproveBothTests.test_both_gates_in_one_call_for_a_two_job_fast_lane_task_without_plan_md` and the no-review walkthrough. |
| FAST-ENTRY / AMEND-1 | The mode table routes to fast.md. SKILL.md gives the criteria. Shape intake uses them in three lines. | `SKILL.md` Pick the mode and its fast-lane paragraph. `shape.md` intake step 6 uses SKILL.md's criteria and points to fast.md for the proposal. |
| FAST-ENTRY / AMEND-1 | `new --fast` and switching to fast print the entry message, with distinct wording when plan review is on. Switch messages use the conversation language. | `EntryMessageTests.test_new_fast_prints_the_entry_message_from_the_preset_after_the_hint`, `test_a_switch_to_the_fast_lane_prints_it_and_the_same_lane_does_not` and `test_with_the_plan_review_point_the_ok_starts_the_plan_review_not_execution`. The two switch variants also ran in the sandbox. `fast.md` Switch messages specifies the conversation language. |
| FAST-JOB-REVIEW-NOTICE | Only the first dispatch tells the owner that job reviews are off and how to ask for them. | No-review walkthrough: `FIRST` printed one `NOTICE FOR THE OWNER` containing `review=all-jobs,integration`. `SECOND` printed none. `JobReviewNoticeTests.test_the_first_job_of_a_fast_lane_task_gets_the_notice_once` covers resume too. |
| FAST-JOB-REVIEW-NOTICE | With job reviews on, or in the full flow, there is no notice. | `JobReviewNoticeTests.test_no_notice_when_the_owner_has_job_reviews_on` and `test_no_notice_for_a_full_flow_task_with_job_reviews_off`. |
| VIEWER-FAST-MARK | Fast Shape and task settings show the mark. Full flow has no mark. The Plan card keeps `planned inline`. | `ViewerMarkTests.test_a_fast_lane_task_shows_the_mark_on_the_shape_card_and_in_the_task_settings_card` and `test_a_full_flow_task_shows_no_mark` render viewer JavaScript using real server data. |
| STAKES-BACKCOMPAT-LINE | Six labels in the same order and the same model answer on all three surfaces. | `AskTests.test_the_question_is_printed_by_status_only_while_stakes_are_not_set` and `test_the_help_shows_the_template_example_word_for_word` in `test_viewer_surfaces.py`. The template and question cover the optional line and what must still hold. |
| STAKES-BACKCOMPAT-LINE | The viewer's empty draft includes the new label. | `test_viewer_surfaces.py::test_the_empty_draft_has_every_template_label`. |
| STAKES-BACKCOMPAT-LINE | A value reaches dispatch and a blank label is omitted. | Replayed `PromptKindTests` with a populated line for review, cross-harness command, research, implementation, decision, planning and resume. `MissingLineTests.test_a_label_with_no_value_silences_the_question_and_stays_out_of_the_prompt` covers the empty value. Long sections retain the existing instruction to read the profile. |
| STAKES-MISSING-LINE | The five old labels trigger a question naming the missing label and how to skip it. | `MissingLineTests.test_an_old_five_line_profile_is_asked_about_backward_compatibility` and `sae status` with and without a full-flow task. `shape.md` First round tells the orchestrator to relay it. |
| STAKES-MISSING-LINE | An empty label silences the question and leaves the dispatch text the same. | `MissingLineTests.test_a_label_with_no_value_silences_the_question_and_stays_out_of_the_prompt`. |
| STAKES-MISSING-LINE | No missing-line question for instruction-file stakes, skipped stakes or a free-form profile. Unset stakes get only the existing question. | `MissingLineTests.test_not_set_free_form_and_instruction_file_stakes_get_no_missing_line_question` and `test_unset_stakes_get_only_the_existing_question`. |
| STAKES-OWN-PROFILE | The repo profile has the approved compatibility statement without repeating it under Don't build. | Read `.tasks/repo/profile.md` and compared both lines with the spec. |
| DOCS-README | README describes how to ask for the fast lane, what it skips and keeps, and the six Project Stakes lines. | Read README First run. Both descriptions are present, including `sae new "<title>" --fast`. |
| Integration fixes / lane exit | Invalid or empty graphs fail both check and combined approval. Switching to fast retires an undispatched spec review. Jobs and recorded approvals survive switching to full. | `ApproveBothTests.test_a_valid_spec_with_a_job_covering_an_unknown_requirement_is_refused`, `test_a_valid_spec_and_no_jobs_fail_the_check_as_the_pair_does`, `test_removing_the_sole_job_fails_the_check_again`. `LaneReviewPointsTests.test_a_switch_removes_a_pending_spec_review_and_the_pair_then_passes` and `test_a_switch_keeps_jobs_and_recorded_approvals`. |

### Full-flow baseline comparison

The full-flow text settings card matched `c7a3a01` row for row. The viewer comparison is covered by the rendering tests. `execute.md`, `app.css` and `settings.css` match the baseline.

The full-flow JSON comparison against `c7a3a01` failed the brief's unchanged-output invariant in two places.

- `sae approve <full-task> spec --json` and `sae approve <full-task> plan --json` previously returned `approved`, `by`, `phase` and `warnings`. Each now also returns `gates` with one element. See `skills/shape-and-execute/scripts/sae_lib/planning.py:225`.
- `sae set <full-task> interaction=auto --json` previously returned `changes` and `settings`. It now also returns `removed: []` for an ordinary settings change. See `skills/shape-and-execute/scripts/sae_lib/planning.py:143`. The new `settings.lane` field is required by the spec.

## Decisions taken

- [agent] Used the task settings card as the viewer surface named in the implementation job. The separate Settings tab does not repeat the lane mark.
- [agent] Counted the existing profile pointer for Project Stakes longer than 15 lines as preserving delivery of the stakes. The prompt tells the worker to read the section before starting. The populated line was verified inline for short sections.
