---
type: defect
confidence: high
source: 2026-12-11-1701--verify-a-commit-once-and-cap-fix-job-reg/INTEGRATION-FIX-1
paths: []
---

# Clarify exit 5 for standalone verify in the skill guide

## Observation
The skill guide's exit code table describes exit 5 as a collect retry only. Standalone verify also returns 5 so a worker can fix and rerun its checks.

## Evidence

## Cost
<!-- friction: what it cost (time, files read, tokens). defect: what breaks, for whom.
     follow-up: what is missing without this work, and for whom. -->

## Suggestion
