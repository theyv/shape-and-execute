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
- Two warnings remain on purpose: the scopes of PROMPT-TEXT and LANE-CLI overlap, and so do the
  scopes of LANE-CLI and STAKES-MISSING-LINE. Each shared file (`settings.js`, `server.py`,
  `progress.py`, `saetest.py`) gets changes in different hunks. The trivial conflicts are
  accepted in `plan.md` "Hot files".
- Every requirement is covered by a writer job and by FINAL-VALIDATION. The two edge cases are not
  requirement IDs, so they are not in `covers`. They are in the Inputs of LANE-CLI and
  STAKES-MISSING-LINE.

## Decisions taken
- [agent] Prompt text, README, this repository's profile, and the stakes texts that `sae` and the
  viewer show are all in one job, PROMPT-TEXT, with a hold after it. Reason: the AGENTS.md
  prompt-text rule, and the template, the stakes question and the viewer help must match.
- [agent] The viewer mark is part of LANE-CLI, as one vertical slice on the `lane` key.
- [agent] The interfaces are fixed in `brief.md` "How" so that PROMPT-TEXT and LANE-CLI can run
  in parallel: the commands, the `lane` key, a job-review notice printed by `sae dispatch`, and
  hints that point to fast.md.
- [agent] `sae approve <task> spec plan` refuses when the `plan` review point is on. In that case
  the one-stop "yes" path uses the two single approvals.
- [agent] No job edits `assets/viewer/app.css` or `settings.css`, because the home checkout has
  uncommitted owner edits in both files.

## Risks
- If the owner rewrites fast.md or a command name at the PROMPT-TEXT hold, LANE-CLI may need a fix
  job. See `plan.md` "Risks and adaptation triggers".
