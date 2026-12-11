# Plan: Fast lane for mini tasks, and backward compatibility in Project Stakes

## Strategy
Text first, in one job with a hold after it (AGENTS.md rule on prompt text); the owner reads that
diff before anything builds on it. The fast lane's `sae` and viewer side runs alongside, because
`brief.md` "How" fixes every interface fast.md names. The lane is one vertical slice (setting →
approvals → check → dispatch notice → viewer mark) in one job. The missing-line question builds on
the six labels, so it follows the text job. One final validation runs the full suite.

**Orchestrator, before the first dispatch:**
`sae hold <task> PROMPT-TEXT --reason "owner reads the prompt diff (AGENTS.md prompt-text rule)"`.

## Jobs at a glance
- `PROMPT-TEXT` — fast.md, its pointers in SKILL.md and shape.md, the sixth stakes line on every surface, this repository's profile, README.
- `LANE-CLI` — the `lane` setting and presets, `sae approve <task> spec plan`, the quiet check, the dispatch notice, the viewer mark.
- `STAKES-MISSING-LINE` — `sae status` asks about template lines a labelled profile lacks.
- `FINAL-VALIDATION` — full suite, every acceptance item, an end-to-end fast-lane run in a sandbox.

## Parallelism
- `PROMPT-TEXT` ∥ `LANE-CLI`: the fixed interfaces in `brief.md` decouple them; shared files are
  touched in different hunks (see Hot files).
- `STAKES-MISSING-LINE` waits for `PROMPT-TEXT`: it reads `stakes.LABELS` with the new label, and
  the tests that compare template and question change there first. It may run beside `LANE-CLI`.
- Not split: the viewer mark stays in `LANE-CLI` (a few lines on the same `lane` key); all stakes
  texts stay in `PROMPT-TEXT`, so the three surfaces cannot drift apart.

## Hot files
- `references/`, `templates/`, `SKILL.md`, `README.md`, `.tasks/repo/profile.md` → `PROMPT-TEXT` only.
- `scripts/sae_lib/stakes.py` → `PROMPT-TEXT` (labels, texts), then `STAKES-MISSING-LINE` (ordered).
- `scripts/sae_lib/progress.py` → `LANE-CLI` (`cmd_dispatch`) and `STAKES-MISSING-LINE` (status
  lines): different functions, trivial conflict accepted.
- `assets/viewer/settings.js` → `PROMPT-TEXT` (`stakes` help string) and `LANE-CLI` (task settings
  card): different hunks, trivial conflict accepted.
- `scripts/sae_lib/server.py` → `PROMPT-TEXT` (a docstring), `LANE-CLI` only if it needs a field:
  trivial conflict accepted.
- `tests/saetest.py` → shared helpers; trivial conflict accepted. Each job owns its test module
  (`test_fast_lane.py`; `test_stakes.py` ordered `PROMPT-TEXT` → `STAKES-MISSING-LINE`).
- `assets/viewer/app.css`, `settings.css` → no job (uncommitted owner edits in the home checkout).

## Integration points
- fast.md (`PROMPT-TEXT`) names the commands that `LANE-CLI` builds; `PROMPT-TEXT` lists
  contradictions it sees in its result, and the integration review compares the two.
- `stakes.LABELS`: `PROMPT-TEXT` adds the label, `STAKES-MISSING-LINE` reads it.
- The missing-line question: `STAKES-MISSING-LINE` prints it; shape.md's intake
  (`PROMPT-TEXT`) relays any Project Stakes question `sae status` prints, so the wording comes
  first and holds for both questions.
- The combined approval's plan check (`LANE-CLI`) and fast.md's choice between the combined and
  the single approvals (`PROMPT-TEXT`) meet on one rule: combined only while the `plan` review
  point is off.

## Final validation
`FINAL-VALIDATION` (`--final`) runs the full suite once, after the integration review, and walks
every acceptance item, including a sandbox run of both one-stop answers, a fast-lane task with
a spec review the owner turned on, and a read-through that the no-review path reaches the first
dispatch on the one-stop "ok" alone.

## Review flags
- `PROMPT-TEXT`: hard to check with tests; fast.md is a new mode file that every fast-lane run
  follows, and the owner reads it at the hold.
- `LANE-CLI`: changes the approval gates; a mistake skips a review or blocks a start.
- Not flagged: `STAKES-MISSING-LINE` (small, read-only output, covered by tests and the
  integration review).

## Risks and adaptation triggers
- The owner rewrites fast.md or a command name at the hold: update `brief.md` "How" and add a fix
  job for `LANE-CLI` if it has already merged.
- `PROMPT-TEXT` lists a contradiction with `sae` output: give it to the closest job, or the
  integration review fix round.
- `sae` refuses a job commit to `.tasks/repo/profile.md` on the task branch: move that edit to the
  owner at finish, and record it.
- The dispatch notice cannot be derived from state without a stored field: `LANE-CLI` may add one
  and says why in its result.

## Riskiest assumptions
- [agent] The job-review notice is printed by `sae dispatch` and passed on by the orchestrator;
  fast.md and execute.md do not carry it. This keeps execute.md unchanged and works after a
  context reset.
- [agent] `sae approve <task> spec plan` refuses when the `plan` review point is on: a plan review
  can only run in `planning`, so that path uses the two single approvals, as fast.md describes.
- [agent] Next-step hints that `sae` prints for a fast-lane task point to fast.md, not plan.md; the
  spec does not say it, but plan.md would send the orchestrator to a planner.
- [agent] The Project Stakes texts that `sae` and the viewer show (labels, model answer, question,
  viewer help) count as prompt text and go into `PROMPT-TEXT`, so the owner reads them at the hold.
- [agent] `LANE-CLI` may run before the owner reads the prompt diff: it builds on the spec's fixed
  interfaces, not on fast.md's wording.
- [agent] The no-git offer of execute.md "Start" fits inside the one stop, so the spec's "no
  further owner response after the ok" holds in a repository without git too.
- [agent] The combined approval can run the plan-phase check in `shaping` without side effects
  beyond today's (the check event, a materialized review); `LANE-CLI`'s regression test checks
  that no approval and no approval event are written on refusal.
