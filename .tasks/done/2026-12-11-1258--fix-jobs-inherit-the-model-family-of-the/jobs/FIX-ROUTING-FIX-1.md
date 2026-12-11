---
id: FIX-ROUTING-FIX-1
covers: []
verify:
  - python3 tests/run.py test_routing test_integration_fixes test_writer_launch
scope:
  - skills/shape-and-execute/scripts/sae_lib/*.py
  - tests/test_*.py
---

# FIX-ROUTING-FIX-1: Keep fix routing errors local

## Objective

Resolve all four findings in REVIEW-FIX-ROUTING.

## Inputs

- The evidence, reproduction steps and expected behavior in `reviews/REVIEW-FIX-ROUTING.md`.
- FIX-OVERRIDES, FIX-PROVIDER-SETTINGS and FIX-TRACE in the approved spec.

## Scope

1. Let an approved task start with one recoverable fix routing error. Flag the affected ready entry and refuse its dispatch. Keep strict startup checks for invalid user configuration.
2. Reject a Task Fix provider save when its harness has no configuration, as Global and Project saves do. When a later configuration change makes a Task setting, writer rule or inherited writer route unavailable, keep the ready list and give the affected fix a diagnostic that names its selected harness and source.
3. Allow a valid model and effort pin pair to resolve when the selected cell has no usable pair. When a fix needs a missing table value, flag its own entry and keep independent jobs visible.
4. Record the requested route, actual route and reason for a one-off cross-harness dispatch when the requested fix pair is invalid. Add the exception assertion to the existing one-off dispatch regression.

## Expected output

A committed routing correction with regression coverage and a job result.

## Validation

Verify both CLI and structured ready output for the affected routes. Run the repository smoke command.
