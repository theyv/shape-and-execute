---
id: SUITE-SPEED
covers: [SUITE-TRIM]
verify:
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - tests/**
  - .tasks/repo/profile.md
---

# SUITE-SPEED: Cut the run time of the slowest tests

## Objective

Make the full suite clearly faster by shortening, merging or removing its slowest scenario tests.

## Inputs

- AMEND-SUITE-SPEED and SUITE-TRIM in `specs.md`; the Project Stakes in `.tasks/repo/profile.md`.
- The SUITE-TRIM result (`jobs/SUITE-TRIM.result.md`): what was already removed and why.
- `tests/run.py --durations N` reports the slowest tests. Measured after SUITE-TRIM: 517 tests,
  456 s with 10 workers under load; thirty tests take 25 to 74 s each (the slowest are in
  `test_viewer_server`, `test_viewer_fixes`, `test_review_recurrence`, `test_routing`,
  `test_review_flag`, `test_viewer_surfaces`, `test_wait_signals`, `test_recurring_fix_loop`,
  `test_fix_loop_exits`).
- `tests/saetest.py`: the shared helpers. A faster shared fixture there helps many tests at once.

## Scope

Run `python3 tests/run.py --durations 30` first and keep its output as the baseline. Work from
the slowest test down. For each, choose the cheapest change that keeps what it proves: build the
needed task state directly instead of driving the whole flow through the CLI; reuse one built
state for several assertions; merge it into a scenario that already reaches that state; or
remove it when a faster test already proves the same behavior. Stop when further changes save
little. Run the same command at the end and update the profile's full-suite timing line.

## Boundaries

Edit only `tests/` and the timing line in the repo profile; never `sae` code. Keep the smoke test
(`test_worktrees_review_verify_and_finish`) as it is, and at least one main-path test per `sae`
command. Do not add tests. Run full-suite measurements one at a time, never two at once.

## Expected output

Commits on your branch and a result with: the 30 slowest tests and the total time before and
after (same command, same worker count), the techniques used, and every removed test with a one-line
reason.

## Validation

- [ ] The full suite passes after the change.
- [ ] The total suite time drops clearly against the baseline measured in this job.
- [ ] Every `sae` command still has a main-path test.
