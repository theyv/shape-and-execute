---
title: Workers add tests only for spec behavior or defects in normal use
type: business
status: proposed          # proposed | accepted | rejected | superseded
date: 2026-12-11
source: 2026-12-11-1701--verify-a-commit-once-and-cap-fix-job-reg
applies-to: [skills/shape-and-execute/references/roles/worker.md, skills/shape-and-execute/references/roles/reviewer.md]
revisit-when: real regressions slip through that a dropped test would have caught
---

# Workers add tests only for spec behavior or defects in normal use

## Context
Fix jobs added one regression test per review finding, most for old saved state the project no
longer supports. Suites grew with every review round. The owner judged that many tests "were
added for extreme edge cases that never happen".

## Decision
Every worker, fix jobs included, adds a test only when it protects behavior from the spec or a
defect that can hit a user in normal use under the Project Stakes: one per defect class, best as a
new case in an existing test, none for a finding graded beyond Project Stakes. The project's own
test rules win. A reviewer's suggested fix does not ask for a new test unless the missing test is
itself the defect.

## Why
Tests cost run time and maintenance on every later task. A test per finding grows the suite
without protecting anything the user needs.

## Rejected options
- A fixed cap on new tests per job: a large task can need many tests; the owner wanted judgement,
  not a number.
- A rule only for fix jobs: ordinary jobs would grow a trimmed suite again.
- Reviewers flag needless tests as findings: more review rounds, the opposite of the goal.

## Consequences
Coverage of rare edge cases drops on purpose. A reviewer may still ask for a test when important
behavior has none.
