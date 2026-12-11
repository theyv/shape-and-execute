"""A fix of recurring findings: the approach paragraph, the Cause check at collect and what the
next review round gets ([APPROACH-PARAGRAPH], [CAUSE-REQUIRED], [CAUSE-CHECK], [EDGE-SPLIT-ROUND],
[EDGE-RESUME], [EDGE-RECORDED-AFTER], [OLD-TRIGGER-GONE]).

Run from the repository root:  python3 tests/run.py test_recurring_fix_loop
"""

from __future__ import annotations

import unittest
from pathlib import Path

from saetest import Sandbox, fixture_job
from test_reviews import ReviewFlowCase

# The approved text (specs.md, Technical contract) with the fill-ins of the replayed case.
REPLAY_PARAGRAPH = """Finding 1 repeats an area: finding 3 of round 1 named src/notice.py. Read those findings and the
results of the fixes that answered them, with their Decisions taken and Risks.

1. Write `## Cause` in your result, one entry for each area. State the rule, value or
   assumption that is wrong in this finding and the earlier ones, not the case that failed.
2. If they share no cause, write "no shared cause" and why. Then fix the named findings as
   usual and do not restructure.
3. The cause may be an earlier fix, or a requirement read wider or narrower than the spec.
   Then correct that fix or reading. Do not add a layer beside it.
4. A stricter version of the same rule, word list or pattern is the same fix again. Examples
   of what ended such loops before, not orders: one table over a closed set of kinds; a stored
   or structured value instead of re-read text; a refusal where the code cannot decide.
5. Before you finish, ask what case of the same kind your fix leaves open. If you can name
   one, you are still patching: change the fix.
6. Fix every place that has this cause, not only the named findings, and leave other places
   alone. This overrides a job scope that lists only the findings, and the rule that other
   problems become findings. It does not override the spec or a boundary of the job.
7. If removing the cause needs a change that the spec or a boundary forbids, do not make it.
   Fix what you may, and describe the needed change under `## Approach proposal`.
8. Test the class, not the case: run every earlier example of this area through the changed
   code. Where the cause is a set of kinds, cover every kind; the test fails on a kind it
   cannot classify and never skips it. Where state is involved, cover data written before your
   fix, a restart, and a failed read or write."""
PARAGRAPH = "repeats an area:"
CAUSE_POINTER = 'Read first: the "Cause" in'
NO_SHARED = "no shared cause: the two findings fail on different inputs."


