---
type: defect
confidence: medium
source: 2026-12-11-1701--verify-a-commit-once-and-cap-fix-job-reg/REVIEW-INTEGRATION-2
paths: []
---

# Merge does not check that the job branch tip is the verified commit

## Observation
Collect accepts verification for commit A (a reused pass, or a fallback run during which the branch moved). If a commit B lands on the job branch before the merge, for example while the job review runs, the merge resolves the branch again and merges B without verification. Older than the verify-once task; seen in REVIEW-INTEGRATION-2 finding 1 (reviews.py merge path and fallback verification). Fix idea: carry the accepted commit to the merge and refuse a moved tip with a retry instruction.

## Evidence

## Cost
<!-- friction: what it cost (time, files read, tokens). defect: what breaks, for whom.
     follow-up: what is missing without this work, and for whom. -->

## Suggestion
