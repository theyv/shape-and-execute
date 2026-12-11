---
id: SUITE-TRIM
covers: [SUITE-TRIM]
verify:
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - tests/**
  - .tasks/repo/profile.md
resolves:
  - .tasks/findings/2026-12-11-1723--viewer-tests-fail-on-an-abandoned-task-r.md
---

# SUITE-TRIM: Retain the tests that protect normal use

## Objective

Reduce the repository test suite while preserving main-path coverage and measuring the change.

## Inputs

- SUITE-TRIM in `specs.md` and Validation in `brief.md`.
- The Project Stakes and validation commands in `.tasks/repo/profile.md`.
- The finding in `resolves` and the runner `tests/run.py`.

## Scope

First remove only the two live-record tests named in the spec. Run `python3 tests/run.py` and
record its passing count, wall time and worker count before other edits. Apply the trim criteria
you choose under SUITE-TRIM. Run the same command after the trim under comparable load and with
the same runner settings. Update the profile's timing line from the new measurement.

## Boundaries

Edit only `tests/` and the timing line in the repo profile. Keep the smoke test and at least one
main-path test for each existing `sae` command. Run the two measurements in sequence.

## Expected output

A committed trim and a result with the before and after counts and wall times, command and
worker count, removal criteria, and the resolved finding.

## Validation

- [ ] The passing baseline follows only the two named deletions.
- [ ] The post-trim full suite and the smoke command pass.
- [ ] Retained tests cover the main path of each command, and the timing line reflects the result.