class RecurringFixCase(ReviewFlowCase):
    def review_round(self, sb: Sandbox, task: str, slug: str, review: str, target: str,
                     findings: list[tuple[int, str, str]], verdict: str = "changes-required") -> dict:
        """Dispatches and collects a review round; findings are (number, severity, evidence)."""
        data = sb.json("dispatch", slug, review)
        lines = ["---", f"target: {target}", f"verdict: {verdict}", "---", "", "## Findings"]
        for number, severity, evidence in findings:
            lines += ["", f"### {number}. Case {number} — {severity}", f"**Evidence:** {evidence}",
                      "**Expected:** it works."]
        path = sb.task_dir(task) / "reviews" / f"{review}.md"
        path.parent.mkdir(exist_ok=True)
        path.write_text("\n".join(lines) + "\n")
        data["collect"] = sb.sae("collect", slug, review).stdout
        return data

    def add_fix(self, sb: Sandbox, task: str, slug: str, fix: str, fix_of: str, *extra: str) -> None:
        sb.sae("job", "add", slug, fix, "--kind", "implementation", "--fix-of", fix_of, *extra, "--reason", "fix")
        sb.job_file(task, fix, objective=f"Fix the findings of {fix_of}.")

    def dispatch_fix(self, sb: Sandbox, slug: str, fix: str, *extra: str) -> dict:
        data = sb.json("dispatch", slug, fix, *extra)
        sb.work(Path(data["workspace"]), f"{fix.lower()}-{len(extra)}.txt", f"{fix}\n", f"{fix}: work")
        return data

    def write_result(self, sb: Sandbox, task: str, fix: str, *, status: str = "done", changes: str = "made",
                     cause: str | None = None, dispute: str | None = None) -> None:
        lines = ["---", f"status: {status}", f"summary: {fix}", "validation: pass", f"changes: {changes}", "---",
                 "", "# Result", ""]
        if status == "parked":
            lines += ["## Decision request", "Which store wins?", ""]
        if cause is not None:
            lines += ["## Cause", cause, ""]
        if dispute is not None:
            lines += ["## Disputed findings", dispute, ""]
        (sb.task_dir(task) / "jobs" / f"{fix}.result.md").write_text("\n".join(lines))

    def run_fix(self, sb: Sandbox, task: str, slug: str, fix: str, fix_of: str, *extra: str,
                cause: str | None = NO_SHARED) -> dict:
        self.add_fix(sb, task, slug, fix, fix_of, *extra)
        data = self.dispatch_fix(sb, slug, fix)
        self.write_result(sb, task, fix, cause=cause if PARAGRAPH in data["prompt"] else None)
        data["collect"] = sb.sae("collect", slug, fix).stdout
        return data

    def job_task(self, sb: Sandbox, slug: str) -> str:
        task = sb.task_fixture(slug, {"CORE": fixture_job(review=True)},
                               review_points=["selected-jobs"], settings={"max_review_rounds": 6})
        sb.sae("start", slug)
        self.run_writer(sb, task, slug, "CORE")
        return task

    def replay_rounds(self, sb: Sandbox, task: str, slug: str) -> None:
        """The case of the intent: round 1 finding 3 and round 2 finding 1 name src/notice.py."""
        self.review_round(sb, task, slug, "REVIEW-CORE", "CORE", [
            (1, "major", "`src/other.py:3`"), (3, "major", "`src/notice.py:14–16`")])
        self.run_fix(sb, task, slug, "CORE-FIX-1", "CORE")
        self.review_round(sb, task, slug, "REVIEW-CORE-2", "CORE", [
            (1, "major", "`src/notice.py:22`"), (2, "major", "`src/fresh.py:4`")])


