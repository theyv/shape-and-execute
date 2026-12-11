---
status: done
summary: sae check lints fast-lane jobs in shaping; lane switch removes undispatched gate reviews; fast.md routes requirement-changing plan-review findings to the revised summary
validation: pass
changes: made
resolved: []
---

# Result: INTEGRATION-FIX-1

Commit `b3240b1`.

## Validation evidence

- `python3 tests/run.py test_fast_lane test_sae test_output_plain test_control test_viewer_server`: 104 tests, OK. `git diff --check` is clean.
- Finding 1: `test_a_valid_spec_with_a_job_covering_an_unknown_requirement_is_refused` now also checks that `sae check` in `shaping` exits 3 with `A: covers [NO-SUCH-REQ], which does not exist`.
- Finding 2: new tests `test_a_switch_removes_a_pending_spec_review_and_the_pair_then_passes` (the pending `REVIEW-SPEC` is removed, a `job.removed` event is logged, and `approve spec plan` then passes), `test_a_switch_keeps_a_dispatched_spec_review` (a running review stays and still blocks), and `test_a_switch_in_planning_removes_a_pending_plan_review` (the `REVIEW-PLAN` case from "Also in").
- Finding 3: a prompt change only, checked by reading it against fast.md steps 6–7.

## What changed per finding

1. **Graph checked before the one stop.** In `cmd_check` (`planning.py`), a task in `shaping` with `lane=fast` and at least one planned job (not generated, not planning or research) now runs `run_check(..., plan_too=True)`. That is the same lint as the combined approval. It stays read-only (`write=False`). fast.md step 4: "`sae check <task>` until it reports no errors: in the fast lane it checks the spec and the jobs together, as the one-stop approval will."
2. **Gate reviews left by the full flow.** New `retire_gate_reviews` in `planning.py` runs in `cmd_set` only on a switch from full to fast, after validation. It removes each spec or plan review that meets all of these: its point is now off, it is `pending`, it has no attempts and no job needs it. It logs `job.removed` (`by: sae`), prints `Removed <IDs>: not dispatched, and its review point is now off.` and adds `removed` to the JSON. fast.md step 1: "The switch removes a spec or plan review not yet dispatched; one that ran or runs stays: collect it as usual and bring its findings to the one stop."
3. **Plan-review finding that changes a requirement.** fast.md step 6, plan-review path: "One that holds and changes a requirement: update `intent.md`, `specs.md` and the jobs, show the revised summary and ask again first."

## Decisions taken

- [agent] The wider `sae check` applies only in the fast lane, and only when planned jobs exist. The full flow and a fast-lane task without jobs keep the spec-only check in `shaping`. Otherwise a task with no jobs would get "requirement not covered" errors.
- [agent] Retired reviews are removed only on a lane switch, as the job scope says. They are not removed when a `review=` change alone turns a point off. If the same call also sets `review=spec,…`, `REVIEW-SPEC` stays because its point is on.
- [agent] `resolved` is empty because the job file lists no `resolves`.
