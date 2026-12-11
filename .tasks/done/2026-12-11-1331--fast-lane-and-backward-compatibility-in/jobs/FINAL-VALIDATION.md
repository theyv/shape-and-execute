---
id: FINAL-VALIDATION
covers: [LANE-SETTING, LANE-REVIEW-POINTS, APPROVE-BOTH, FAST-MODE-FILE, FAST-CHECK-QUIET, FAST-ENTRY, FAST-JOB-REVIEW-NOTICE, VIEWER-FAST-MARK, STAKES-BACKCOMPAT-LINE, STAKES-MISSING-LINE, STAKES-OWN-PROFILE, DOCS-README]
verify:
  - python3 tests/run.py
---

# FINAL-VALIDATION: Full suite and every acceptance item

## Objective
Confirm on the task branch that the full suite passes and that every acceptance item in
`specs.md` holds.

## Inputs
- `specs.md` "Requirements" (each acceptance list) and "Rules and edge cases".
- `brief.md` "Invariants".
- The results of `PROMPT-TEXT` (its "Contradictions"), `LANE-CLI` (notice text, how "first job"
  is derived) and `STAKES-MISSING-LINE`.

## Scope
- Run the full suite once.
- Walk every acceptance item; for each, name the test that covers it or check it by hand in a
  sandbox repository.
- End to end in a sandbox: a fast-lane task from `sae new --fast` through inline jobs,
  `sae approve <task> spec plan`, `sae start` and two dispatches (notice only on the first); a
  second task where the owner asks for the review at the one stop and the path in fast.md
  (plan review point on, spec approval, REVIEW-PLAN, plan approval, start) works as written; a
  third task with `review=spec,integration` set before the one stop, through REVIEW-SPEC dispatch
  and collect, the approval fast.md names, `sae start` and the first dispatch. A review result
  you write yourself stands in for the reviewer.
- Read SKILL.md and fast.md alone (and execute.md "Start" where fast.md points to it), as a fresh
  orchestrator would: every command fast.md names exists with the flags it uses, and nothing
  points to a step that `sae` refuses. On the no-review path, nothing between the owner's "ok"
  and the first dispatch waits for the owner, and every execute.md "Start" step (interaction
  rules, no-git offer, the uncommitted-changes warning, the start card) is done or pointed to.
- Full-flow intake with a profile that has the five old Project Stakes lines: `sae status` prints
  the missing-line question, and shape.md's intake tells the orchestrator to relay it.
- A full-flow task: settings card, approvals and viewer unchanged.
- `specs.md` `## Amendments` (AMEND-1): SKILL.md alone says what the fast lane is and when to
  propose it; shape.md judges by it; `sae new --fast` and a switch to `lane=fast` print the
  entry message (both variants: `plan` review point off and on); no text asks for switch
  messages in English.
- The integration fixes: `sae check` for a fast-lane task in `shaping` fails on a job graph the
  combined approval refuses, also with zero jobs; a switch to `lane=fast` removes a pending
  `REVIEW-SPEC`.

## Boundaries
- Read-only: no fixes. A gap is a failed check in your result, with evidence.

## Expected output
A result with the suite outcome and a table: requirement, acceptance item, evidence (test name or
sandbox command and output).

## Validation
- [ ] Every acceptance item has evidence or a stated failure.