class ApproachParagraphTests(RecurringFixCase):
    def test_replay_exact_paragraph_after_scope_then_no_stickiness(self):
        sb = self.sandbox()
        task = self.job_task(sb, "replay")
        self.replay_rounds(sb, task, "replay")
        fix = self.run_fix(sb, task, "replay", "CORE-FIX-2", "CORE")
        prompt = fix["prompt"]
        self.assertIn(REPLAY_PARAGRAPH, prompt)
        scope = prompt.index("Fixes job CORE — review to address:")
        self.assertLess(prompt.index("Job file — what to achieve:"), scope)
        self.assertLess(scope, prompt.index(REPLAY_PARAGRAPH))
        reads = prompt[prompt.index(REPLAY_PARAGRAPH):].split("\nWorkdir", 1)[0]
        jobs, reviews = sb.task_dir(task) / "jobs", sb.task_dir(task) / "reviews"
        self.assertIn(f"  {reviews / 'REVIEW-CORE.md'}\n  {jobs / 'CORE-FIX-1.result.md'}", reads)
        self.assertNotIn("REVIEW-CORE-2.md", reads)
        self.assertEqual(sb.state(task)["jobs"]["CORE-FIX-2"]["answers"]["recurring"],
                         [{"number": "1", "files": ["src/notice.py"], "earlier": [{"round": 1, "number": "3"}]}])
        # round 3 has no recurring finding: its fix gets no paragraph, although CORE-FIX-2 had one
        self.review_round(sb, task, "replay", "REVIEW-CORE-3", "CORE", [(1, "major", "`src/brand_new.py:1`")])
        third = self.run_fix(sb, task, "replay", "CORE-FIX-3", "CORE")
        self.assertNotIn(PARAGRAPH, third["prompt"])
        self.assertIn("Added REVIEW-CORE-4", third["collect"])

    def test_minor_only_round_and_amendment_fix_get_no_paragraph(self):
        sb = self.sandbox()
        task = self.job_task(sb, "minor")
        self.review_round(sb, task, "minor", "REVIEW-CORE", "CORE", [(1, "major", "`src/notice.py:1`")])
        self.run_fix(sb, task, "minor", "CORE-FIX-1", "CORE")
        self.review_round(sb, task, "minor", "REVIEW-CORE-2", "CORE", [(1, "minor", "`src/notice.py:2`")])
        self.assertNotIn(PARAGRAPH, self.run_fix(sb, task, "minor", "CORE-FIX-2", "CORE")["prompt"])
        # REVIEW-CORE-3 is pending: a fix added now answers an amendment, not a review round
        self.add_fix(sb, task, "minor", "CORE-FIX-3", "CORE")
        self.assertIsNone(sb.state(task)["jobs"]["CORE-FIX-3"]["answers"]["round"])
        self.assertIn("--findings: this fix answers no", sb.sae(
            "job", "add", "minor", "CORE-FIX-4", "--kind", "implementation", "--fix-of", "CORE", "--findings", "1",
            "--reason", "x", code=1).stderr)

    def test_job_review_split_only_the_recurring_part_needs_a_cause(self):
        sb = self.sandbox()
        task = self.job_task(sb, "jsplit")
        self.replay_rounds(sb, task, "jsplit")
        self.add_fix(sb, task, "jsplit", "CORE-FIX-2", "CORE", "--findings", "1")
        self.add_fix(sb, task, "jsplit", "CORE-FIX-3", "CORE", "--findings", "#2")
        self.assertIn("REVIEW-CORE-2 has no finding 9", sb.sae(
            "job", "add", "jsplit", "CORE-FIX-4", "--kind", "implementation", "--fix-of", "CORE",
            "--findings", "1,9", "--reason", "x", code=1).stderr)
        first = self.dispatch_fix(sb, "jsplit", "CORE-FIX-2")
        self.assertIn("Finding 1 repeats an area: finding 3 of round 1 named src/notice.py.", first["prompt"])
        self.assertIn("REVIEW-CORE-2.md, findings 1", first["prompt"])
        self.write_result(sb, task, "CORE-FIX-2")
        refused = sb.sae("collect", "jsplit", "CORE-FIX-2", code=3)
        self.assertIn("`## Cause`", refused.stderr)
        self.write_result(sb, task, "CORE-FIX-2", cause=NO_SHARED)
        self.assertIn("the next review round waits for CORE-FIX-3", sb.sae("collect", "jsplit", "CORE-FIX-2").stdout)
        self.assertNotIn("REVIEW-CORE-3", sb.state(task)["jobs"])
        second = self.dispatch_fix(sb, "jsplit", "CORE-FIX-3")
        self.assertNotIn(PARAGRAPH, second["prompt"])
        self.write_result(sb, task, "CORE-FIX-3")  # no Cause needed
        self.assertIn("Added REVIEW-CORE-3", sb.sae("collect", "jsplit", "CORE-FIX-3").stdout)

    def test_integration_split_waits_for_both_fixes(self):
        sb = self.sandbox()
        task = self.integration_task(sb, "isplit")
        sb.sae("set", "isplit", "max-review-rounds=6")
        self.review_round(sb, task, "isplit", "REVIEW-INTEGRATION", "integration", [(2, "major", "`lib/retry.py:5`")])
        self.run_fix(sb, task, "isplit", "INTEGRATION-FIX-1", "REVIEW-INTEGRATION")
        self.review_round(sb, task, "isplit", "REVIEW-INTEGRATION-2", "integration", [
            (1, "major", "`lib/other.py:1`"), (2, "major", "`lib/retry.py:9`"), (3, "blocking", "`lib/retry.py:30`")])
        sb.sae("log", "isplit", "decision", "--job", "REVIEW-INTEGRATION-2", "--let-go", "3",
               "--reason", "beyond the Project Stakes")
        self.add_fix(sb, task, "isplit", "INTEGRATION-FIX-2", "REVIEW-INTEGRATION-2", "--findings", "2")
        self.add_fix(sb, task, "isplit", "INTEGRATION-FIX-3", "REVIEW-INTEGRATION-2", "--findings", "1")
        recurring = self.dispatch_fix(sb, "isplit", "INTEGRATION-FIX-2")
        self.assertIn("Finding 2 repeats an area: finding 2 of round 1 named lib/retry.py.", recurring["prompt"])
        self.write_result(sb, task, "INTEGRATION-FIX-2")
        sb.sae("collect", "isplit", "INTEGRATION-FIX-2", code=3)
        self.write_result(sb, task, "INTEGRATION-FIX-2", cause=NO_SHARED)
        sb.sae("collect", "isplit", "INTEGRATION-FIX-2")
        self.assertNotIn("REVIEW-INTEGRATION-3", sb.state(task)["jobs"])
        data = self.dispatch_fix(sb, "isplit", "INTEGRATION-FIX-3")
        self.assertNotIn(PARAGRAPH, data["prompt"])
        self.write_result(sb, task, "INTEGRATION-FIX-3")
        self.assertIn("Added REVIEW-INTEGRATION-3", sb.sae("collect", "isplit", "INTEGRATION-FIX-3").stdout)
        prompt = sb.json("dispatch", "isplit", "REVIEW-INTEGRATION-3")["prompt"]
        result = sb.task_dir(task) / "jobs" / "INTEGRATION-FIX-2.result.md"
        self.assertIn(f"{CAUSE_POINTER} {result}. Check recurring finding 2 of REVIEW-INTEGRATION-2 against it.",
                      prompt)
        self.assertEqual(prompt.count(CAUSE_POINTER), 1)
        self.assertIn("Let go in triage: REVIEW-INTEGRATION-2 finding 3: beyond the Project Stakes", prompt)

    def test_default_selection_leaves_out_a_recurring_finding_let_go(self):
        sb = self.sandbox()
        task = self.job_task(sb, "letgo")
        self.replay_rounds(sb, task, "letgo")
        sb.sae("log", "letgo", "decision", "--job", "REVIEW-CORE-2", "--let-go", "1", "--reason", "accepted risk")
        self.add_fix(sb, task, "letgo", "CORE-FIX-2", "CORE")
        for extra in ((), ("--resume", "--reason", "session restarted")):
            prompt = self.dispatch_fix(sb, "letgo", "CORE-FIX-2", *extra)["prompt"]
            self.assertNotIn(PARAGRAPH, prompt)
            self.assertIn("REVIEW-CORE-2.md, findings 2\n", prompt)
        self.assertEqual(sb.state(task)["jobs"]["CORE-FIX-2"]["answers"]["findings"], ["2"])
        self.write_result(sb, task, "CORE-FIX-2")
        sb.sae("collect", "letgo", "CORE-FIX-2")
        prompt = sb.json("dispatch", "letgo", "REVIEW-CORE-3")["prompt"]
        self.assertNotIn(CAUSE_POINTER, prompt)
        self.assertIn("REVIEW-CORE-2 finding 1: accepted risk", prompt)

    def test_resume_keeps_the_first_decision_after_triage_changes(self):
        sb = self.sandbox()
        task = self.job_task(sb, "resume")
        self.replay_rounds(sb, task, "resume")
        self.add_fix(sb, task, "resume", "CORE-FIX-2", "CORE")
        self.assertIn(PARAGRAPH, self.dispatch_fix(sb, "resume", "CORE-FIX-2")["prompt"])
        sb.sae("log", "resume", "decision", "--job", "REVIEW-CORE-2", "--let-go", "1", "--reason", "accepted risk")
        again = self.dispatch_fix(sb, "resume", "CORE-FIX-2", "--resume", "--reason", "session restarted")
        self.assertIn(REPLAY_PARAGRAPH, again["prompt"])
        self.assertIn("REVIEW-CORE-2.md, findings 1, 2\n", again["prompt"])
        self.assertEqual(sb.state(task)["jobs"]["CORE-FIX-2"]["answers"]["findings"], ["1", "2"])
        self.write_result(sb, task, "CORE-FIX-2")
        sb.sae("collect", "resume", "CORE-FIX-2", code=3)


