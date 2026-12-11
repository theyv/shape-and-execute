# Brief: Verify a commit once and trim the suite

## Why

Repeated verification costs time and CPU. Low-value regression tests increase the cost of each
run. The task makes recorded verification reusable and puts the Project Stakes test rule in
the roles that apply it.

## What

The task adds explicit verification, conditional reuse at collect, and a forced re-run. It
updates the worker and reviewer roles and trims the repository suite.

## How (high level)

- Use the latest verify record from `sae` as the single source of truth. See the domain terms and
  DECISION-VERIFY-RECORD-BINDING in the spec.
- Run the trim before feature changes so both timing measurements cover the same implementation.
- Ship the CLI, dispatch guidance, roles and README in one change.

## Invariants

- Reuse requires the exact HEAD and ordered command list and a clean worktree before, after and at
  collect. Normal writes under `.tasks/` do not affect cleanliness.
- A failed run supersedes a pass. Without git, collect runs the commands every time.
- The standalone runner leaves the task lock free during command execution. A job has at most
  one active verify run. A retry can start once the interrupted run's command group has stopped.
- Existing collect gates and retry accounting still apply.

## Domain terms

Use **verify record**, **clean worktree** and **defect class** as defined in the spec.

## Constraints

- Use Python 3.9+ and the standard library.
- Read the Project Stakes in `.tasks/repo/profile.md` before deciding which tests to keep or add.
- Keep prompt edits in VERIFY-ONCE. The logged full-auto waiver applies to the prompt-change hold.

## Architecture facts

The task checkout holds the live task record and the final validation workspace.
`workspace_of` resolves writer workspaces, including a fix job's inherited workspace.
The repository's copy of the CLI can run from the task checkout for dogfooding.

## Validation

Use the smoke command from the repo profile and the commands in your job file. Run the trim's
two measurement runs in sequence. FINAL-CHECK runs the full suite on the integrated branch.
