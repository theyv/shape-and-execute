---
status: done
summary: Resolve fix harnesses from writer history and saved rules, and record routing provenance.
validation: pass
changes: made
resolved: []
---

# Result: FIX-ROUTING

## Validation evidence

- `python3 tests/run.py test_routing test_integration_fixes test_writer_launch test_control test_model_config` passed 68 tests. The regressions cover writer retries on both harnesses, routing cells, integration fixes, override precedence, settings defaults, bypass notices, invalid pairs and attempt history.
- `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish` passed.
- A local viewer session posted task routing and job override changes. The viewer response, CLI ready and dispatch output, and stored attempt agreed on the effective sources. A later CLI edit supplied a new source while the earlier attempt kept its original provenance.
- The full suite is in progress. It reported a default CLI settings-card regression, corrected in `f84c971`. `python3 tests/run.py test_output_plain.SettingsCardTests test_fix_provider_defaults_are_copied_at_creation` passed after the correction. The plan assigns the final full-suite run to VALIDATE.

## Viewer contract

- Task settings and Project and Global defaults use `fix_provider`. Values are `inherit-job`, `claude`, and `codex`. An absent value reads as `inherit-job`. The CLI settings key is `fixer`.
- `sae job override <task> <writer-or-job-review-id> --fixes --harness <harness> [--model <model>] [--effort <effort>]` saves the whole rule. `--fixes --clear` removes it. JSON returns the writer `key` and `rule`, plus `fallback` on clear.
- Rules are stored in `task.fix_overrides[writer_id]` with `harness`, optional `model` and `effort`, `at`, `by`, and optional `reason`. Use `writer_for_fixes(task, job_id)` to map either entry point to its writer. Use `fix_harness_default(task, writer_id)` to show the fallback without a writer rule.
- Routing and each new attempt expose `provenance` for `harness`, `model` and `effort`. Each field has `source`, `setting` and `by` when known. A field may have `via` settings that shaped its route. Fix harness sources are `writer-attempt`, `orchestrator`, `task-fix-provider`, `writer-rule`, `override` and `flag`.
- An incompatible fix remains in ready output with `routing_error` and a `routing` object containing the candidate harness, rule, pair, provenance and `error`. The backend exposes the same data in an applicable next-step card.
