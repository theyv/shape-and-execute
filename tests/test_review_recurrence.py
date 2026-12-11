"""Evidence citations and recurrence at review collect ([EVIDENCE-PATHS], [RECUR-MARK])."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from saetest import SCRIPTS
from test_reviews import ReviewFlowCase

sys.path.insert(0, str(SCRIPTS))
from sae_lib.review_findings import evidence_paths, review_finding_blocks, shared_path  # noqa: E402


class EvidencePathTests(unittest.TestCase):
    def test_evidence_citation_formats_and_path_boundaries(self):
        with TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            root.mkdir()
            outside = Path(temp) / "other"
            outside.mkdir()
            (outside / "notice.py").touch()
            (root / "link").symlink_to(outside, target_is_directory=True)
            excluded = {"specs.md", "brief.md", "jobs/CORE.md", "CORE.result.md"}
            cases = [
                ("`src/main.py:1-4,9–12`; `core/view.py:5`, `core/test.py:7–9`",
                 {"src/main.py", "core/view.py", "core/test.py"}),
                ("`core/view.py:10`, `:34`, `:42-45`", {"core/view.py"}),
                ("See src/notice.py lines 56-65 and `view.py` for context.",
                 {"src/notice.py", "view.py"}),
                ("See [the writer](src/view.py#L12-L14) and [docs](docs/specs.md#setup).",
                 {"src/view.py", "docs/specs.md"}),
                ("abc1234:./src/old.py:8, `abc1234:src/old.py:15–17`", {"src/old.py"}),
                (f"[view](<{root / 'src/old view.py'}:14>)", {"src/old view.py"}),
                ("`src/old view.py:14–20`", {"src/old view.py"}),
                ("`src/old view.py:14,18–20` and `src/old view.py:14–20, 23-25, 30`",
                 {"src/old view.py"}),
                (f"`{root / 'moved/old.py'}:7`", {"moved/old.py"}),
                ("`./src/../core/view.py:4`", {"core/view.py"}),
                ("[CHECK-1] in 'Write order' and test_retry_under_load from CoreTests.test_retry_under_load.",
                 set()),
                ("CacheTests.testRetry and `CacheTests.testRetry` cover retries.", set()),
                ("`specs.md:7`, [brief](brief.md#scope), .tasks/example/jobs/CORE.md, "
                 "jobs/CORE.md:22 and CORE.result.md:9", set()),
                (f"`{outside / 'notice.py'}:10`; ../other/notice.py:11 and link/notice.py:12. "
                 "[this](https://example.test/notice.py#L12)", set()),
            ]
            for evidence, expected in cases:
                with self.subTest(evidence=evidence):
                    paths = evidence_paths(evidence, (root,), excluded)
                    self.assertEqual(paths.confirmed({"view.py"}), expected)

    def test_both_review_layouts_read_only_evidence_of_each_finding(self):
        text = """## Findings

### 3. Cache read — major
**Evidence:**
`src/cache.py:10–12`

`src/read.py:3`
**Affects:** OLD-REQ
**Why it matters:** See src/incorrect.py.
**Correction:** See src/incorrect.py.

