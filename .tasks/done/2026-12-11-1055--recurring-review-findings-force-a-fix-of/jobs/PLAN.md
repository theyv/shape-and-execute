---
id: PLAN
covers: []        # requirement IDs this job satisfies
verify: []        # deterministic commands; sae re-runs them at collect
---

# PLAN: Plan the recurring-findings mechanism

## Objective
A small job graph that delivers every requirement of the approved spec.

## Inputs
- The spec, with the settled paragraph text in "Technical contract".
- The intent, for why; the research reports only to re-check a decision.
- AGENTS.md and `.tasks/repo/profile.md`.

## Scope
- Keep the graph small: the owner expects few jobs. Split only where files or review needs differ.
- Prompt-text changes (`references/`, `templates/`, the paragraph in `prompts.py`) go into one
  job, with a hold after it (AGENTS.md). That job checks its texts against the
  agentic-systems guidelines before the owner reads them (spec, [TEXTS-AGREE]).
- Every test fixture is anonymous: generic paths and domains (public repository).

## Boundaries
- No change to the round-limit park or `max-review-rounds`.

## Expected output
`plan.md`, the job files, and the graph in `sae`.

## Validation
- [ ] `sae check` passes; every requirement is covered.
