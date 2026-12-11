---
type: friction
confidence: high
source: 2026-12-11-1055--recurring-review-findings-force-a-fix-of/REVIEW-SPEC
paths: []
---

# No command reruns a done spec review

## Observation
The owner asked for a second spec review after the spec was reworked from the first review's findings. sae dispatch REVIEW-SPEC --resume refuses a done review, and no other command adds a new spec review round, so the orchestrator had to run the reviewer command by hand and log a note.

## Evidence

## Cost
<!-- friction: what it cost (time, files read, tokens). defect: what breaks, for whom.
     follow-up: what is missing without this work, and for whom. -->

## Suggestion
