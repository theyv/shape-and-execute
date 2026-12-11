---
title: Recurring review findings are found by file overlap and the review loop enforces their cause
type: architecture
status: proposed          # proposed | accepted | rejected | superseded
date: 2026-12-11
source: 2026-12-11-1055--recurring-review-findings-force-a-fix-of
applies-to: [skills/shape-and-execute/scripts/sae_lib, skills/shape-and-execute/references/roles]
revisit-when:             # optional: when this decision stops holding
---

# Recurring review findings are found by file overlap and the review loop enforces their cause

## Context
Review fix loops patched one case per round while the cause stayed. A soft paragraph, given
when the round count neared `max-review-rounds`, came too late, was not checked, and was hidden
when the owner raised the limit. In ten past loops, the cause was named late, and only the owner
or the orchestrator ended the loop.

## Decision
- `sae` marks a blocking or major finding of round k >= 2 as recurring when its Evidence names a
  file that a finding of an earlier round of the same target named. The trigger ignores the
  round count.
- A fix of a recurring finding gets a fixed approach paragraph and must write `## Cause` (a
  diagnosis, or "no shared cause"); `sae collect` refuses its result without one. The worker
  chooses the fix.
- No separate gate for approach proposals: the next reviewer turns a wrong diagnosis, a patched
  cause, or a sound proposal into a major finding at the code; it recurs by file, and the
  orchestrator triages it like any finding.

## Why
The owner found a reviewer-side classification and a prescribed fix shape too rigid: a worker
that finds a better solution must be free to use it. A file rule is mechanical and fired in
round 2 in every past loop. A proposal gate needed its own states (open, park, which proposal),
and the owner asked for a design without new ceremony: one mechanism instead of two.

## Rejected options
- The reviewer classifies recurrence (`recurring: <round, finding>`): judgement where a
  mechanical rule fired well; more reviewer text.
- A fix must name one file and function plus a class test: too rigid.
- An extra park on the second or third repetition: the owner keeps the park at the round limit.
- A gate that blocks the next fix and `sae finish` until a proposal decision is logged: four
  gaps found in spec review; replaced by the review loop.
- The old trigger by round count near `max-review-rounds`: late, and hidden by a raised limit.

## Consequences
- Hub files that most findings name cause false fires; each costs one "no shared cause" answer.
- A split round must name its findings with `--findings`.
- A cause outside the job's scope or the spec reaches the orchestrator as a finding, decided
  within the interaction mode.
