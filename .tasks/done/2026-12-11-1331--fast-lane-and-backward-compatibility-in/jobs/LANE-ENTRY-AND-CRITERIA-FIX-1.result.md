---
status: done
summary: The entry message's one-stop sentence now depends on the plan review point; with plan on, the ok starts the plan review, not execution
validation: pass
changes: made
resolved: []
---

# Result: LANE-ENTRY-AND-CRITERIA-FIX-1

## Validation evidence
- `python3 tests/run.py test_fast_lane`: 47 tests, OK.
- The same-call override test (`review=spec,integration`) now also checks "the owner's ok starts execution."; a new test runs `sae set <task> lane=fast review=plan,integration` and checks that the line says the ok starts the plan review and does not say "ok starts execution".
- `git diff --check`: clean.

Both variants, verbatim (the one-stop sentence):
- `plan` off (fast-lane preset): "One stop: a plain-words summary of the requirements and the jobs; the owner's ok starts execution. The owner can ask for a review before the start."
- `plan` on (`plan,integration`): "One stop: a plain-words summary of the requirements and the jobs; the owner's ok starts the plan review; execution follows once the review is settled and the plan is approved."

## Decisions taken
- [agent] Left the intro phrase "one stop, then execution" unchanged: it describes the lane in general, and the one-stop sentence right after it states the exact order. Matches fast.md steps 6–7.
