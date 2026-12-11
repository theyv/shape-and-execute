---
title: Job verification runs once per commit and sae records it
type: architecture
status: proposed          # proposed | accepted | rejected | superseded
date: 2026-12-11
source: 2026-12-11-1701--verify-a-commit-once-and-cap-fix-job-reg
applies-to: [skills/shape-and-execute/scripts/sae_lib/reviews.py, skills/shape-and-execute/references/roles/worker.md, skills/shape-and-execute/references/roles/integration-worker.md]
revisit-when: verify commands become cheap enough that a re-run costs nothing
---

# Job verification runs once per commit and sae records it

## Context
A worker ran its verify commands, then `sae collect` ran them again on the same commit. In one
task in another project the full suite ran four times for one result and took most of an hour.

## Decision
Workers run verify only through `sae verify`. `sae` writes a verify record: HEAD at start and end,
clean worktree (changes under `.tasks/` do not count), the ordered command list and the outcome.
Every verify run writes one, also in collect, and only the latest counts. Collect skips the re-run
when the latest record is a pass that matches HEAD, a clean worktree and the command list now.
A per-job guard refuses a second concurrent run; an interrupted run stops its whole process group.

## Why
A worker's own claim in its result is not a reliable record; a record that `sae` writes is. The
owner asked for the simplest version that is correct, without overkill: "only the latest record
counts" replaces attempt numbers and special cases.

## Rejected options
- The worker writes the verified commit in its result frontmatter: a claim, not evidence.
- Collect always re-runs (the old behavior): the repetition cost most of the time.
- The worker never runs verify, only collect: the worker learns of a failure only after a resume.
- Ignoring a dirty worktree: uncommitted code would pass unchecked.

## Consequences
A worker that skips `sae verify` still works: collect re-runs as before. `collect --reverify`
forces a run.
