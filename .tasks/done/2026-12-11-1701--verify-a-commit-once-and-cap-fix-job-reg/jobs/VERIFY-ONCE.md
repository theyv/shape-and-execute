---
id: VERIFY-ONCE
covers: [VERIFY-COMMAND, COLLECT-SKIP, COLLECT-REVERIFY, WORKER-VERIFY-ONCE, TEST-JUDGEMENT, REVIEWER-NO-TEST-DEMAND]
verify:
  - python3 tests/run.py test_verify
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - skills/shape-and-execute/scripts/sae_lib/**
  - skills/shape-and-execute/references/roles/worker.md
  - skills/shape-and-execute/references/roles/integration-worker.md
  - skills/shape-and-execute/references/roles/reviewer.md
  - skills/shape-and-execute/templates/job.md
  - tests/**
  - README.md
---

# VERIFY-ONCE: Reuse recorded verification at collect

## Objective

Deliver commit-bound job verification through the CLI and the worker and reviewer guidance.

## Inputs

- VERIFY-COMMAND through REVIEWER-NO-TEST-DEMAND, Rules and edge cases, and Technical contract in
  `specs.md`.
- Invariants and Architecture facts in `brief.md`.
- `sae_lib/{cli,reviews,prompts,tasks,workspaces}.py`, local `sae_lib/AGENTS.md`, the worker and
  integration-worker and reviewer roles, and the existing collect smoke test in
  `tests/test_sae.py`.
- `reviews/REVIEW-PLAN.md`, findings 1 and 2, and the logged clarification.

## Scope

Implement the CLI flow, reuse the existing workspace resolution and verification behavior, and
keep the verification decision backed by `sae` records. Run each verify command in its own
process group. Stop the whole group if the run times out or the verifier is interrupted or
killed. Keep the per-job guard effective until the group has stopped, even if the invoking
CLI process is killed outright.

Update the dispatch pointer for writers and validation jobs, the role files, the README, and
any job scaffold language that describes unconditional re-runs. Have `integration-worker.md`
point to the shared verify and test rules in `worker.md` and direct merge-conflict workers to
run declared verify commands through `sae verify` after committing. Put focused CLI
regressions in `tests/test_verify.py`.

## Boundaries

Keep the existing result, stale check, review, merge, log and collect retry semantics. A failed
standalone run updates the latest record without consuming a collect retry. Keep prompt changes
together. Leave suite trimming to SUITE-TRIM and the integrated full suite to FINAL-CHECK.

## Expected output

A committed implementation with targeted regression evidence and concise guidance for the new
verify and collect flow.

## Validation

- [ ] Commands run in order with the configured timeout and stop at first failure. Check empty
      verification, failure output and log, and collect-only failure accounting.
- [ ] A real task checkout can reuse a pass despite normal `.tasks/` writes. Exercise the
      invalidation matrix in COLLECT-SKIP with shared cases and check the skip event.
- [ ] Force collect to fail after a recorded pass, then show that plain collect runs again.
      Check no-git and resumed-worker behavior against the spec.
- [ ] With a controlled long-running command that spawns a child, check active-job refusal and
      access by other jobs and task commands. Interrupt the verifier and retry immediately.
      Repeat with the verifier killed outright. An immediate retry must refuse while the
      original group is active or start after the entire group has stopped.
      Check that both the command and its child stop and that a retry succeeds after cleanup.
- [ ] Check the interaction between standalone verify and collect so no stale result can win
      a race.
- [ ] Check the exact dispatch command for writer and validation jobs, including a resumed
      writer and a merge-conflict worker with declared verify commands. Check the integration
      role's shared rule pointers and post-commit verify step against `worker.md`. Read the
      changed roles and README against the spec.
- [ ] After committing, run the focused verification via the workdir's updated CLI. The
      orchestrator may still be using the original CLI to collect this job.
