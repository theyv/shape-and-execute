---
type: follow-up
confidence: medium
source: 2026-12-11-1055--recurring-review-findings-force-a-fix-of/REVIEW-RECUR-FIX-LOOP-2
paths: [skills/shape-and-execute/scripts/sae_lib/reviews.py, skills/shape-and-execute/scripts/sae_lib/fix_answers.py]
---

# Check on 2027-01-11: stranded proposals after review toggles

## Observation
Due 2027-01-11. REVIEW-RECUR-FIX-LOOP-2 finding 1 was let go: when an integration round is split into two fixes and integration review is turned off (or back on) between their collections, an Approach proposal of the first fix is never surfaced as a decision, or is surfaced twice. On the due date, count in task records (events.jsonl settings changes and fix collections, Approach proposals in fix results) how often this happened since 2026-12-11. If it happened, fix it with the existing collection and settings events; if not, close this finding.

## Evidence

## Cost
<!-- friction: what it cost (time, files read, tokens). defect: what breaks, for whom.
     follow-up: what is missing without this work, and for whom. -->

## Suggestion
