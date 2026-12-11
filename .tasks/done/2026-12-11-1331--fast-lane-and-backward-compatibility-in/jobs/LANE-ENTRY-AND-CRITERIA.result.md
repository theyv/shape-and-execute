---
status: done
summary: SKILL.md defines the fast lane and its criteria, shape.md judges by them, fast.md relays an entry message that `sae new --fast` and a switch to `lane=fast` now print, built from the review points.
validation: pass
changes: made
resolved: []
---

# Result: LANE-ENTRY-AND-CRITERIA

Commit `92613b1` on `job/2026-12-11-1331--fast-lane-and-backward-compatibility-in/LANE-ENTRY-AND-CRITERIA`.

## Validation evidence
- `python3 tests/run.py test_fast_lane test_stakes test_viewer_surfaces test_retired_terms`: 113 tests OK.
- Smoke `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish`: OK.
- New `EntryMessageTests` in `tests/test_fast_lane.py`:
  - `sae new --fast` prints the message after the fast.md hint line, and returns it as `entry_message` in `--json`. A plain `sae new` does not print it.
  - `sae set <task> lane=fast` prints it on a switch from `full`. A second `lane=fast`, `lane=full`, or a `lane=fast`/`review=` call on a task created with `--fast` does not.
  - The skipped and kept reviews follow the review points. The preset's points (`FAST_REVIEW_POINTS`) keep only the integration review and skip spec, plan and job reviews. A different set of points changes both lists and drops the "ask for a review" sentence when `plan` is on. The command output equals the function's output for `FAST_REVIEW_POINTS`.
  - `lane=fast review=spec,integration` in one call names the owner's points.
- Validation checklist: SKILL.md alone says what the fast lane is and when to propose or leave it. shape.md step 6 points to SKILL.md and loads fast.md only for a proposal. `grep -i english` finds nothing in SKILL.md, shape.md or fast.md.

Entry message, verbatim (`<task-id>` is the real ID):

ENTRY MESSAGE FOR THE OWNER (relay it as prose, in the conversation language): the fast lane is on. It is a short path for a small task: one conversation, a short spec, jobs written inline, one stop, then execution. It skips a separate planner, the spec review, the plan review, job reviews, separate approvals of spec and plan. It keeps a spec with requirements, a fresh worker for each job, the integration review of the whole change, the decision trail in the task files. One stop: a plain-words summary of the requirements and the jobs; the owner's ok starts execution. The owner can ask for a review before the start. If something bigger shows up, the agent stops and proposes the full flow. The owner can switch lanes until the plan is approved (sae set <task-id> lane=full).

New SKILL.md lines, after "Load only the reference for the current mode.":

> **The fast lane** is a short path for a small task: one conversation, a short spec, jobs you
> write yourself, one stop, then execution. Propose it when you could hand the whole change to
> agents after one short conversation and the owner can judge it from one plain-words summary;
> two or three simple, independent jobs fit. Leave it on any of: jobs that depend on each other
> (a contract, an order, shared files); a decision only the owner can make, with a real tradeoff;
> a risky area (permissions, deleting or migrating data, a public interface); research that
> changes what the task is. The owner confirms every proposal.

## Decisions taken
- [agent] The message comes from the task's review points after the change, not from `FAST_REVIEW_POINTS` directly. The preset sets those points, so the text follows the preset. When `lane=fast` and `review=` are in the same call, the message names the points the owner set.
- [agent] The message is one line, with the header `ENTRY MESSAGE FOR THE OWNER (relay it as prose, in the conversation language)`. It matches the style of the dispatch notice from LANE-CLI. The planner, the separate approvals, the fresh workers and the decision trail are fixed text, because no preset controls them.
- [agent] fast.md: the entry model is gone. "Switch messages" now says to write proposal and exit messages in the conversation language and to relay the entry message at an entry. Intake step 1 says to relay what the command prints, as prose. The models stay in English.
- [agent] The `sae new` and `sae set` help texts now say that the commands print the entry message.
