---
id: PROMPT-TEXT-FIX-1
covers: [FAST-MODE-FILE, FAST-ENTRY, LANE-SETTING, DOCS-README]
verify:
  - test -f skills/shape-and-execute/references/modes/fast.md
  - python3 tests/run.py test_stakes test_viewer_surfaces test_retired_terms
scope:
  - skills/shape-and-execute/references/modes/fast.md
  - skills/shape-and-execute/SKILL.md
  - README.md
---

# PROMPT-TEXT-FIX-1: Fix the five findings of REVIEW-PROMPT-TEXT

## Objective
Change fast.md, SKILL.md and README.md so that all five findings in
`reviews/REVIEW-PROMPT-TEXT.md` are resolved.

## Inputs
- `reviews/REVIEW-PROMPT-TEXT.md` (this task folder): findings 1–5. Read each `Expected`,
  `Actual` and `Also in`.
- `jobs/PROMPT-TEXT.md` and `jobs/PROMPT-TEXT.result.md`: the original job and what it did.
- `specs.md`: FAST-MODE-FILE, FAST-ENTRY, DECISION-ONE-STOP, LANE-SETTING.
- `brief.md` "How": the fixed `sae` interfaces (the combined approval, the `lane` setting).
- `references/modes/execute.md`, Loop steps 2–3: the existing dispatch and collect procedure,
  including `COMMAND` jobs.

## Scope
1. **Finding 1 (approval path).** fast.md picks the approval call from the recorded approvals
   and the current review points (`sae status` shows both): spec already approved → run only
   the outstanding reviews, then approve only the plan; the `plan` review point already on →
   the "ok" takes the review path; the combined `sae approve <task> spec plan` only when both
   gates are open and the `plan` review point is off. Add `plan` to the review points only when
   the owner asks for it and it is off. Steps 5 and 6 must not give conflicting instructions.
2. **Finding 2 (spec review changes jobs).** When the owner accepts a spec-review finding that
   changes a requirement, fast.md updates the intent, the spec and every affected inline job,
   then shows the revised summary and asks for approval again when the change alters what the
   owner saw.
3. **Finding 3 (dispatch and collect).** fast.md states the dispatch-and-collect procedure once:
   run `sae dispatch`, spawn a subagent with the printed PROMPT, MODEL and EFFORT, or run the
   printed COMMAND in the background when one is printed; then `sae collect <task> <ID>`.
   Research and both reviews use it. A pointer to execute.md Loop steps 2–3 is fine if it keeps
   fast.md shorter; a fast-lane run must still reach approval from fast.md and that pointer alone.
4. **Finding 4 (router).** The SKILL.md mode table rows are mutually exclusive, or state their
   precedence: a direct fast-lane request, or a `lane=fast` task before plan approval → fast.md;
   an approved plan → execute.md; other tasks in `shaping` / `planning` → shape.md / plan.md.
5. **Finding 5 (switch copy).** The entry message says the owner can switch lanes until plan
   approval, not "at any time". The proposal describes what is kept as "a fresh worker per job",
   with workspace handling following the normal execution rules; it does not promise a separate
   worktree per job. **Also in:** `README.md` (the line that promises a separate worktree for
   each worker) — fix it there too.

## Boundaries
- Do not change `sae` code: the combined approval and its refusal rules belong to `LANE-CLI`,
  which runs in parallel, because the plan keeps code and text in separate jobs.
- Do not change execute.md, plan.md or shape.md, because no finding needs it and the owner reads
  a small prompt diff at the hold.
- Do not grow fast.md beyond what the five findings need, because the Project Stakes ask that
  every prompt line earns its place.

## Expected output
Commits on the PROMPT-TEXT job branch. The result lists, per finding, what changed and where.
If a finding turns out wrong on the evidence, list it under `## Disputed findings` with the
reason instead of implementing it.

## Validation
- [ ] Walk fast.md for four starting states: new task; `shaping` after a session reset;
      `planning` with the spec approved; `plan` review point already on. Each reaches the
      first dispatch with commands that `brief.md` "How" says `sae` accepts in that state.
- [ ] No mode-table row in SKILL.md matches a task that another row also matches, unless the
      precedence is stated.
- [ ] No text says the lane can change after plan approval, or promises a worktree per job.
