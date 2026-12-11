---
target: plan
verdict: changes-required
---

# Review: REVIEW-PLAN

## Findings

### 1. The pending walkthrough prevents integration review from starting — blocking

**Evidence:** The plan's Integration points put the walkthrough after integration review. The job graph registers `FIRST-RUN-WALKTHROUGH` as pending and non-final, with `FIX-VIEWER` as its sole dependency. `reviews.py:316–329` refuses to create any integration round while any non-final job other than a review is pending or running.

**Breaks:** The repo profile's Owner walkthrough rule requires the walkthrough to run after the integration fixes and before final validation.

**Expected:** After both writer jobs merge, the first integration round becomes ready. Once the final integration round passes, the walkthrough runs and its hold stops final validation.

**Actual:** Waiting to run the walkthrough leaves the first integration review uncreated. Running the walkthrough to clear that condition puts it before integration review. The generated review edge on `VALIDATE` only exists once a review is created.

**Suggested fix:** Plan the walkthrough now and register it after integration review passes. At registration, wire the walkthrough into the final validation dependencies and set its hold before dispatching it. Check the sequence with `sae next` after the writers merge, after the review passes, and after the walkthrough is collected.

### 2. An incompatible pin can hide other ready jobs — major

**Evidence:** `FIX-ROUTING.md:40–52,69–76` calls for pair validation and separate ready-list checks. `progress.py:333–349` resolves every ready job inline and lets a routing error abort the full list. `control.py:178–183` already handles that error per job on a card.

**Breaks:** [FIX-OVERRIDES] requires an actionable error for the affected fix, and [FIX-TRACE] requires the ready list to show the other fixes' harnesses and sources.

**Expected:** A later routing edit can make a writer pin incompatible with its selected cell. The affected fix identifies its harness, rule and incompatible value, and the ready list still shows independent jobs. Dispatch refuses the incompatible pair before recording an attempt.

**Actual:** The plan does not assign error isolation to the ready list or test an incompatible fix alongside another ready job. Adding the expected validation error to the shared resolver can make the whole listing fail.

**Also in:** `server.py:307–316` preserves per-job errors in routing data but turns a ready-list exception into an error for the entire viewer Next view.

**Suggested fix:** Include per-fix errors in ready data and preserve the strict dispatch check. Test one incompatible fix beside a valid ready job in CLI text and structured output. In the same scenario, verify that a dispatch flag selecting the other harness can still use its table.

### 3. New cross-harness routes bypass the pre-dispatch status notice — major

**Evidence:** `launch.py:258–285` identifies jobs that will request bypass using individual job overrides and historical attempts. `FIX-ROUTING.md:38–52,69–76` adds three other ways to route a fix to a different harness without planning a check for that notice.

**Breaks:** [NO-SANDBOX-VISIBLE] in the routing and harness permissions task requires status and the viewer to tell the owner when a writer job is routed to a harness whose invocation requests bypass.

**Expected:** A pending fix routed to the other harness by inheritance, a writer rule or a Task Fix provider appears on the bypass line before its first dispatch.

**Actual:** A fix with no direct override or prior attempt is missing from that line, even though dispatch uses the other harness's bypass command.

**Also in:** `progress.py:140` emits the line in task status data. `server.py:273` feeds the same data to the viewer.

**Suggested fix:** Add the pending fix harness decision to the existing notice while preserving historical entries. Cover an inherited cross-harness fix and a provider-routed fix before their first attempts.

## Notes

None.
