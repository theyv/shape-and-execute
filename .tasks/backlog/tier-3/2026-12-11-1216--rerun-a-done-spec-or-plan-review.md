---
source: 2026-12-11-1055--recurring-review-findings-force-a-fix-of   # the task during which the owner deferred the work
priority: TIER 3   # [human, 2026-12-11]
---

# Intent: Rerun a done spec or plan review

## Problem

[human, 2026-12-11] After a spec review, the orchestrator reworked the spec from its findings,
and the owner asked for a second review of the new spec. `sae` has no way to do it:
`sae dispatch REVIEW-SPEC --resume` refuses a done review, and no command adds a new review
round of the spec. The orchestrator ran the reviewer command by hand and logged a note, so the
second review sits outside the task state (no job, no collect, no tokens). The same gap is
likely for the plan review.

Finding: `.tasks/findings/2026-12-11-1215--no-command-reruns-a-done-spec-review.md`.

## Goal

On the owner's word, a done spec or plan review can run again as a recorded second round.

### Success means

- One command starts the next round of a done spec or plan review, with the same routing and
  override as the first round.
- `sae collect` reads it like the first round; the next-step card and the viewer show it.
- The reviewer of the second round gets the first round's review and checks what changed.

## Constraints

- Only on the owner's word; the spec and plan gates still never wait for a review verdict.

## Related tasks

Spun off from 2026-12-11-1055--recurring-review-findings-force-a-fix-of, where the second spec
review was run by hand.
