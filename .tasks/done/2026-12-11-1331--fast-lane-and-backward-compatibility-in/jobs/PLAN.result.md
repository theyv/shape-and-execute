---
status: done
summary: PROMPT-TEXT (hold after) ∥ LANE-CLI; STAKES-MISSING-LINE after PROMPT-TEXT; FINAL-VALIDATION (--final) after all three
validation: pass
changes: made
resolved: []
---

# Result: PLAN

## Validation evidence
- `sae check 2026-12-11-1331--fast-lane-and-backward-compatibility-in`: exit 0, no errors.
- Two warnings remain on purpose: PROMPT-TEXT and LANE-CLI have overlapping scopes, and so do
  LANE-CLI and STAKES-MISSING-LINE. The shared files (`settings.js`, `server.py`, `progress.py`,
  `saetest.py`) change in different hunks. `plan.md` "Hot files" accepts these trivial conflicts.
- Every requirement is covered by a writer job and by FINAL-VALIDATION. The edge cases sit in
  the Inputs of LANE-CLI and STAKES-MISSING-LINE.
- The topology and the job registrations did not change in this round. Only the job files,
  `brief.md` and `plan.md` changed.
- I checked each REVIEW-PLAN finding against the spec and the code, and all four hold:
  1. execute.md "Start" steps 2, 4 and 5 (interaction rules, the no-git offer, the
     uncommitted-changes warning) were skipped by a hand-off to the Loop. PROMPT-TEXT now owns
     these steps in fast.md, done there or pointed to.
  2. `cmd_approve` refuses while a review is due and not collected. PROMPT-TEXT now makes fast.md
     read the current review points before the one stop. LANE-CLI tests a fast-lane task with
     `review=spec,integration` through collection and the combined approval. FINAL-VALIDATION
     runs it end to end.
  3. `graph.check_lint` runs only the spec lint in `shaping`. LANE-CLI now requires one shared
     plan-phase check for both forms of plan approval. It adds a regression test with a valid
     spec and a nonempty invalid plan, which checks that no approval and no approval event are
     written.
  4. shape.md "First round" relays only the "not set" question. PROMPT-TEXT now widens that
     item to cover any Project Stakes question that `sae status` prints. FINAL-VALIDATION checks
     a five-line profile through full-flow intake.

## Decisions taken
- [agent] Prompt text, README, this repository's profile and the stakes texts that `sae` and the
  viewer show stay in one job, PROMPT-TEXT, with a hold after it. Reason: the AGENTS.md
  prompt-text rule.
- [agent] The no-git offer of execute.md "Start" is asked inside the one stop. That keeps "no
  further owner response after the ok" true in a repository without git too.
- [agent] fast.md points to shape.md for running REVIEW-SPEC and to execute.md "Start" for the
  no-git wording, instead of copying them, so the texts cannot drift.
- [agent] `sae approve <task> spec plan` is used only while the `plan` review point is off. When it
  is on, the path uses the two single approvals.
- [agent] No job edits `assets/viewer/app.css` or `settings.css`: both files have uncommitted
  owner edits.

## Risks
- If the owner rewrites fast.md or a command name at the PROMPT-TEXT hold, LANE-CLI may need a fix
  job (`plan.md` "Risks and adaptation triggers").
- The combined approval's plan check runs in `shaping` for the first time. If `lint_plan` or
  `due_reviews` assume the `planning` phase, LANE-CLI must adapt them; its regression test
  catches a partial record.
