---
target: integration
verdict: pass-with-notes
---

# Review: REVIEW-INTEGRATION

## Findings

### 1. A fix job is treated as a writer of its own fixes — minor
**Evidence:** `skills/shape-and-execute/scripts/sae_lib/routing.py:121-134` (`writer_for_fixes`). `common.py:38` defines `WRITER_KINDS = ("implementation", "integration")`. Fix jobs are added with `--kind implementation --fix-of …`, so `writer_for_fixes(task, "FIX")` returns `"FIX"`. `server.py:310-321` then puts `fix_writers["FIX"] = "FIX"`. `task-views.js:29-30,146,344,590` show a "Fixes of FIX" section on the fix's own node. `canFixOvr` does not check status, so this happens even on a running or done fix.
**Breaks:** [VIEWER-FIX-OVERRIDE] limits the fixes section to "a writer and … its job review". The owner sees a control that promises a routing change and then does nothing.
**Expected:** Clicking a fix job, or a fix of an integration review, offers only that fix's own override ("Run it on"). `sae job override <task> FIX --fixes …` is refused, as for any other non-writer.
**Actual:** The popover on a fix offers a writer rule keyed by the fix's own ID. Saving it says "Saved. Applies from the next dispatch." The rule never applies, because new fixes point to the original writer through `fix_target`. The CLI accepts the same dead rule silently.
**Also in:** Fixes of integration review rounds (kind `implementation`, `fix_of` = the review) hit the same branch.
**Suggested fix:** In `writer_for_fixes`, return `None` when `job.get("fix_of")` is set. Add a viewer-data assertion to `test_writer_and_review_share_one_rule_with_independent_optional_pins` that `"FIX"` is not in `fix_writers`.

## Notes

- Every requirement in the spec is implemented and tested. That covers inheritance from the writer's latest attempt (including a resume on the other harness), the orchestrator default before the first dispatch and for integration fixes, and the precedence single-fix override > writer rule > Task Fix provider > inheritance. The save-time harness binding and a `--harness` flag that leaves the saved override intact are covered too. So are the Settings scopes and copy-at-creation, provenance in the ready line, card, dispatch output and attempt record, and viewer/CLI/external attribution. The tests in `tests/test_routing.py:389-660` exercise each acceptance line end to end.
- ADRs touched hold: no model names were added outside setup, `sae next` stays read-only (`setting_actor` only reads events), and sae_lib modules stay under about 1,000 lines.
- `[beyond Project Stakes]` A Task Fix provider or writer rule changed while a fix is running applies when that fix is resumed with `sae dispatch --resume`. The resumed fix can switch harness. This matches how task routing edits already affect resumes, so it is consistent today. Pinning a running fix's harness to its first attempt would be a new rule the spec does not ask for.
- `[beyond Project Stakes]` When a single-fix override exists, `routed` (the "Routing:" line in the popover) uses the writer rule's harness but not its model or effort pins. That line is for display only, so it can show a pair the writer rule would not pick.