### 4) Retry loop - blocking
**Evidence**: The call in [retry](core/retry.py#L12) needs work.
**Breaks:** NEW-REQ
**Expected:** See src/incorrect.py. **Actual:** See src/incorrect.py.
**Also in:** `src/incorrect.py:5`
**Suggested fix:** See src/incorrect.py.

### 5. Queue — minor
**Expected:** See src/incorrect.py.

## Notes
### 6. Out of section — major
**Evidence:** src/incorrect.py:12
"""
        root = Path.cwd()
        parsed = [
            (f.number, f.severity, evidence_paths(f.field("evidence", multiline=True) or "", (root,), set()).explicit)
            for f in review_finding_blocks(text)
        ]
        self.assertEqual(parsed, [("3", "major", {"src/cache.py", "src/read.py"}),
                                  ("4", "blocking", {"core/retry.py"}), ("5", "minor", set())])

    def test_suffix_matching_uses_whole_components(self):
        self.assertEqual(shared_path("docs/x.md", "x.md"), "docs/x.md")
        self.assertEqual(shared_path("docs/x.md", "docs/x.md"), "docs/x.md")
        self.assertEqual(shared_path("x.md", "docs/x.md"), "docs/x.md")
        self.assertIsNone(shared_path("a/x.md", "b/x.md"))
        self.assertIsNone(shared_path("a/xx.md", "x.md"))


class RecurrenceCollectTests(ReviewFlowCase):
    def collect_findings(self, sb, task, slug, review, target, findings, verdict="changes-required", *, json_output=False):
        sb.sae("dispatch", slug, review)
        path = sb.task_dir(task) / "reviews" / f"{review}.md"
        path.parent.mkdir(exist_ok=True)
        sections = ["---", f"target: {target}", f"verdict: {verdict}", "---", "", "## Findings"]
        for heading, severity, evidence in findings:
            if isinstance(heading, int):
                heading = f"{heading}. Case {heading}"
            sections.extend(("", f"### {heading} — {severity}", f"**Evidence:** {evidence}"))
        path.write_text("\n".join(sections) + "\n")
        proc = sb.sae("collect", slug, review, *(["--json"] if json_output else []))
        return sb.state(task)["jobs"][review]["recurring_findings"], proc

    def fix(self, sb, task, slug, fix, fix_of):
        sb.sae("job", "add", slug, fix, "--kind", "implementation", "--fix-of", fix_of, "--reason", "fix")
        sb.job_file(task, fix)
        self.run_writer(sb, task, slug, fix)

    def test_job_rounds_mark_the_replay_and_all_earlier_references_at_both_limits(self):
        sb = self.sandbox()
        (sb.repo / "tests").mkdir()
        sb.work(sb.repo, "tests/tracked.py", "", "Add tracked evidence fixture")
        marks_at_limit = {}
        for limit in (3, 10):
            slug = f"replay-{limit}"
            task = self.planned(sb, slug, [
                ("CORE", "implementation", "", ["--review"]),
                ("SIDE", "implementation", "", ["--review"]),
            ], settings=["review=selected-jobs", f"max-review-rounds={limit}"])
            self.run_writer(sb, task, slug, "CORE")
            self.run_writer(sb, task, slug, "SIDE")
            core_worktree = sb.task_worktree(task).parent / "CORE"
            marks, out = self.collect_findings(sb, task, slug, "REVIEW-CORE", "CORE", [
                (3, "major", f"`{core_worktree / 'src/notice.py'}:14–16`"),
                (4, "minor", "`src/store.py:7` and see first.py."),
                (5, "major", "`specs.md:2` and `.tasks/example/jobs/CORE.md:4`"),
                (6, "major", "CacheTests.testRetry"),
                (7, "major", "See tracked.py and elsewhere.py."),
            ])
            self.assertEqual(marks, [])
            self.assertNotIn("is recurring", out.stderr)
            self.collect_findings(sb, task, slug, "REVIEW-SIDE", "SIDE", [
                (1, "major", "src/side.py:3 and src/elsewhere.py:5"),
            ])
            self.fix(sb, task, slug, "CORE-FIX-1", "CORE")
            marks, out = self.collect_findings(sb, task, slug, "REVIEW-CORE-2", "CORE", [
                (1, "major", "See notice.py and CacheTests.testRetry."),
                (2, "minor", "`src/notice.py:23`"),
                (3, "blocking", "`src/store.py:19`, `src/notice.py:23`"),
                (4, "major", "`src/new.py:2`, `specs.md:2`"),
                (5, "major", "`src/new.py:3`, `.tasks/example/jobs/CORE.md:4`"),
                (6, "major", "`src/side.py:3`"),
                (7, "major", "`src/store.py:25`"),
                (8, "major", "`CacheTests.testRetry`"),
                (9, "major", "See `tracked.py` and elsewhere.py."),
            ])
            self.assertEqual(marks, [
                {"number": "1", "files": ["src/notice.py"], "earlier": [{"round": 1, "number": "3"}]},
                {"number": "3", "files": ["src/notice.py", "src/store.py"],
                 "earlier": [{"round": 1, "number": "3"}, {"round": 1, "number": "4"}]},
                {"number": "7", "files": ["src/store.py"], "earlier": [{"round": 1, "number": "4"}]},
                {"number": "9", "files": ["tracked.py"], "earlier": [{"round": 1, "number": "7"}]},
            ])
            self.assertEqual([line for line in out.stderr.splitlines() if "is recurring" in line], [
                "Finding 1 is recurring: src/notice.py (round 1, finding 3).",
                "Finding 3 is recurring: src/notice.py, src/store.py (round 1, finding 3; round 1, finding 4).",
                "Finding 7 is recurring: src/store.py (round 1, finding 4).",
                "Finding 9 is recurring: tracked.py (round 1, finding 7).",
            ])
            self.fix(sb, task, slug, "CORE-FIX-2", "CORE")
            third_marks, out = self.collect_findings(sb, task, slug, "REVIEW-CORE-3", "CORE", [
                (1, "major", "`src/notice.py:30`"),
                (2, "major", "`src/first.py:6`"),
            ])
            self.assertEqual(third_marks, [
                {"number": "1", "files": ["src/notice.py"], "earlier": [
                    {"round": 1, "number": "3"}, {"round": 2, "number": "1"},
                    {"round": 2, "number": "2"}, {"round": 2, "number": "3"},
                ]},
                {"number": "2", "files": ["src/first.py"], "earlier": [{"round": 1, "number": "4"}]},
            ])
            self.assertEqual("CORE parked" in out.stdout, limit == 3)
            marks_at_limit[limit] = [marks, third_marks]
        self.assertEqual(marks_at_limit[3], marks_at_limit[10])

    def test_mixed_round_marks_and_sets_aside_the_unnumbered_finding_by_title(self):
        sb = self.sandbox()
        slug = "title-replay"
        task = self.planned(sb, slug, [("CORE", "implementation", "", ["--review"])],
                            settings=["review=selected-jobs", "max-review-rounds=2"])
        self.run_writer(sb, task, slug, "CORE")
        self.collect_findings(sb, task, slug, "REVIEW-CORE", "CORE", [
            ("Earlier cache write", "major", "`src/cache.py:3`"),
            (1, "major", "`src/store.py:5`"),
        ])
        self.fix(sb, task, slug, "CORE-FIX-1", "CORE")
        round_id = "REVIEW-CORE-2"
        title = "Cache write: stale result"
        marks, out = self.collect_findings(sb, task, slug, round_id, "CORE", [
            (title, "major", "`src/cache.py:8`"),
            (1, "major", "`src/store.py:9`"),
        ])
        self.assertEqual(marks, [
            {"title": title, "files": ["src/cache.py"], "earlier": [{"round": 1, "title": "Earlier cache write"}]},
            {"number": "1", "files": ["src/store.py"], "earlier": [{"round": 1, "number": "1"}]},
        ])
        self.assertIn(f'Finding "{title}" is recurring: src/cache.py (round 1, finding "Earlier cache write").',
                      out.stderr)
        story = sb.json("status", slug)["park_stories"][0]
        self.assertEqual([(f.get("number"), f["title"]) for f in story["rounds"][-1]["findings"]],
                         [(None, title), ("1", "Case 1")])
        sb.sae("log", slug, "decision", "--job", round_id, "--let-go", title, "--reason", "accepted risk")
        decision = [e for e in sb.events(task) if e.get("let_go")][-1]
        self.assertEqual(decision["finding"], marks[0]["title"])
        fix = "CORE-FIX-2"
        sb.sae("set", slug, "max-review-rounds=3")
        sb.sae("job", "add", slug, fix, "--kind", "implementation", "--fix-of", "CORE", "--reason", "fix")
        sb.job_file(task, fix)
        prompt = sb.json("dispatch", slug, fix)["prompt"]
        self.assertIn("Finding 1 repeats an area: finding 1 of round 1 named src/store.py.", prompt)
        self.assertNotIn(title, prompt)
        self.assertEqual(sb.state(task)["jobs"][fix]["answers"]["recurring"], marks[1:])

    def test_integration_limited_to_changes_uses_only_integration_history(self):
        sb = self.sandbox()
        slug = "late-review"
        task = self.planned(sb, slug, [("CORE", "implementation", "", ["--review"])],
                            settings=["review=selected-jobs,integration"])
        self.run_writer(sb, task, slug, "CORE")
        self.collect_findings(sb, task, slug, "REVIEW-CORE", "CORE", [(1, "minor", "src/job.py:3")],
                              verdict="pass-with-notes")
        marks, _ = self.collect_findings(sb, task, slug, "REVIEW-INTEGRATION", "integration",
                                         [(3, "minor", "docs/x.md:6")], verdict="pass-with-notes")
        self.assertEqual(marks, [])

        sb.sae("job", "add", slug, "LATE", "--kind", "implementation", "--reason", "late change")
        sb.job_file(task, "LATE")
        self.run_writer(sb, task, slug, "LATE")
        review = "REVIEW-INTEGRATION-2"
        self.assertEqual(sb.state(task)["jobs"][review]["limit"], "changes")
        marks, out = self.collect_findings(sb, task, slug, review, "integration", [
            (1, "major", "`x.md:12`"),
            (2, "major", "`src/job.py:3`"),
        ], json_output=True)
        self.assertEqual(marks, [
            {"number": "1", "files": ["docs/x.md"], "earlier": [{"round": 1, "number": "3"}]},
        ])
        self.assertEqual(out.stderr, "")
        self.assertIn("Finding 1 is recurring: docs/x.md (round 1, finding 3).", json.loads(out.stdout)["messages"])
