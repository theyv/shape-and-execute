---
status: done
summary: Enforce Cause on recurring fixes, route proposals by review eligibility, and show saved finding IDs.
validation: pass
changes: made
resolved: []
---

# Result: RECUR-FIX-LOOP-FIX-1

Commits `5959db0` and `74ec2d2`.

## Review findings

- **1 fixed.** A done fix that received the approach paragraph needs a substantive Cause even with `changes: none`. Regressions cover a disputed finding and work recorded after the fact. Both results are refused until they provide the required Cause.
- **2 fixed.** Collect shares the scheduler's integration eligibility check. Turning off integration reviews during a fix sends its proposal to the decision flow. Turning off job reviews during a job fix preserves the open review loop and its proposal pointer.
- **4 fixed.** A proposal that holds goes to Findings as major with `changes-required`, including in rounds with no Cause input. Review scope includes listed proposals and Cause sections. Evidence cites the affected code and the path from an earlier finding when applicable.
- **5 fixed.** Dispatch and resume show the saved finding IDs for default and explicit selections. The regression lets go of finding 1 and verifies that both prompts name finding 2.

## Validation evidence

- The regression checks for all four findings failed against the original code. The first focused run exposed a fixture collision between two cases. Separate sandboxes resolved it.
- `python3 tests/run.py test_review_recurrence test_recurring_fix_loop test_fix_loop_guidance test_reviews test_review_rounds_setting` passed all 54 tests.
- `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish` passed.
- `python3 tests/run.py` completed 494 tests with 3 skips. The proposal-only reviewer protocol regression also passed after the final wording edits.
- `git diff --check 23ff06e HEAD` passed. The approved approach paragraph matches the baseline exactly.

## Prompt and reference changes

Paths are relative to `skills/shape-and-execute/`.

- `scripts/sae_lib/prompts.py:279–285` renders the saved selection or an empty scope. Lines 367–372, 395–396, 400, and 416 include listed Cause sections and proposals in the scope of job and integration follow-up reviews.
- `references/roles/reviewer.md:65–83` gives sound proposals a major finding and triage verdict, retains Project Stakes grading, and tells the reviewer where to verify each Cause answer and what Evidence to cite.
- `references/roles/worker.md:35–36` leaves proposal routing to collect.
- `templates/job-result.md:27–30` names the Cause answers for disputes and fixes registered after the work was done.

## Decisions taken

- [agent] The review scope clarification also covers a late integration round after the earlier round is accepted while a fix runs. A regression verifies that this round still includes the fix's proposal.

Independent Rule Judge and Preservation checks covered the prompt edits. The final Cause wording uses the audited alternatives for a stated reason, a dispute, or a recorded fix. The updated prompt diff is ready for the owner checkpoint before final validation.
