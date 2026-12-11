---
target: FIX-ROUTING
verdict: changes-required
---

# Review: REVIEW-FIX-ROUTING

## Findings

### 1. An incompatible fix blocks task startup — major

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/lifecycle.py:170-172,210-217`  
**Breaks:** FIX-OVERRIDES and the brief's rule that independent jobs stay visible.  
**Expected:** An approved task can start with one incompatible fix. The fix is flagged on its ready entry and dispatch refuses it.  
**Actual:** In a sandbox, save an effort-only Codex writer rule while the fix routes to a compatible model. During planning, change its task cell to a model that rejects the pinned effort. `sae start` exits 2 and leaves the task in planning with no worktree. Independent writers cannot start.  
**Suggested fix:** Let the startup preflight defer recoverable fix routing errors to the ready list. Keep strict validation at dispatch and keep the startup checks for invalid user configuration.

### 2. A Task Fix provider can save a harness with no routing — major

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/planning.py:93-108`; `skills/shape-and-execute/scripts/sae_lib/routing.py:200-203,272,330-335`  
**Breaks:** FIX-PROVIDER-SETTINGS and FIX-TRACE. One saved choice hides every ready job and the diagnostic names the wrong setting.  
**Expected:** Saving an explicit Task provider checks that its harness is configured, as Project and Global saves do. A fix whose harness later becomes unavailable still has its own ready entry and a diagnostic that names the effective fix setting.  
**Actual:** In a valid Claude-only setup, `sae set <task> fixer=codex` succeeds. With a fix and an independent writer ready, `sae next --json` exits 2 without a ready list and tells the owner to change `reviewer`. A config change can also remove the harness from an existing Task provider, writer rule or inherited writer route.  
**Suggested fix:** Reuse the provider check when the Task provider changes. Surface an unavailable fix harness as a fix-specific route error and name the chosen harness and setting.

### 3. A Global routing edit blocks a fix with two valid pins — major

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/routing.py:212-215,268-299,330-335`  
**Breaks:** FIX-OVERRIDES. The table supplies unpinned fields for a writer rule.  
**Expected:** A rule with two valid pins can dispatch without a usable cell pair. A fix missing a required table value has an error on its own ready entry.  
**Actual:** In a sandbox, save a tier-only Task cell and a writer rule with both fields pinned. Switch the selected harness to Free mode in Global routing and supply direct pairs in the Global cells. The Task cell still takes precedence, but has no free-mode pair. The resolver fails before it applies the two pins. `sae next --json` also hides the independent writer.  
**Suggested fix:** Require a cell pair only for unpinned fields on a fix. Use the same fix-specific error path when a required table value is unavailable.

### 4. A one-off harness change skips the routing exception for an invalid fix — minor

**Evidence:** `skills/shape-and-execute/scripts/sae_lib/launch.py:203-223`; `skills/shape-and-execute/scripts/sae_lib/routing.py:309-327`; `tests/test_routing.py:509-522`  
**Breaks:** The existing cross-harness dispatch exception record, documented in `WRITER-LAUNCH.result.md` under Decisions taken.  
**Expected:** A one-off dispatch on the other harness records the requested route, actual route and reason.  
**Actual:** The exception reporter returns `None` when resolving the natural fix route raises `FixRoutingError`. The attempt records the flag as its harness source, but the viewer and final report have no routing exception.  
**Suggested fix:** Use the candidate route carried by `FixRoutingError` as the requested route and assert the resulting exception in the existing one-off dispatch regression.

## Notes

- `git diff --check` passed. The focused `test_worktrees_review_verify_and_finish` test passed.
- Reproduced findings 1–3 through the CLI against temporary tasks. Verified finding 4 against the shared resolver and launch exception function.
