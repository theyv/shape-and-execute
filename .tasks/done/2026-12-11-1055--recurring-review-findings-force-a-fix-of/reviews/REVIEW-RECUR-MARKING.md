---
target: RECUR-MARKING
verdict: changes-required
---

# Review: REVIEW-RECUR-MARKING

## Findings

### 1. Qualified test names can trigger recurrence — major

**Evidence:** `review_findings.py:110–127`. A read-only probe returned `CacheTests.testRetry` as a file from both plain prose and inline code. The negative case in `test_review_recurrence.py:40–41` uses a test name with underscores, which the extension pattern rejects.

**Breaks:** EVIDENCE-PATHS requires test names to be excluded.

**Expected:** Findings that share only a test name produce no mark.

**Actual:** Two findings that cite `CacheTests.testRetry` get a recurrence mark and can trigger the Cause requirement for an unrelated fix.

**Suggested fix:** Require corroborating file evidence for ambiguous dotted names, such as a file citation or a repository path match. Add a regression for a qualified test name with a letters-only method name.

### 2. A comma-separated line list can drop part of a quoted path — minor

**Evidence:** `review_findings.py:66–85`. A read-only probe extracted `view.py` from `` `src/old view.py:14,18–20` `` and `src/old view.py` from `` `src/old view.py:14–20` ``.

**Breaks:** EVIDENCE-PATHS requires comma-separated line lists and component-based suffix matching.

**Expected:** Both citations identify `src/old view.py`.

**Actual:** Adding a second range drops the directory and part of the filename. The finding can miss a real recurrence or match an unrelated `view.py`.

**Suggested fix:** Parse the full range list within a quoted citation before extracting its path. Test a quoted filename with spaces and multiple ranges.

### 3. Recurrence can assign a finding number that triage cannot use — major

**Evidence:** `review_findings.py:140–146` substitutes the heading position for a missing number. `fix_loop.py:275–311` resolves unnumbered findings by title. The existing CLI test at `test_fix_loop_exits.py:521–547` explicitly rejects a numeric selection for an unnumbered review.

**Breaks:** The job requires a single source of truth for finding references. APPROACH-PARAGRAPH depends on those references to select recurring findings and exclude findings set aside with `--let-go`.

**Expected:** A recurrence mark identifies the same finding that triage selects.

**Actual:** Collect can report an unnumbered finding as `Finding 1` even though triage requires its title. A read-only probe also produced two references numbered `1` when an unnumbered heading preceded an explicitly numbered finding `1`.

**Also in:** `park_story.py:160–165` preserves the parsed finding number, so its reference can disagree with the collect notice.

**Suggested fix:** Use the same finding identity for recurrence and triage. Preserve explicit numbers and carry the title for title-based reviews. Add a replay that sets aside a recurring unnumbered finding and checks that the stored mark identifies it unambiguously.

### 4. An unreadable earlier review blocks collection of the current review — minor

**Evidence:** `review_findings.py:172–179` reads each earlier result before `reviews.py:673–694` applies the current verdict. `common.py:194–198` handles missing files only. A read-only probe confirmed that a `PermissionError` from an earlier result propagates out of recurrence marking.

**Breaks:** The Project Stakes call for a reliable core loop. Recurrence adds a dependency on historical files to the existing review and merge path.

**Expected:** If an earlier result becomes unreadable, collect identifies the affected file and gives the owner a way to recover.

**Actual:** A valid current review aborts with an exception before its verdict is applied. Retrying collect encounters the same failure.

**Suggested fix:** Handle read and decode errors at the history boundary. Name the affected review file and provide a repair-and-retry message before applying the current verdict. Cover the failure and successful retry.

## Notes

The read-only layout and suffix-matching tests passed, as did `git diff --check`. The CLI replay suite requires temporary file writes and was not rerun.