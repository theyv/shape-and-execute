---
id: GITIGNORE-TESTS
covers: [VERIFY-COMMAND]
verify:
  - python3 -m unittest discover -s tests -p "test_*.py" -k test_doctor_repo_checks_viewer_files_and_known_repository -k test_new_status_set_and_external_settings_edit
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - tests/**
---

# GITIGNORE-TESTS: Align two tests with the generated task ignore file

## Objective

Make the two tests that FINAL-CHECK reported pass with the `.tasks/.gitignore` that `sae` now generates.

## Inputs

- `jobs/FINAL-CHECK.result.md`: the two failing tests and why.
- `jobs/INTEGRATION-FIX-1.result.md`: the new ignore line `/done/*/jobs/*.verify.log` and its reason.

## Scope

Update the assertions in `ViewerRenameTests.test_doctor_repo_checks_viewer_files_and_known_repository`
and `TaskTests.test_new_status_set_and_external_settings_edit` so they accept the generated file
with the verify-log line. The generated content is correct; only the tests are out of date.

## Boundaries

Edit only tests; never `sae` code. Add no tests.

## Expected output

One commit and a short result.

## Validation

- [ ] Both tests pass; the smoke test passes.
