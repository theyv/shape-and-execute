---
status: done
summary: All five REVIEW-PROMPT-TEXT findings fixed in fast.md, SKILL.md and README.md (commit 650871a)
validation: pass
changes: made
resolved: []
---

# Result: PROMPT-TEXT-FIX-1

## Validation evidence
- `test -f skills/shape-and-execute/references/modes/fast.md`: ok.
- `python3 tests/run.py test_stakes test_viewer_surfaces test_retired_terms`: 58 tests OK.
- `git diff --check`: clean.
- Walkthrough of fast.md:
  - New task / `shaping` after a reset, `plan` off: "ok" → step 7 → `sae approve <task> spec plan`. "yes" → `sae set review=…,plan`, `sae approve spec`, check, REVIEW-PLAN, `sae approve plan`.
  - `planning` with the spec approved: step 5 skips REVIEW-SPEC. "ok" → `sae approve <task> plan`. "yes" → add `plan`, skip `approve spec`, then REVIEW-PLAN and `approve plan`.
  - `plan` review point already on: no review question. "ok" takes the review path without `sae set`. Only reviews not yet collected run.
- SKILL.md rows now exclude each other. Fast: a fast-lane request, or `lane=fast` before plan approval. Shape: `shaping`, not `lane=fast`. Plan: `planning`, not `lane=fast`, before plan approval. Execute: plan approved or `executing`.
- grep: no text says the lane can change after plan approval, and none promises a worktree per job. README lines 74 and 177 describe parallel jobs only, which is accurate.

## Decisions taken
- [agent] Finding 1: step 6 picks the review path, and step 7 item 1 picks between the combined and the plan-only approval. Both read the state from `sae status`, so steps 5 and 6 agree.
- [agent] Finding 2: one "Changes" rule covers both owner changes and accepted spec-review findings. It updates intent, spec and the affected jobs, runs `sae check`, and asks again when what the owner saw changed. fast.md no longer points to shape.md for spec-review handling.
- [agent] Finding 3: fast.md defines "Run an agent job" once, after Intake. Research, REVIEW-SPEC and REVIEW-PLAN refer to it. It is stated inline, not as a pointer to execute.md, so fast.md stays self-sufficient up to approval.
- [agent] Finding 5: the switch copy now reads "a fresh worker per job" and does not mention workspaces. fast.md already says execution follows execute.md.