class CauseCollectTests(RecurringFixCase):
    def recurring_fix(self, sb: Sandbox, slug: str) -> str:
        task = self.job_task(sb, slug)
        self.replay_rounds(sb, task, slug)
        self.add_fix(sb, task, slug, "CORE-FIX-2", "CORE")
        self.assertIn(PARAGRAPH, self.dispatch_fix(sb, slug, "CORE-FIX-2")["prompt"])
        return task

    def test_missing_or_empty_cause_refuses_until_a_no_shared_cause(self):
        sb = self.sandbox()
        task = self.recurring_fix(sb, "gate")
        before = sb.state(task)["jobs"]
        for cause in (None, "<!-- the diagnosis -->"):
            self.write_result(sb, task, "CORE-FIX-2", cause=cause)
            refused = sb.sae("collect", "gate", "CORE-FIX-2", code=3)
            self.assertIn("`## Cause`", refused.stderr)
            self.assertIn(f'sae dispatch {task} CORE-FIX-2 --resume --reason "write the ## Cause section"',
                          refused.stderr)
            jobs = sb.state(task)["jobs"]
            self.assertEqual(jobs["CORE-FIX-2"], before["CORE-FIX-2"])  # still running, nothing recorded
            self.assertFalse(jobs["CORE"]["merged"])
            self.assertNotIn("REVIEW-CORE-3", jobs)
        resumed = self.dispatch_fix(sb, "gate", "CORE-FIX-2", "--resume", "--reason", "write the ## Cause section")
        self.assertIn("your earlier result, moved aside", resumed["prompt"])
        self.write_result(sb, task, "CORE-FIX-2", cause=NO_SHARED)
        self.assertIn("Added REVIEW-CORE-3", sb.sae("collect", "gate", "CORE-FIX-2").stdout)

    def test_parked_and_failed_results_are_not_refused(self):
        sb = self.sandbox()
        task = self.recurring_fix(sb, "states")
        self.write_result(sb, task, "CORE-FIX-2", status="parked")
        self.assertIn("Parked:", sb.sae("collect", "states", "CORE-FIX-2").stdout)
        self.dispatch_fix(sb, "states", "CORE-FIX-2", "--resume", "--reason", "decision: one store")
        self.write_result(sb, task, "CORE-FIX-2", status="failed")
        sb.sae("collect", "states", "CORE-FIX-2")
        self.assertEqual(sb.state(task)["jobs"]["CORE-FIX-2"]["status"], "failed")

    def test_done_with_no_changes_still_requires_a_cause(self):
        for slug, cause, dispute in (
            ("recorded", "no shared cause: work recorded after the fact", None),
            ("disputed", "no shared cause: disputed", "- Finding 1: the input cannot occur."),
        ):
            with self.subTest(slug=slug):
                folder = self.tmp / slug
                folder.mkdir()
                sb = Sandbox(folder, git=False)
                mark = {"number": "1", "files": ["src/notice.py"], "earlier": [{"round": 1, "number": "3"}]}
                task = sb.task_fixture(slug, {
                    "CORE": fixture_job(status="done", review_rounds=2),
                    "CORE-FIX-2": fixture_job(status="running", fix_of="CORE",
                                              answers={"round": "REVIEW-CORE-2", "selected": ["1"],
                                                       "findings": ["1"], "recurring": [mark]}),
                }, phase="executing", layout="chain")
                before = sb.state(task)["jobs"]
                self.write_result(sb, task, "CORE-FIX-2", changes="none", dispute=dispute)
                refused = sb.sae("collect", slug, "CORE-FIX-2", code=3)
                self.assertIn("`## Cause`", refused.stderr)
                self.assertEqual(sb.state(task)["jobs"], before)
                self.write_result(sb, task, "CORE-FIX-2", changes="none", cause=cause, dispute=dispute)
                self.assertIn("Added REVIEW-CORE-3", sb.sae("collect", slug, "CORE-FIX-2").stdout)


