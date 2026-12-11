---
status: done
summary: sae status (with and without a task) asks the owner about template Project Stakes labels a profile section lacks.
validation: pass
changes: made
resolved: []
---

# Result: STAKES-MISSING-LINE

## Validation evidence
- `python3 tests/run.py test_stakes test_viewer_surfaces`: 63 tests OK.
- `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish`: OK.
- Sandbox: `main`'s old profile (five lines, no `Backward compatibility` line) makes `sae status` print the question below; this task's current profile (with the line) prints no question. Tests in `tests/test_stakes.py` `MissingLineTests` cover: old five-line profile (with and without a task), several missing labels, empty label silences it and the dispatch block is unchanged, label with value or comment, case and curly apostrophe, "not set" / free-form / AGENTS.md / CLAUDE.md get no question, all-empty labels give only the existing question, read-only.

The printed question for a profile with the five old lines:

```
Question for the owner: Project Stakes lack a line (Project Stakes section of <repo>/.tasks/repo/profile.md)
The section uses the profile template's lines; these are missing:
  - Backward compatibility: must old saved data, formats and configs keep working after a change? If not, what must still hold?
Ask the owner, with your draft from AGENTS.md, CLAUDE.md and the README, and write the answer to
the profile. If the owner has nothing to add, write the label with no value (for example
`- Backward compatibility:`) to skip it; the question is then not asked again.
```

## Decisions taken
- [agent] The question is built in `stakes.missing_text` from `section_text` (comments stripped), so `- Label: <!-- hint -->` counts as present, like an empty label. `LABEL_MEANING` holds the one-line meanings; the existing `ask_text`/`LABELS` texts are untouched.
- [agent] The JSON `stakes` object of `sae status` is unchanged (no new key), so existing consumers and tests see the same shape.
- [agent] With several missing labels the question says "lack lines" and the skip example names the first missing label.

## Risks
- shape.md already relays "every question `sae status` prints"; the new question's wording ("Ask the owner, with your draft...") matches that instruction (see PROMPT-TEXT result "Contradictions"), no prompt text was edited here.
