---
status: failed
summary: "The integrated suite failed two assertions about the generated task ignore file."
validation: fail
changes: none
resolved: []
---

# Result: FINAL-CHECK

## Validation evidence

- The repo-profile smoke test passed in 4.1 s.
- The dispatched `sae verify` command ran `python3 tests/run.py` once. The suite ran 523 tests in 109.5 s with 10 workers. Two failed. The suite exited 1 and `sae verify` exited 5.
- Both failures assert that the generated `.tasks/.gitignore` contains only `.lock`. The integrated change adds `/done/*/jobs/*.verify.log` to keep retained verify logs local. The assertions are in `ViewerRenameTests.test_doctor_repo_checks_viewer_files_and_known_repository` and `TaskTests.test_new_status_set_and_external_settings_edit`.
- The verify record marks the run as failed and records HEAD `30fef7e0fc576eb8512d63cba6f1580b6aab575f` at both ends. The checkout was clean outside `.tasks/` before and after the run.
- Collect-time reuse of a passing record remains unverified for this job. The orchestrator owns that check after a passing run.
