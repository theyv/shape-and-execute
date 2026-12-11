# Brief: Recurring review findings force a fix of their cause

## Why

Successive reviews can find another failing case in the same area while each fix
leaves the cause in place. A higher review limit gives that loop more rounds.
The review loop should surface the shared area when it first recurs.

## What

`sae collect` records recurrence on review rounds. A fix that answers a recurring
finding diagnoses the area in its result. The next review judges the diagnosis
and any proposal, and the orchestrator triages the resulting findings.

## How (high level)

- Use file overlap in Evidence across earlier rounds of the same target. See
  [RECUR-MARK] and [EVIDENCE-PATHS] in `specs.md`.
- Use the findings the fix answers to decide whether to add the approach paragraph.
  The first dispatch fixes that decision for resume and collect.
- Keep the Cause section for diagnosis and the Approach proposal for a change the
  worker may not make. The next review carries their evaluation into triage.

## Invariants

- The round limit governs parking. Recurrence works at any limit.
- Each target has its own history. Each split fix has its own finding selection.
- An invalid done result cannot advance or merge a fix. Parked and failed results
  follow their normal collect path.

## Domain terms

Use recurring finding, target, approach paragraph, Cause section and Approach
proposal as defined in `specs.md`.

## Constraints

- Python 3.9 or newer, standard library only. Use anonymous fixtures and keep paths
  in task artifacts relative to the repository.
- Keep prompt edits in RECUR-FIX-LOOP. The agentic-systems review comes before the
  owner reads the diff. The hold and release are in `plan.md`.

## Architecture facts

`sae` owns task state. Existing round enumeration, fix links, result sections and
`--let-go` decisions are the sources for the new behavior.

## Validation

Use the focused checks in each job file and the smoke command from the repo
profile. VALIDATE-RECUR-LOOP runs the full suite on the integrated branch.
