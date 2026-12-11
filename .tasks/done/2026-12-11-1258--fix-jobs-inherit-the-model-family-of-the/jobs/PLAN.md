---
id: PLAN
covers: []        # requirement IDs this job satisfies
verify: []        # deterministic commands; sae re-runs them at collect
# scope: []       # optional: globs this job may change; brings the records that guard them (give one when you can)
# resolves: []    # optional: finding files in .tasks/findings/ this job fixes (implementation, integration, validation)
---

# PLAN: Plan fix routing and viewer changes

## Objective

Build a job plan for fix routing, viewer controls and routing provenance.

## Inputs

- Approved `specs.md` and `intent.md`.
- Project validation and documentation rules in `.tasks/repo/profile.md`.

## Expected output

A job graph that covers each approved requirement and includes checks for CLI
routing and the viewer save flows.
