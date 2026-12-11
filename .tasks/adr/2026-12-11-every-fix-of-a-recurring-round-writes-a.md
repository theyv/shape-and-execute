---
title: Every fix of a recurring round writes a Cause, with no exemptions
type: architecture
status: proposed          # proposed | accepted | rejected | superseded
date: 2026-12-11
source: 2026-12-11-1055--recurring-review-findings-force-a-fix-of
applies-to: [skills/shape-and-execute/scripts/sae_lib/fix_answers.py]
revisit-when: recorded-after-the-fact fixes become common enough that the one-line Cause is noise
---

# Every fix of a recurring round writes a Cause, with no exemptions

## Context

A fix job that answers a round with recurring findings gets the approach paragraph, and
`sae collect` refuses its done result without `## Cause`. Some fixes have a reason to skip the
diagnosis: the worker disputes every recurring finding, or the fix only records work done
before it was registered. The first implementation exempted every done result with
`changes: none`; the review showed that this exemption let any worker skip the diagnosis.

## Decision

Every done fix that got the paragraph must write `## Cause`. There is no exemption by
`changes`, and no registration option that marks a fix as "answers no review round". A fix
recorded after the fact answers with "no shared cause: work recorded after the fact"; a
worker that disputes every recurring finding writes "no shared cause: disputed".

## Why

One rule without a new CLI option. The cases that would need an exemption are rare, and a
one-line Cause costs less than the machinery that detects them. The owner chose the simpler
version over a registration flag (amendment AMEND-1).

## Rejected options

- Exempt `changes: none` results: `changes` says what the worker changed, not why; any worker
  could skip the Cause with it.
- A `sae job add` option for fixes that answer no review round (amendment, walkthrough,
  recorded after the fact): correct, but new CLI surface for rare cases. As a result, a fix
  registered for an owner amendment while the writer's round is still open gets the paragraph
  too (REVIEW-RECUR-FIX-LOOP finding 3, let go).

## Consequences

- Rare fixes write one sentence they do not strictly need.
- An agent that sees such a sentence must not add an exemption to `fix_answers.py`; reopen
  this record instead.
