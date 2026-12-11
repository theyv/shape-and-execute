---
status: done
summary: Fixes of recurring findings get the approved paragraph, must write a Cause section, and the next review judges it; the round-count trigger is gone.
validation: pass
changes: made
resolved: []
---

# Result: RECUR-FIX-LOOP

Commits `caeb874` (mechanism, texts, tests) and `c3e4340` (the text review's fixes).

## Validation evidence

- `python3 tests/run.py test_review_recurrence test_recurring_fix_loop test_fix_loop_guidance test_reviews test_review_rounds_setting`: 48 tests OK.
- `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish`: OK.
- Full suite `python3 tests/run.py`: 488 tests OK (3 skipped) at `caeb874`. After the text fixes in `c3e4340`, the five verify modules and test_retired_terms, test_resolves, test_dispatch_pointers, test_fix_loop_exits and test_integration_fixes were rerun: all OK.
- New module `tests/test_recurring_fix_loop.py` covers each check in the job file:
  - [APPROACH-PARAGRAPH]: the replayed case gets the exact contract text, filled in, after the `Job file` pointer and the `Fixes job …` line. The prompt also lists the earlier review and the fix result that answered it. Round 3 without recurrence gets no paragraph (not sticky).
  - Splits: a job review split (`--fix-of CORE --findings 1` / `#2`) and an integration split (`--fix-of REVIEW-INTEGRATION-2 --findings 2` / `1`). Both jobs are registered before either is collected, and the next round is added only after the second. `--findings` with an unknown number, or on a fix that answers no round, is refused.
  - Let-go: a recurring finding let go is left out of the default selection, and the fix gets no paragraph. A resume after a later let-go keeps the first dispatch's paragraph and selection.
  - [CAUSE-REQUIRED]: a missing or comment-only `## Cause` exits 3 with the resume command. The fix job state is unchanged, CORE is unmerged and no next round is added. A resume, then "no shared cause: …", collects. Parked, failed and `changes: none` (recorded after the fact) results are not refused.
  - [CAUSE-CHECK]: the next round lists the Cause pointer with both recurring findings of a fix that diagnosed one, plus the let-go reasons.
  - End to end (CLI): a "no shared cause" patch, then a round 3 finding at the same file that is marked recurring and changes-required. Its fix gets the paragraph again, with both earlier fix results.
- `tests/test_fix_loop_guidance.py`: the old paragraph tests are replaced by the same flows under the new rule (no paragraph at round N - 1 without recurrence, at limits 1 and 3). The proposal notice is checked for: a fix of a review round, an integration fix, an ordinary writer with a job review (the "next review judges" notice, plus a pointer in REVIEW-CORE), and an ordinary writer with only an integration review (the decision notice, as before). The park-story and round-limit assertions are unchanged and pass.
- `grep -rn "approach_check|APPROACH-CHECK|INTEGRATION_LABEL"` over skills/, tests/ and docs/ finds nothing. No skill text describes the round-count trigger.

## Agentic-systems text review

A separate reviewer (opus, medium effort) used the agentic-systems guidelines on the diff of worker.md, reviewer.md, execute.md, job-result.md, README, and the prompt strings in prompts.py, park_story.py and fix_answers.py. It found 11 items; I applied 9 in `c3e4340`:
- job-result.md and worker.md named the "approach paragraph", a label the worker never sees. The template now says "when your prompt asks for `## Cause`", and worker.md says "unless your prompt says otherwise".
- The fill-in "round 1, finding 3; round 2, finding 1 named X" bound "named" only to the last round. It is now "finding 3 of round 1 and finding 1 of round 2 named X".
- CAUSE_POINTER and the refusal message now use "finding 2" or "findings 1 and 2". The refusal says "sae collects the result only with that section".
- LET_GO_POINTER now carries only data: "Let go in triage: <round> finding <n>: <reason>". The rule lives only in reviewer.md.
- reviewer.md: "each recurring finding your prompt lists" (not "it lists") and "an Approach proposal that holds".
- execute.md: the exit-3 bullet ends with "and send the printed message". The proposal notice and execute.md say to triage that review's finding "like any other".

Not applied:
- With several recurring findings, the approved first line reads "Finding 1 and 2 repeats an area". Fixing the grammar would need a change to the owner-approved text, such as "Findings {ids} repeat", or the paragraph repeated per finding, which costs 8 points each. The owner should decide. When more than one finding recurs, the prompt adds one line per finding that maps it to its earlier findings and files.
- The Result list in worker.md does not mention `## Cause`. The template and the paragraph cover it.

The execute.md line on "smallest" and "minimal" is in the owner diff: `references/modes/execute.md`, Loop step 3.

## Decisions taken

- [agent] Each fix stores `answers = {round, selected}` at `sae job add`, and `findings` and `recurring` at its first dispatch. `answered_round` reads the stored round and falls back to the event log only for fixes added before this change. A job fix answers the target's last round only while that round is done and unaccepted changes-required. Otherwise, as for an amendment or walkthrough fix, it answers none: no paragraph and no `--findings`.
- [agent] "Recorded after the fact" ([EDGE-RECORDED-AFTER]) has no signal at dispatch, so sae cannot keep the paragraph off it. Instead, collect does not require `## Cause` from a done result that reports `changes: none`. This also lets a worker that changed nothing skip the section, for example one that disputes every recurring finding ([EDGE-DISPUTED] asks for "no shared cause: disputed"). The next review still lists those recurring findings against the missing Cause. The review should judge this trade-off.
- [agent] Finding IDs for `--findings`, let-go and the marks use the same identity: the finding's number, or its position when the review numbers none.
- [agent] A writer's own first job review now gets the Approach proposal pointer too, so collect's "the next review judges it" notice is backed by a pointer for both ordinary writers and fixes. A fix that answers no review round, and an ordinary writer with only an integration review, still get the decision notice.
- [agent] `tests/test_reviews.py` `run_writer` now writes a "no shared cause" Cause section when the dispatch prompt asks for one. `test_review_recurrence` (outside my scope) runs fixes through it and would otherwise hit the new gate.

## Risks

- `reviews.py` is at 806 lines and `prompts.py` at 502. The new logic went into a new module, `sae_lib/fix_answers.py` (about 210 lines), so no module grows near the 1,000-line limit.
