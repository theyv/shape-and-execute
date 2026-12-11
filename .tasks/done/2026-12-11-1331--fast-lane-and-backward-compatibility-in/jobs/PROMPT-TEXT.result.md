---
status: done
summary: fast.md, its SKILL.md and shape.md pointers, the sixth Project Stakes line on every surface and in this repo's profile, README
validation: pass
changes: made
resolved: []
---

# Result: PROMPT-TEXT

## Validation evidence
- `test -f skills/shape-and-execute/references/modes/fast.md`: ok.
- `python3 tests/run.py test_stakes test_viewer_surfaces test_retired_terms`: 58 tests OK.
- Smoke `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish`: OK.
- `sae status` in a fresh sandbox repo without stakes prints the six-bullet question with the new model answer (checked by hand; also asserted in `test_stakes`).
- Tests updated: the template example now has six lines, in `stakes.LABELS` order (new assertion); the viewer help example has 7 lines (heading + six); the viewer fixture profile has six labels; new test `test_the_empty_draft_has_every_template_label`.
- Walkthrough of fast.md: no review → §1–4, §6 stop, §7 (`sae approve <task> spec plan`, interaction-modes.md, `sae start`, execute.md Loop) with no wait after "ok". "yes" → `sae set review=<points>,plan`, `sae approve spec`, `sae check`, `sae next`, dispatch/collect REVIEW-PLAN, `sae approve plan`, §7 from item 2. `review=spec,integration` → §5 runs REVIEW-SPEC before the stop, findings handled at the stop per shape.md §6. The no-git offer is part of the stop (wording pointed to execute.md "Start" step 4).

## Decisions taken
- [agent] Next-step cards for research, REVIEW-SPEC and REVIEW-PLAN inside the fast lane: "show it and continue". The owner already agreed to that work (research agreed, review point set, or "yes" at the stop), so a wait would add a stop.
- [agent] fast.md reuses roles/planner.md ("Design rules", "Outputs") for job writing instead of copying it, overriding only: no `plan.md` for one or two jobs, `brief.md` only when jobs share something, no `--review` while job reviews are off.
- [agent] The "None still names what must hold" guidance is in the template's help comment and in the stakes question (bullet 3), not in the model answer.
- [agent] The SKILL.md row covers both the owner asking for the fast lane on a new task and continuing a `lane=fast` task in `shaping`, or in `planning` before plan approval. After plan approval the existing execute.md row applies.
- [agent] README: the fast lane paragraph sits under "First run", next to the Project Stakes paragraph, which now lists the six lines.

## Contradictions (for LANE-CLI and FINAL-VALIDATION)
Current CLI help or `sae` output that disagrees with the new text:
- `sae new --help`: no `--fast` option.
- `sae set --help`: the keys list has no `lane` (`fast|full`), and no note that it is refused after plan approval.
- `sae approve --help`: usage is `task {spec,plan}` (one gate), with no `spec plan` form.
- Next-step hints after `sae approve <task> spec` on a fast-lane task still point to plan.md (brief.md "How": they should point to fast.md).
- The settings card does not show the lane yet; fast.md and SKILL.md say it does for `lane=fast`.
- `sae check` / approvals may still warn about a missing `plan.md` / "Riskiest assumptions" for 2+ jobs ([FAST-CHECK-QUIET]); fast.md tells the orchestrator to write no `plan.md`.
- shape.md "First round" now relays every Project Stakes question `sae status` prints, including the missing-line one that `STAKES-MISSING-LINE` builds; the instruction says to follow what the question says for the answer and a skip, so it holds for both.

## Risks
- fast.md "yes" path uses `sae set <task> review=<current points>,plan`; if LANE-CLI changes the lane when the review points change, that path breaks (spec says it must not).