class NextReviewTests(RecurringFixCase):
    def test_two_recurring_findings_both_listed_with_the_cause_pointer(self):
        sb = self.sandbox()
        task = self.job_task(sb, "two")
        self.review_round(sb, task, "two", "REVIEW-CORE", "CORE", [(1, "major", "`src/a.py:1`"), (2, "minor", "`src/b.py:1`")])
        self.run_fix(sb, task, "two", "CORE-FIX-1", "CORE")
        self.review_round(sb, task, "two", "REVIEW-CORE-2", "CORE", [(1, "major", "`src/a.py:4`"), (2, "major", "`src/b.py:9`")])
        fix = self.run_fix(sb, task, "two", "CORE-FIX-2", "CORE", cause="src/a.py: the cache key ignores the tenant.")
        self.assertIn("Finding 1 and 2 repeats an area: findings 1 and 2 of round 1 named src/a.py and src/b.py.",
                      fix["prompt"])
        self.assertIn("Finding 2 is recurring: src/b.py (round 1, finding 2).", fix["prompt"])
        prompt = sb.json("dispatch", "two", "REVIEW-CORE-3")["prompt"]
        result = sb.task_dir(task) / "jobs" / "CORE-FIX-2.result.md"
        self.assertIn(f"{CAUSE_POINTER} {result}. Check recurring findings 1 and 2 of REVIEW-CORE-2 against it.", prompt)

    def test_end_to_end_patched_case_recurs_and_the_next_fix_gets_the_paragraph_again(self):
        sb = self.sandbox()
        task = self.job_task(sb, "loop")
        self.replay_rounds(sb, task, "loop")
        self.run_fix(sb, task, "loop", "CORE-FIX-2", "CORE", cause="no shared cause: only the empty notice failed.")
        prompt = sb.json("dispatch", "loop", "REVIEW-CORE-3")["prompt"]
        self.assertIn(CAUSE_POINTER, prompt)
        # the reviewer finds the cause patched, cites the code and the earlier finding's file
        path = sb.task_dir(task) / "reviews" / "REVIEW-CORE-3.md"
        path.write_text("---\ntarget: CORE\nverdict: changes-required\n---\n\n## Findings\n\n"
                        "### 1. The cause is patched, not removed — major\n"
                        "**Evidence:** `src/notice.py:40`, the guard added for the empty notice.\n"
                        "**Expected:** one rule for every notice.\n")
        collect = sb.sae("collect", "loop", "REVIEW-CORE-3")
        self.assertIn("changes-required", collect.stdout)
        self.assertIn("Finding 1 is recurring: src/notice.py (round 1, finding 3; round 2, finding 1).",
                      collect.stderr)
        fix = self.run_fix(sb, task, "loop", "CORE-FIX-3", "CORE")
        self.assertIn("Finding 1 repeats an area: finding 3 of round 1 and finding 1 of round 2 named src/notice.py.",
                      fix["prompt"])
        jobs = sb.task_dir(task) / "jobs"
        self.assertIn(f"  {jobs / 'CORE-FIX-1.result.md'}", fix["prompt"])
        self.assertIn(f"  {jobs / 'CORE-FIX-2.result.md'}", fix["prompt"])


if __name__ == "__main__":
    unittest.main()
