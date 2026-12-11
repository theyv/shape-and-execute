---
title: Project Stakes ask about backward compatibility in their own line
type: business
status: proposed          # proposed | accepted | rejected | superseded
date: 2026-12-11
source: 2026-12-11-1331--fast-lane-and-backward-compatibility-in
applies-to: [skills/shape-and-execute/templates/repo/profile.md, skills/shape-and-execute/scripts/sae_lib/stakes.py]
revisit-when:             # optional: when this decision stops holding
---

# Project Stakes ask about backward compatibility in their own line

## Context
In another of the owner's repositories, compatibility with old saved records multiplied one merge
job into six review rounds and five fix jobs: every path had a new and an old variant. Nothing in
the Project Stakes asked about it, so agents built compatibility by default and reviewers flagged
every old-record case.

## Decision
- The Project Stakes template has an optional line `Backward compatibility:`, right after
  `Acceptable breakage:`. It says how much old saved data, formats and configs must keep working,
  and what must hold when they do not (usually: never crash, never block normal work).
- `sae status` asks about any template line that a labelled profile lacks. Writing the label, even
  with no value, silences the question. No config flag, no doctor check.

## Why
The owner: a statement like this belongs in the Project Stakes; a project that is not in production
must move fast. Old data may be ignored or handled worse, but it must never crash a run or block a
review.

## Rejected options
- Hints inside `Acceptable breakage` and `Don't build` only: rejected, the owner is not asked
  directly, so it is easy to leave out.
- An extra rule in reviewer.md about old saved data: rejected, reviewers already grade findings
  against the Project Stakes.
- A doctor check with an off switch for missing lines: rejected as more than the case needs.

## Consequences
- Six lines in the template, the stakes question and the viewer help, kept identical.
- Existing repositories hear about a new template line once, through `sae status`.
