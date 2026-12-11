---
status: done
summary: Full suite passes on the integrated branch; every acceptance check traces to a test or the reviewed prompt diff, with no gaps.
validation: pass
changes: none
resolved: []
---

# Result: VALIDATE-RECUR-LOOP

## Validation evidence

- `python3 tests/run.py` on HEAD `2d3684b` (hold on RECUR-FIX-LOOP released at 13:28): 494 tests, OK, 3 skipped (the skip count matches the writers' reports). The run took 723 s instead of about 1 minute because the machine load average was above 50.
- Old park behavior: `tests/test_fix_loop_guidance.py` keeps the park-story and round-limit assertions (`test_three_rounds_paragraph_story_and_raised_limit`, `test_one_round_the_fix_after_the_park_gets_no_paragraph`, the integration variants). All pass.
- The approach paragraph in `prompts.py` (`APPROACH_PARAGRAPH`) equals the "Technical contract" text of `specs.md` exactly (compared by script). `grep` finds no `approach_check`, APPROACH-CHECK or round-count wording left in `skills/`, `tests/`, `docs/` or `README.md`.

## Acceptance trace

- [RECUR-MARK] `test_review_recurrence`: the replay (round 1 finding 3 and round 2 finding 1) at limits 3 and 10 with identical marks. A minor finding is not marked, and a major one that shares a file with a round 1 minor is. Round 1 is never marked. A `limit: changes` integration round is marked. Job and integration histories are separate (`test_integration_limited_to_changes_uses_only_integration_history`).
- [EVIDENCE-PATHS] `test_evidence_citation_formats_and_path_boundaries` covers every format, the exclusions (`.tasks/`, spec, brief, job and result files, outside paths, test names, requirement IDs). `test_suffix_matching_uses_whole_components` covers `docs/x.md` and `x.md`, and `a/x.md` against `b/x.md`.
- [APPROACH-PARAGRAPH] `test_recurring_fix_loop`: exact paragraph after the scope text, no stickiness, job and integration splits with `--findings`, `--let-go` exclusion, and a resume that keeps the first decision.
- [CAUSE-REQUIRED] A missing or empty `## Cause` exits 3 with the resume command, nothing is merged and no next round is added. "no shared cause" is accepted. Parked and failed results are not refused. A fix without the paragraph needs no Cause.
- [CAUSE-CHECK] The next round's prompt carries the Cause pointer and lists both recurring findings of a two-finding fix, plus the let-go reasons. The end-to-end test (a patched case, then a round 3 finding at the same file marked recurring, then the paragraph again) passes. The proposal notices ("next review judges it" against the decision as before) are in `test_fix_loop_guidance`.
- [TEXTS-AGREE] `worker.md`, `reviewer.md`, `execute.md` and `templates/job-result.md` carry the changes. The owner read the diff and released the hold. The agentic-systems text review is in the RECUR-FIX-LOOP result, and the FIX-1 result records the Rule Judge and Preservation checks.
- [OLD-TRIGGER-GONE] The round N - 1 fix without recurrence gets no paragraph (tested at limits 1 and 3).

## Acceptance gaps

None.

## Notes

- Two review findings were let go by the owner and are not defects here: REVIEW-RECUR-FIX-LOOP-2 finding 1 (a proposal can be stranded when a split integration round and a review setting toggle meet; a follow-up finding dated 2027-01-11 tracks it) and REVIEW-RECUR-MARKING-3 finding 1 (a prose basename in a task without Git).
- `reviewer.md` spends several short paragraphs on the Cause check, where [CAUSE-CHECK] says "one or two sentences". The owner accepted the diff at the checkpoint, so I raise no finding.
