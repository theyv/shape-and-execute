---
id: LOOPS-A
---

# LOOPS-A: Fix loops in past sae tasks (group A)

## Objective
Find the patterns in five past sae tasks where one target needed 4 or more fix jobs, so that
the spec can settle (1) the recurrence rule and (2) the exact wording of the approach paragraph
that a fix job gets when findings recur.

## Questions
For each task of group A (Task A1 to Task A5), read the review rounds and the fix results
of the named target:

1. **Rounds.** Per review round: the blocking and major findings, each in one line (what broke,
   in generic words), and what the fix that answered it changed.
2. **Recurrence rule.** The proposed rule: in review round k >= 2, a blocking or major finding is
   recurring when its Evidence names a file that a blocking or major finding of an earlier round
   of the same target named. At which round would it fire first? List false positives (same
   file, unrelated cause) and misses (same cause, other file).
3. **Evidence field.** How often does a finding's Evidence hold a file path that a script can
   extract? Which formats occur (path:lines, several paths, a section name, prose)?
4. **Cause.** Did the recurring findings share one cause? Was it named, in which round, by whom
   (reviewer, fix worker, orchestrator, owner)? What made the loop end: a cause fix, an accepted
   round, findings set aside, the round limit, the owner?
5. **Loop kind.** Classify each loop: (a) the code patches cases of one cause; (b) the reviewer
   finds new, unrelated things each round; (c) a fix breaks something else; (d) the spec or the
   requirement is unclear or read too wide; (e) other. Give the evidence for the class.
6. **Approach paragraph.** Where a fix prompt or result shows the approach paragraph
   ("Before you patch, read the earlier review rounds ...") or an "Approach proposal": what did
   the worker answer, and did the next round show that it helped?
7. **Wording.** From this evidence: which questions or instructions in a fix prompt would have
   ended each loop earliest? Which wording would make a worker patch anyway, or over-engineer
   a fix for a loop of kind (b) or (c)? Propose a draft paragraph of at most 10 lines, and
   say which evidence supports each line.

## Already known
- The case in the task intent (`intent.md`, section Problem) is one of the tasks of group A.
  Check it against the rule; do not re-tell it.
- The current paragraph is `APPROACH_PARAGRAPH` in
  `skills/shape-and-execute/scripts/sae_lib/prompts.py`. Its trigger is `approach_check` in
  `scripts/sae_lib/park_story.py` (round count near `max-review-rounds`).
- Owner decisions so far: recurrence is detected by `sae` from file overlap, not classified by
  the reviewer; the fix worker chooses the solution freely; parking stays at the round limit.

## Limits
- The orchestrator gives the list of task folders in your prompt. They are outside this
  repository; read them, never change them.
- **This repository is public. The report must be anonymous.** Call the tasks Task A1 to
  Task A5 only. Never write a project, repository, product, client, shop, platform or person
  name, a task ID or slug, a job ID that contains a name, or a local path. Describe each domain
  in at most three generic words (for example "a web app", "an agent skill set", "a data
  connector"). Cite evidence as "Task A2, round 3, finding 1", never by file path.
  Quote at most one short generic sentence at a time.
- Read state, review results and fix results; read code only when a finding cannot be
  understood without it. Stop at the five tasks.
- Report in the template `templates/research-report.md`, one subsection per question, with a
  per-task table where it helps.

## Follow-up questions

1. **Anonymity pass.** Some descriptions carry domain words that can identify a project:
   Task A4's findings (ad and marketing terms such as insights, delivery, creative, brand,
   gateway), Task A3's "order code", and similar words elsewhere. Rewrite every finding and fix
   description with generic words only: "an item", "a record", "a metric", "a comparison",
   "an external service". Task A3 may keep the words that the task intent already uses
   (notice, groups, filing, card). Refer to the owner without a gendered pronoun ("the owner",
   "they"). Keep the structure, the counts, the rule results and the wording draft. Change
   nothing else. Rewrite the report in place; add no new section for this question.
