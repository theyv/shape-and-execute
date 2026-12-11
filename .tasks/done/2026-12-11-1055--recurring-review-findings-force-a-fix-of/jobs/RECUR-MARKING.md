---
id: RECUR-MARKING
covers: [RECUR-MARK, EVIDENCE-PATHS]
verify:
  - python3 tests/run.py test_review_recurrence
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - skills/shape-and-execute/scripts/sae_lib/*.py
  - tests/test_review_recurrence.py
---

# RECUR-MARKING: Record recurrence at review collect

## Objective

Record which findings recur by file across earlier review rounds of the same target.

## Inputs

- `specs.md`, [RECUR-MARK] and [EVIDENCE-PATHS].
- Question 3 in `research/LOOPS-A.md` and `research/LOOPS-B.md`.
- `brief.md`, Invariants and Architecture facts.
- `sae_lib/reviews.py`, `graph.py`, `fix_loop.py` and `park_story.py` for current
  review collection, round enumeration and finding parsing.

## Scope

Read Evidence from the supported review formats. Normalize paths and compare
components as specified. Save deterministic marks with the collected job or
integration review round and show one line for each recurring finding. Leave a
single source of truth for the finding number, shared files and earlier round
and finding references. Share existing review parsing where it fits.

## Boundaries

Keep the current fix guidance and round-limit paths in place for this slice.
Leave prompt text, fix selection and Cause enforcement to RECUR-FIX-LOOP.
Exclude task records and paths outside the repository. Support valid historical
paths even when the file moved. Keep report and fixture content anonymous.

## Expected output

A collect path that records and reports recurrence for both review targets,
with a small regression suite for path formats and round history.

## Validation

- [ ] Cover both Evidence layouts and every format in the spec. Verify path
      suffix matching, task-record exclusions, outside paths and prose that
      contains no file path.
- [ ] Collect the anonymous round 1 finding 3 and round 2 finding 1 replay
      through the CLI. Check the stored references and collect line.
- [ ] Cover first and same-round exclusions, current and earlier severities,
      all earlier rounds, target isolation, `limit: changes`, and the same marks
      at limits 3 and 10.
