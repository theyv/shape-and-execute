---
status: done
summary: In shaping, the fast-lane check runs the plan lint whenever the spec lint is clean, also with zero jobs; sae check and due reviews share this one rule in gate_lints
validation: pass
changes: made
resolved: []
---

# Result: INTEGRATION-FIX-2

Commit `6bc51dd`.

## Validation evidence

- `python3 tests/run.py test_fast_lane test_sae test_output_plain test_control test_viewer_server`: 108 tests OK. Full suite `python3 tests/run.py`: 536 tests OK (3 skipped). `git diff --check` is clean.
- Every earlier example of this area goes through the changed code, and `sae check` and `sae approve spec plan` must report the same error for each (`assert_check_and_pair_refuse`):
  - a job that covers an unknown requirement (round 1, finding 1; existing test);
  - a job that covers nothing;
  - no jobs (this finding): `test_a_valid_spec_and_no_jobs_fail_the_check_as_the_pair_does`;
  - the only job removed during a revision: `test_removing_the_sole_job_fails_the_check_again`.
- Boundaries kept: `test_a_spec_with_errors_checks_the_spec_only_while_drafting` (a draft spec with errors shows spec errors only) and `test_the_full_flow_checks_only_the_spec_in_shaping`. The single spec approval still checks only the spec (existing line in `test_a_valid_spec_with_a_job_covering_an_unknown_requirement_is_refused`).
- Scope 2: `test_review_changes_never_change_the_lane_and_make_the_review_due` now shows that `REVIEW-SPEC` is not due in `sae check` or `sae next` while no job covers the spec. It becomes due in both once a job covers the spec.
- No state is involved: the lint is computed on each call and stores nothing, so data written earlier and a restart give the same result.

## Changed condition

Before: `cmd_check` added the plan lint only when `phase == shaping and lane == fast and at least one planned job exists`. Now `gate_lints(task, plan_too=None)` adds it when `phase == shaping and lane == fast and the spec lint has no errors`. An approval passes `plan_too` explicitly: `True` for `spec plan`, `False` for `spec` alone. `sae check` and `due_reviews` (used by `sae next` and `sae dispatch`) take the default.

## Cause

- **graph.py / planning.py (round 1 finding 1, round 2 finding 1).** The wrong assumption: the fast lane's plan is ready to check only once a planned job exists. INTEGRATION-FIX-1 used the job count to stand for "the plan is written". In the fast lane, the checkpoint itself comes after the jobs are written (fast.md step 4). Zero jobs is therefore a plan that failed, not a plan still being drafted. The rule also lived only in `cmd_check`. So `due_reviews`, which drives `sae next` and `sae dispatch`, still ran the spec-only lint and could list `REVIEW-SPEC` as due while `sae check` failed. I corrected that earlier fix: the condition now reads lane plus a clean spec lint, not job presence, and it lives in `gate_lints`, the one place every check reads. A case of the same kind would be another caller that judges fast-lane readiness on its own. None is left: all non-approval callers go through `gate_lints` with the default.
- **fast.md (round 1 finding 3).** No shared cause. That finding was about how the plan review routes a finding that changes a requirement, which is a prompt flow. It has nothing to do with when the lint covers the jobs. fast.md was not changed here.
- **Round 1 finding 2 / round 2 finding 2 (gate reviews).** No shared cause with this finding. It was let go and is outside this job.

## Decisions taken

- [agent] I kept the clean-spec condition from the job scope. While the spec has errors, the check shows only spec errors, so drafting is not flooded with coverage errors.
- [agent] In the fast lane, with the `spec` review point on, `REVIEW-SPEC` now becomes due only after the jobs cover the spec. Before, it was due as soon as the spec alone was clean. This follows job scope 2 and fast.md step 5. Spec acceptance line "makes `REVIEW-SPEC` due, as in the full flow" still holds once the check is clean. The test now adds a job before it expects the review to be due.
- [agent] `resolved` is empty because the job file lists no `resolves`.

## Risks

- A fast-lane owner who turns on `spec` review and wants it before the jobs exist will not see it due until the jobs are written. fast.md already orders it that way.
