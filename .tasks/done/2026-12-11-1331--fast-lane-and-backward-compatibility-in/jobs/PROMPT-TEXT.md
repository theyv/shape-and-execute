---
id: PROMPT-TEXT
covers: [FAST-MODE-FILE, FAST-ENTRY, STAKES-BACKCOMPAT-LINE, STAKES-OWN-PROFILE, DOCS-README]
verify:
  - test -f skills/shape-and-execute/references/modes/fast.md
  - python3 tests/run.py test_stakes test_viewer_surfaces test_retired_terms
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - skills/shape-and-execute/references/modes/fast.md
  - skills/shape-and-execute/references/modes/shape.md
  - skills/shape-and-execute/SKILL.md
  - skills/shape-and-execute/templates/repo/profile.md
  - skills/shape-and-execute/scripts/sae_lib/stakes.py
  - skills/shape-and-execute/scripts/sae_lib/server.py
  - skills/shape-and-execute/assets/viewer/settings.js
  - README.md
  - .tasks/repo/profile.md
  - tests/test_stakes.py
  - tests/test_viewer_surfaces.py
---

# PROMPT-TEXT: The fast-lane mode file, its pointers, the sixth Project Stakes line, and README

## Objective
Write every text of this task: `references/modes/fast.md`, its pointers in SKILL.md and shape.md,
the `Backward compatibility` line on every Project Stakes surface and in this repository's
profile, and the README.

## Inputs
- `specs.md` [FAST-MODE-FILE], [FAST-ENTRY], [STAKES-BACKCOMPAT-LINE], [STAKES-OWN-PROFILE],
  [DOCS-README], [EDGE-LANE-EXIT-AFTER-JOBS], and the Decisions section.
- `intent.md` Part A "Decisions from grilling" (2026-11-03 criteria wording and sample switch
  messages; 2026-12-11 decisions) and Part B.
- `brief.md` "How": the command names and the dispatch notice are fixed there.
- Current texts: `SKILL.md` (mode table), `references/modes/shape.md` (intake, the Project Stakes
  question, how REVIEW-SPEC is run and its findings handled), `plan.md`, `execute.md` (Start and
  Loop: fast.md hands off to the Loop), `references/grill.md`,
  `references/interaction-modes.md`, `templates/specs.md`, `templates/job.md`.
- Project Stakes texts: `templates/repo/profile.md`; `scripts/sae_lib/stakes.py` (`LABELS`,
  `ASK_EXAMPLE`, `ask_text`); `assets/viewer/settings.js` (the `stakes` help string);
  `server.stakes_data` (draft from `LABELS`; docstring says "five").

## Scope
- `references/modes/fast.md`, lean (every line earns its place): the criteria to propose and to
  leave; the flow from intake to `sae start` with every `sae` command it needs; what intake still
  does (viewer link, settings card, the Project Stakes question when `sae status` prints one);
  optional research; the short spec (every task gets a spec); jobs written inline with no planner
  and no `plan.md` for one or two jobs; the one stop and its review question, both answers; the
  switch messages in the agreed frame; leaving with `sae set <task> lane=full`.
- fast.md and the current review points: the default answers assume `integration` only. Before
  the one stop, fast.md has the orchestrator read the review points (`sae status`). A spec review
  the owner turned on runs before the one stop (dispatch, collect, findings handled as shape.md
  does; point to shape.md rather than copy it). A `plan` point already on means the "yes" path
  without asking. `sae approve <task> spec plan` is used only while the `plan` point is off.
- fast.md and execute.md "Start": fast.md runs `sae start` itself, so it owns what Start does
  before it. Every Start step is done or pointed to: the interaction rules
  (`interaction-modes.md`) are loaded before the first dispatch; the no-git offer, when it
  applies, is asked within the one stop, so it adds no stop; the uncommitted-changes warning
  that `sae start` prints is passed on to the owner; the start card is shown without waiting.
  Point to execute.md "Start" for the wording of the no-git offer instead of copying it.
- SKILL.md mode table: a row that sends a fast-lane task in `shaping` or `planning` to fast.md.
  shape.md: the proposal at intake in at most three lines, pointing to fast.md. Also widen the
  existing Project Stakes item of shape.md "First round": relay any Project Stakes question that
  `sae status` prints (stakes not set, or template lines missing, [STAKES-MISSING-LINE]), and
  follow what it says for the answer and a skip. `STAKES-MISSING-LINE` builds that question later;
  word the instruction so it holds for both.
- Project Stakes line `Backward compatibility:` right after `Acceptable breakage:`, optional, with
  the approved help question and model answer, and the new `Don't build` model line, in: the
  template (its example comment and its label line with help comment), `stakes.LABELS`,
  `ASK_EXAMPLE` and `ask_text` (six bullets; the new one marked optional; an answer of "None"
  still names what must hold), the viewer help string ("six short lines", same example), and the
  server docstring.
- This repository's `.tasks/repo/profile.md`: the two approved lines from [STAKES-OWN-PROFILE].
- README: the fast lane (how to ask for it or `--fast`, what it skips and keeps) and the six
  Project Stakes lines.
- Update the existing tests in `test_stakes.py` and `test_viewer_surfaces.py` that count or
  compare the five lines.

## Boundaries
- Do not change execute.md, plan.md, reviewer.md or other role files.
- No `sae` logic: the lane setting, `sae approve <task> spec plan` and the dispatch notice are
  `LANE-CLI`; the missing-line question is `STAKES-MISSING-LINE`. Only the stakes texts and the
  `LABELS` entry are yours in Python.
- Do not edit `assets/viewer/app.css` or `settings.css` (`brief.md` "Constraints").

## Expected output
The files above, and in the result: a "Contradictions" list of CLI help or `sae` output that
disagrees with the new text (for `LANE-CLI` and the final validation to check).

## Validation
- [ ] Reading only SKILL.md and fast.md (and execute.md "Start" where fast.md points to it), you
      can name every step and `sae` command from a new note to the first `sae dispatch` for: a
      no-review fast-lane task, one where the owner asks for a review at the one stop, and one
      where the owner turned the spec review on (`review=spec,integration`).
- [ ] On the no-review path, nothing between the owner's "ok" and the first `sae dispatch` waits
      for the owner; the no-git offer and the interaction rules are not skipped.
- [ ] shape.md's intake relays a missing-line question as well as the "not set" one.
- [ ] fast.md never lets the agent switch lanes alone; proposal and exit wait for the owner.
- [ ] Template, stakes question and viewer help: six lines, same order, same model answer.
- [ ] `sae status` in a sandbox repo without stakes prints the six-bullet question.
