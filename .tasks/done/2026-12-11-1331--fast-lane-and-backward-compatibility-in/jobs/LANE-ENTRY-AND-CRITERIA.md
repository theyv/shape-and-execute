---
id: LANE-ENTRY-AND-CRITERIA
covers: [FAST-ENTRY, FAST-MODE-FILE, LANE-SETTING]
verify:
  - python3 tests/run.py test_fast_lane test_stakes test_viewer_surfaces test_retired_terms
scope:
  - skills/shape-and-execute/SKILL.md
  - skills/shape-and-execute/references/modes/shape.md
  - skills/shape-and-execute/references/modes/fast.md
  - skills/shape-and-execute/scripts/sae_lib/config.py
  - skills/shape-and-execute/scripts/sae_lib/lifecycle.py
  - skills/shape-and-execute/scripts/sae_lib/planning.py
  - tests/test_fast_lane.py
---

# LANE-ENTRY-AND-CRITERIA: Fast-lane criteria in SKILL.md, the entry message from sae

## Objective
Implement `AMEND-1` in `specs.md`: the fast lane is defined with short criteria in SKILL.md,
`sae` prints the entry message, and switch messages use the conversation language.

## Inputs
- `specs.md` `## Amendments` → `AMEND-1` (the whole change), and FAST-ENTRY, FAST-MODE-FILE,
  LANE-SETTING.
- `references/modes/fast.md` "When to propose it, when to leave it" and "Switch messages": the
  current criteria and the three models.
- `jobs/LANE-CLI.result.md`: where `sae new --fast` and `sae set <task> lane=fast` live, the
  hint lines they print today, and the review-point presets.

## Scope
1. **SKILL.md.** Near the mode table, a few lines: what the fast lane is (a short path for a
   small task: one conversation, a short spec, jobs written inline, one stop, then execution)
   and when to propose it (the "Propose it" and "Leave it" signals, condensed). The owner
   confirms every proposal. Keep it short: SKILL.md is loaded on every run.
2. **shape.md** intake step 6: judge the task by the SKILL.md criteria. Load fast.md only
   when you propose the fast lane, for its proposal message. Do not repeat the criteria.
3. **fast.md.** Keep the full criteria and the leave signals: a direct fast-lane request does
   not pass through shape.md. Remove the entry model; in its place, intake says to relay the
   entry message that `sae new --fast` or `sae set <task> lane=fast` prints. Change "write a
   few lines in English" to the conversation language; the models in the file stay in English.
4. **sae.** `sae new --fast` and `sae set <task> lane=fast` (a switch from `full` only, not a
   same-lane set) print the entry message: what the fast lane skips and keeps, the one stop,
   switching until plan approval. Build the skipped and kept review points from the presets,
   not from a literal list, because the text must follow the presets when they change. Plain
   prose, so the orchestrator relays it as prose. Keep the existing fast.md hint line.
5. **Tests** in `tests/test_fast_lane.py`: both commands print the message; `lane=fast` on a
   task already in the fast lane does not; the message names the review points of the preset.

## Boundaries
- Do not change the proposal or the exit message into `sae` output, because their core is a
  task-specific reason only the agent knows (AMEND-1).
- Do not touch `progress.py` status lines or `stakes.py`, because `STAKES-MISSING-LINE` changes
  them in parallel.
- Do not change execute.md or plan.md, because AMEND-1 does not affect them.

## Expected output
Commits on the job branch. The result shows the printed entry message verbatim and lists the
new SKILL.md lines.

## Validation
- [ ] A reader of SKILL.md alone can say what the fast lane is and whether a small note fits it.
- [ ] shape.md names no fast.md criteria and loads fast.md only for a proposal.
- [ ] No text tells the agent to write switch messages in English.
- [ ] The entry message changes when the preset review points change (a test).
