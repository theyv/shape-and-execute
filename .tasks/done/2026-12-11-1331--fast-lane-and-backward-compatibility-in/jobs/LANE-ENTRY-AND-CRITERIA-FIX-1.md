---
id: LANE-ENTRY-AND-CRITERIA-FIX-1
covers: [FAST-MODE-FILE, LANE-SETTING]
verify:
  - python3 tests/run.py test_fast_lane
scope:
  - skills/shape-and-execute/scripts/sae_lib/config.py
  - tests/test_fast_lane.py
---

# LANE-ENTRY-AND-CRITERIA-FIX-1: The entry message follows the plan review point

## Objective
Resolve finding 1 in `reviews/REVIEW-LANE-ENTRY-AND-CRITERIA.md`.

## Inputs
- `reviews/REVIEW-LANE-ENTRY-AND-CRITERIA.md`, finding 1: `Expected`, `Actual`, `Suggested fix`.
- `specs.md` `## Amendments` → AMEND-1.
- `references/modes/fast.md`, steps 6 and 7: what the owner's "ok" triggers with and without the
  `plan` review point.

## Scope
1. The one-stop sentence of the entry message depends on the `plan` review point. Off: the
   owner's "ok" starts execution. On: the "ok" starts the plan review; execution follows once
   the review is settled and the plan is approved. The wording matches fast.md steps 6–7.
2. Extend the same-call override test (`sae set <task> lane=fast review=plan,integration`) to
   check what the message says follows the owner's "ok"; keep the default case checked too.

## Boundaries
- Do not change fast.md or SKILL.md, because the finding is only in the printed message.

## Expected output
Commits on the job branch; the result shows both message variants verbatim.

## Validation
- [ ] With `plan` on, the entry message does not say that the "ok" starts execution.
