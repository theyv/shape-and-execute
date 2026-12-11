---
id: STAKES-MISSING-LINE
covers: [STAKES-MISSING-LINE]
verify:
  - python3 tests/run.py test_stakes test_viewer_surfaces
  - python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish
scope:
  - skills/shape-and-execute/scripts/sae_lib/stakes.py
  - skills/shape-and-execute/scripts/sae_lib/progress.py
  - tests/test_stakes.py
  - tests/saetest.py
---

# STAKES-MISSING-LINE: sae status asks about Project Stakes lines a profile lacks

## Objective
Make `sae status`, with and without a task, ask the owner about every template label that a
labelled Project Stakes section of the profile lacks, until the owner writes it.

## Inputs
- `specs.md` [STAKES-MISSING-LINE], [EDGE-STAKES-FREEFORM], [DECISION-MISSING-LINE].
- `stakes.LABELS` and the stakes question as `PROMPT-TEXT` left them (six labels; read its
  result's "Contradictions").
- `stakes.find_stakes`, `_LABEL_ONLY`, `ask_text`; `progress.py` where `sae status` prints the
  stakes line and the "not set" question (with a task and without).

## Scope
- The question appears only when the stakes come from the profile and the section has at least
  one template label line. It names each missing label with its one-line meaning and says: write
  the answer to the profile, or write the label with no value to skip it.
- A label line with no value counts as present, and its empty line still stays out of dispatch
  prompts.
- No question for a "not set" profile, free-form stakes, or stakes from AGENTS.md or CLAUDE.md.
  While the stakes are not set at all, only the existing question appears.
- `sae status` stays read-only. Tests in `test_stakes.py` for every acceptance item.

## Boundaries
- Do not change the stakes texts, labels or model answer (`PROMPT-TEXT`), nor the viewer.
- No config flag and no doctor check ([DECISION-MISSING-LINE]).

## Expected output
Code and tests; in the result, the printed question as it reads for a profile with the five old
lines.

## Validation
- [ ] In a sandbox, a copy of this repository's old Project Stakes (the five lines from `main`)
      makes `sae status` ask about `Backward compatibility`; the current profile does not.
