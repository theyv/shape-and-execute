---
target: integration
verdict: pass
---

# Review: REVIEW-INTEGRATION-3

## Notes

Round 2 finding 1 is resolved. The cause was using job presence to decide whether to lint the plan. `gate_lints` now runs the same plan lint as combined approval when the fast-lane spec is clean, even with zero jobs. `sae check`, `sae next`, and `sae dispatch` use that rule to determine when `REVIEW-SPEC` is due. See `skills/shape-and-execute/scripts/sae_lib/graph.py:463–476,491–529` and `skills/shape-and-execute/scripts/sae_lib/planning.py:196,239–249`.

A read-only probe confirmed that the check catches missing coverage both before any jobs exist and after the sole job is removed. It also confirmed that adding a covering job makes `REVIEW-SPEC` due. `git diff --check` passed. The test suite requires writable fixtures and was not rerun.