"""The fast lane in sae and the viewer: the `lane` task setting and its review points, `sae new
--fast`, `sae approve <task> spec plan`, no plan.md warning, the one-time job-review notice, the
hints that name fast.md and the viewer mark. The full flow stays as it was.

Run from the repository root:  /usr/bin/python3 -m unittest discover -s tests -v
Spec: [LANE-SETTING], [LANE-REVIEW-POINTS], [APPROVE-BOTH], [FAST-CHECK-QUIET],
[FAST-JOB-REVIEW-NOTICE], [VIEWER-FAST-MARK], [EDGE-LANE-EXIT-AFTER-JOBS], [DECISION-LANE-SETTING],
[DECISION-FAST-REVIEWS], [FAST-ENTRY] (AMEND-1: the entry message).
"""

from __future__ import annotations

import json
import re
import shutil
import sys
import unittest

from saetest import MIN_SPEC, SCRIPTS, SaeTestCase, Sandbox
from test_reviews import ReviewFlowCase
from test_viewer_server import ViewerServerCase, request, run_node

sys.path.insert(0, str(SCRIPTS))
from sae_lib.config import FAST_REVIEW_POINTS, fast_lane_entry_message, settings_errors  # noqa: E402

DEFAULT_POINTS = ["spec", "selected-jobs", "integration"]  # the sandbox config's defaults for a new task
LANE_LINE = re.compile(r"^\s+lane\s", re.M)
SPEC_PLAN_EVENTS = ("spec.approved", "plan.approved")


def new_task(sb: Sandbox, slug: str, *extra: str, jobs=("A",), spec: str | None = MIN_SPEC) -> str:
    """A task made with `sae new <slug> --slug <slug> *extra`, a spec, and one implementation job per ID in `jobs`."""
    task = sb.json("new", slug, "--slug", slug, *extra)["task"]
    if spec is not None:
        (sb.task_dir(task) / "specs.md").write_text(spec)
    for job in jobs:
        sb.sae("job", "add", slug, job, "--kind", "implementation")
        sb.job_file(task, job)
    return task


def settings(sb: Sandbox, task: str) -> dict:
    return json.loads((sb.task_dir(task) / "settings.json").read_text())


def approval_events(sb: Sandbox, task: str) -> list[str]:
    return [e["type"] for e in sb.events(task) if e["type"] in SPEC_PLAN_EVENTS]


class LaneSettingTests(SaeTestCase):
    def test_new_fast_makes_a_fast_lane_task_with_integration_review_only(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        out = sb.sae("new", "Fast one", "--slug", "fast1", "--fast")
        task = re.search(r"^Task: (\S+)", out.stdout, re.M).group(1)
        self.assertEqual(settings(sb, task)["lane"], "fast")
        self.assertEqual(settings(sb, task)["review"]["points"], ["integration"])
        self.assertRegex(out.stdout, r"(?m)^  lane\s+fast$")  # the card of `sae new`
        self.assertIn("references/modes/fast.md", out.stdout)
        status = sb.sae("status", "fast1").stdout
        self.assertRegex(status, r"(?m)^  lane\s+fast$")
        self.assertRegex(status, r"(?m)^  review points\s+integration$")
        self.assertEqual(sb.json("status", "fast1")["settings"]["lane"], "fast")

    def test_new_fast_works_with_from(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        item = sb.json("new", "Deferred idea", "--backlog", "--slug", "idea")["file"]
        out = sb.json("new", "Deferred idea", "--slug", "fromfast", "--from", item, "--fast")
        self.assertEqual(out["settings"]["lane"], "fast")
        self.assertEqual(out["settings"]["review"]["points"], ["integration"])
        self.assertEqual(out["from"]["file"], ".tasks/backlog/" + item.rsplit("/", 1)[-1])
        self.assertEqual(settings(sb, out["task"])["lane"], "fast")

    def test_fast_is_for_a_task_not_a_backlog_item(self):
        sb = self.sandbox()
        self.assertIn("--fast is for a task", sb.sae("new", "Idea", "--backlog", "--fast", code=1).stderr)

    def test_a_task_without_fast_is_full_and_its_card_has_no_lane_line(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        out = sb.sae("new", "Plain", "--slug", "plain")
        task = re.search(r"^Task: (\S+)", out.stdout, re.M).group(1)
        self.assertEqual(settings(sb, task)["lane"], "full")
        self.assertEqual(settings(sb, task)["review"]["points"], DEFAULT_POINTS)
        self.assertNotRegex(out.stdout, LANE_LINE)
        self.assertNotRegex(sb.sae("status", "plain").stdout, LANE_LINE)
        self.assertNotRegex(sb.sae("set", "plain", "interaction=auto").stdout, LANE_LINE)
        self.assertNotIn("fast.md", out.stdout)

    def test_a_settings_json_without_the_key_reads_as_full(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "oldkey", jobs=())
        data = settings(sb, task)
        del data["lane"]
        (sb.task_dir(task) / "settings.json").write_text(json.dumps(data))
        self.assertNotRegex(sb.sae("status", "oldkey").stdout, LANE_LINE)
        sb.sae("job", "add", "oldkey", "A", "--kind", "implementation")  # a writing load: no external change logged
        self.assertNotIn("settings.changed", [e["type"] for e in sb.events(task)])
        sb.sae("set", "oldkey", "lane=fast")
        self.assertEqual(settings(sb, task)["lane"], "fast")

    def test_an_unknown_lane_is_refused(self):
        sb = self.sandbox()
        new_task(sb, "badlane", jobs=())
        self.assertIn("lane is fast or full", sb.sae("set", "badlane", "lane=turbo", code=1).stderr)
        self.assertEqual(settings_errors({"schema": 1, "lane": "turbo"})[-1], "lane must be one of fast, full (leave it out for full)")

    def test_a_switch_is_refused_after_plan_approval_and_in_later_phases(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "late", "--fast")
        sb.sae("approve", "late", "spec", "plan")  # planning, plan approved, not started: also fixed
        refused = sb.sae("set", "late", "lane=full", code=1).stderr
        self.assertIn("The plan is approved, so the lane is fixed", refused)
        self.assertEqual(settings(sb, task)["lane"], "fast")
        sb.sae("start", "late")
        refused = sb.sae("set", "late", "lane=full", code=1).stderr
        self.assertIn("this task is executing", refused)
        sb.sae("set", "late", "lane=fast", code=1)  # also to the same value
        self.assertEqual(settings(sb, task)["review"]["points"], ["integration"])

    def test_a_switch_is_refused_in_a_finished_task(self):
        sb = self.sandbox()
        task = new_task(sb, "gone", jobs=())
        sb.sae("abandon", "gone", "--reason", "test")
        self.assertIn("The task is abandoned", sb.sae("set", "gone", "lane=fast", code=1).stderr)
        state_path = sb.task_dir(task) / "state.json"  # a done task: the same read-only refusal
        state = json.loads(state_path.read_text())
        state["task"]["phase"] = "done"
        state_path.write_text(json.dumps(state))
        self.assertIn("The task is done", sb.sae("set", "gone", "lane=full", code=1).stderr)


class LaneReviewPointsTests(SaeTestCase):
    def test_entering_sets_integration_and_leaving_restores_the_defaults_of_a_new_task(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        reference = new_task(sb, "reference", jobs=())  # what a new full-flow task of this repository gets
        task = new_task(sb, "switch", jobs=())
        out = sb.sae("set", "switch", "lane=fast").stdout
        self.assertRegex(out, r"(?m)^  lane\s+fast$")
        self.assertEqual((settings(sb, task)["lane"], settings(sb, task)["review"]["points"]), ("fast", ["integration"]))
        changes = [e for e in sb.events(task) if e["type"] == "settings.changed"][-1]["changes"]
        self.assertEqual(changes["lane"], ["full", "fast"])
        out = sb.sae("set", "switch", "lane=full").stdout
        self.assertNotRegex(out, LANE_LINE)
        self.assertEqual(settings(sb, task)["lane"], "full")
        self.assertEqual(settings(sb, task)["review"]["points"], settings(sb, reference)["review"]["points"])

    def test_leaving_restores_the_project_defaults_not_the_global_ones(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        config = json.loads(sb.config.read_text())
        config["projects"] = {str(sb.repo.resolve()): {"defaults": {"review": {"points": ["plan", "integration"],
                                                                                "provider": "claude"}}}}
        sb.config.write_text(json.dumps(config))
        task = new_task(sb, "project", "--fast", jobs=())
        self.assertEqual(settings(sb, task)["review"]["points"], ["integration"])
        sb.sae("set", "project", "lane=full")
        self.assertEqual(settings(sb, task)["review"]["points"], ["plan", "integration"])

    def test_the_same_lane_again_keeps_the_review_points_the_owner_set(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        full = new_task(sb, "stayfull", jobs=())
        sb.sae("set", "stayfull", "review=plan,integration", "lane=full")
        self.assertEqual(settings(sb, full)["review"]["points"], ["plan", "integration"])
        fast = new_task(sb, "stayfast", "--fast", jobs=())
        sb.sae("set", "stayfast", "review=spec,integration")
        sb.sae("set", "stayfast", "lane=fast")
        self.assertEqual(settings(sb, fast)["review"]["points"], ["spec", "integration"])

    def test_review_changes_never_change_the_lane_and_make_the_review_due(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "reviewed", "--fast", jobs=())
        sb.sae("set", "reviewed", "review=spec,integration")
        self.assertEqual(settings(sb, task)["lane"], "fast")
        # due after a clean check; in the fast lane that check covers the jobs (fast.md step 5)
        self.assertNotIn("REVIEW-SPEC", sb.sae("check", "reviewed", code=3).stdout)
        self.assertNotIn("REVIEW-SPEC", sb.sae("next", "reviewed").stdout)
        sb.sae("job", "add", "reviewed", "A", "--kind", "implementation")
        sb.job_file(task, "A")
        self.assertIn("REVIEW-SPEC is due", sb.sae("check", "reviewed").stdout)
        self.assertIn("REVIEW-SPEC", sb.sae("next", "reviewed").stdout)
        sb.sae("set", "reviewed", "review=off")
        self.assertEqual(settings(sb, task)["lane"], "fast")

    def test_lane_and_review_in_one_call_leave_the_review_to_the_owner_in_either_order(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        for slug, pairs in (("one", ["lane=fast", "review=spec,integration"]), ("two", ["review=spec,integration", "lane=fast"])):
            task = new_task(sb, slug, jobs=())
            sb.sae("set", slug, *pairs)
            self.assertEqual((settings(sb, task)["lane"], settings(sb, task)["review"]["points"]),
                             ("fast", ["spec", "integration"]))

    def test_a_switch_keeps_jobs_and_recorded_approvals(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "keep", "--fast", jobs=("A", "B"))
        sb.sae("set", "keep", "review=integration")
        sb.sae("approve", "keep", "spec")
        sb.sae("set", "keep", "lane=full")  # planning, plan not approved: allowed
        state = sb.state(task)
        self.assertEqual(sorted(state["jobs"]), ["A", "B"])
        self.assertEqual(list(state["task"]["approvals"]), ["spec"])
        self.assertEqual(state["task"]["phase"], "planning")
        self.assertEqual(settings(sb, task)["review"]["points"], DEFAULT_POINTS)

    def test_a_switch_removes_a_pending_spec_review_and_the_pair_then_passes(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "leftover", jobs=("A",))
        sb.sae("approve", "leftover", "spec", code=3)  # the full flow adds REVIEW-SPEC
        self.assertEqual(sb.state(task)["jobs"]["REVIEW-SPEC"]["status"], "pending")
        out = sb.sae("set", "leftover", "lane=fast").stdout
        self.assertIn("Removed REVIEW-SPEC", out)
        self.assertNotIn("REVIEW-SPEC", sb.state(task)["jobs"])
        self.assertIn("job.removed", [e["type"] for e in sb.events(task)])
        sb.sae("approve", "leftover", "spec", "plan")
        self.assertEqual(approval_events(sb, task), ["spec.approved", "plan.approved"])

    def test_a_switch_keeps_a_dispatched_spec_review(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "ran", jobs=("A",))
        sb.sae("dispatch", "ran", "REVIEW-SPEC")
        self.assertNotIn("Removed", sb.sae("set", "ran", "lane=fast").stdout)
        self.assertEqual(sb.state(task)["jobs"]["REVIEW-SPEC"]["status"], "running")
        self.assertIn("REVIEW-SPEC is running", sb.sae("approve", "ran", "spec", "plan", code=3).stderr)

    def test_a_switch_in_planning_removes_a_pending_plan_review(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "planleft", jobs=("A",))
        sb.sae("set", "planleft", "review=plan,integration")
        sb.sae("approve", "planleft", "spec")
        sb.sae("approve", "planleft", "plan", code=3)  # adds REVIEW-PLAN
        self.assertIn("REVIEW-PLAN", sb.state(task)["jobs"])
        self.assertEqual(sb.json("set", "planleft", "lane=fast")["removed"], ["REVIEW-PLAN"])
        sb.sae("approve", "planleft", "plan")
        self.assertIn("plan", sb.state(task)["task"]["approvals"])

    def test_an_ordinary_settings_change_keeps_its_json_fields(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        new_task(sb, "plainset", jobs=("A",))
        data = sb.json("set", "plainset", "interaction=auto")
        self.assertEqual(set(data), {"changes", "settings"})
        self.assertEqual(data["settings"]["lane"], "full")

    def test_help_names_the_lane(self):
        sb = self.sandbox()
        self.assertIn("lane (fast|full", sb.sae("set", "--help").stdout)
        self.assertIn("--fast", sb.sae("new", "--help").stdout)
        approve = sb.sae("approve", "--help").stdout
        self.assertIn("approve claims-status spec plan", approve)
        self.assertIn("plan review point is on", approve)


ENTRY = "ENTRY MESSAGE FOR THE OWNER"


def entry_line(text: str) -> str:
    return next(line for line in text.splitlines() if line.startswith(ENTRY))


class EntryMessageTests(SaeTestCase):
    """[FAST-ENTRY], AMEND-1: sae prints the entry message; its reviews follow the preset."""

    def test_new_fast_prints_the_entry_message_from_the_preset_after_the_hint(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        out = sb.sae("new", "Fast one", "--slug", "entry", "--fast").stdout
        task = re.search(r"^Task: (\S+)", out, re.M).group(1)
        self.assertIn("Fast lane: load references/modes/fast.md.", out)
        self.assertEqual(entry_line(out), fast_lane_entry_message(task, FAST_REVIEW_POINTS))
        made = sb.json("new", "Fast two", "--slug", "entry2", "--fast")
        self.assertEqual(made["entry_message"], fast_lane_entry_message(made["task"], FAST_REVIEW_POINTS))
        self.assertNotIn(ENTRY, sb.sae("new", "Plain", "--slug", "plainentry").stdout)

    def test_a_switch_to_the_fast_lane_prints_it_and_the_same_lane_does_not(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "switchentry", jobs=())
        self.assertEqual(entry_line(sb.sae("set", "switchentry", "lane=fast").stdout),
                         fast_lane_entry_message(task, FAST_REVIEW_POINTS))
        self.assertNotIn(ENTRY, sb.sae("set", "switchentry", "lane=fast").stdout)
        self.assertNotIn("entry_message", sb.json("set", "switchentry", "lane=fast"))
        self.assertNotIn(ENTRY, sb.sae("set", "switchentry", "lane=full").stdout)
        new_task(sb, "bornfast", "--fast", jobs=())
        self.assertNotIn(ENTRY, sb.sae("set", "bornfast", "lane=fast").stdout)
        self.assertNotIn(ENTRY, sb.sae("set", "bornfast", "review=spec,integration").stdout)

    def test_the_message_names_the_reviews_of_the_preset_and_follows_it(self):
        preset = fast_lane_entry_message("t", FAST_REVIEW_POINTS)
        skips, keeps = re.search(r"It skips (.*?)\. It keeps (.*?)\.", preset).groups()
        self.assertIn("the integration review", keeps)
        for name in ("the spec review", "the plan review", "job reviews"):
            self.assertIn(name, skips)
            self.assertNotIn(name, keeps)
        self.assertIn("can ask for a review before the start", preset)
        other = fast_lane_entry_message("t", ("spec", "plan", "all-jobs"))
        skips, keeps = re.search(r"It skips (.*?)\. It keeps (.*?)\.", other).groups()
        self.assertIn("the integration review", skips)
        self.assertIn("the spec review", keeps)
        self.assertIn("job reviews", keeps)
        self.assertNotIn("can ask for a review before the start", other)  # the plan review point already asks

    def test_a_switch_with_review_points_in_the_same_call_names_those_points(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "ownpoints", jobs=())
        out = sb.sae("set", "ownpoints", "lane=fast", "review=spec,integration").stdout
        self.assertEqual(entry_line(out), fast_lane_entry_message(task, ["spec", "integration"]))
        self.assertIn("the owner's ok starts execution.", entry_line(out))

    def test_with_the_plan_review_point_the_ok_starts_the_plan_review_not_execution(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "planpoint", jobs=())
        line = entry_line(sb.sae("set", "planpoint", "lane=fast", "review=plan,integration").stdout)
        self.assertEqual(line, fast_lane_entry_message(task, ["plan", "integration"]))
        self.assertIn("the owner's ok starts the plan review; execution follows once the review is settled "
                      "and the plan is approved.", line)
        self.assertNotIn("ok starts execution", line)


class ApproveBothTests(ReviewFlowCase):
    def test_both_gates_in_one_call_for_a_two_job_fast_lane_task_without_plan_md(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "pair", "--fast", jobs=("A", "B"))
        self.assertFalse((sb.task_dir(task) / "plan.md").exists())
        out = sb.sae("approve", "pair", "spec", "plan").stdout
        self.assertIn("Spec and plan approved by", out)
        self.assertNotIn("plan.md", out)
        self.assertNotIn("Riskiest", out)
        self.assertIn(f"sae start {task}", out)
        state = sb.state(task)
        self.assertEqual((state["task"]["phase"], sorted(state["task"]["approvals"])), ("planning", ["plan", "spec"]))
        self.assertEqual(approval_events(sb, task), ["spec.approved", "plan.approved"])
        self.assertNotIn("plan.md", sb.sae("check", "pair").stdout)
        sb.sae("start", "pair")
        self.assertEqual(sb.state(task)["task"]["phase"], "executing")

    def test_the_json_answer_names_both_gates(self):
        sb = self.sandbox()
        new_task(sb, "jsonboth", "--fast")
        data = sb.json("approve", "jsonboth", "spec", "plan")
        self.assertEqual((data["approved"], data["gates"], data["phase"]), ("spec plan", ["spec", "plan"], "planning"))

    def test_single_approvals_keep_their_json_fields(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        new_task(sb, "jsonone", jobs=("A",))
        sb.sae("set", "jsonone", "review=integration")
        fields = {"approved", "by", "phase", "warnings"}  # as before the fast lane
        self.assertEqual(set(sb.json("approve", "jsonone", "spec")), fields)
        self.assertEqual(set(sb.json("approve", "jsonone", "plan")), fields)

    def test_the_full_flow_keeps_its_warning_and_single_approvals_work_as_before(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "full", jobs=("A", "B"))
        sb.sae("set", "full", "review=integration")
        out = sb.sae("approve", "full", "spec").stdout
        self.assertIn("Next: planning: load references/modes/plan.md", out)
        self.assertNotIn("fast.md", out)
        self.assertIn('plan.md has no "Riskiest assumptions" section', sb.sae("check", "full").stdout)
        out = sb.sae("approve", "full", "plan").stdout
        self.assertIn('warning: plan.md has no "Riskiest assumptions" section', out)
        self.assertEqual(approval_events(sb, task), ["spec.approved", "plan.approved"])

    def test_the_combined_call_works_in_the_full_flow_and_keeps_its_warning(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "fullboth", jobs=("A", "B"))
        sb.sae("set", "fullboth", "review=integration")
        out = sb.sae("approve", "fullboth", "spec", "plan").stdout
        self.assertIn('warning: plan.md has no "Riskiest assumptions" section', out)
        self.assertEqual(sb.state(task)["task"]["phase"], "planning")
        self.assertIn("plan", sb.state(task)["task"]["approvals"])

    def test_the_single_spec_approval_in_the_fast_lane_names_fast_md(self):
        sb = self.sandbox()
        new_task(sb, "single", "--fast", jobs=())
        self.assertIn("Next: planning: load references/modes/fast.md", sb.sae("approve", "single", "spec").stdout)

    def test_no_jobs_refuses_with_exit_3_and_records_nothing(self):
        sb = self.sandbox()
        task = new_task(sb, "nojobs", "--fast", jobs=())
        proc = sb.sae("approve", "nojobs", "spec", "plan", code=3)
        self.assertIn("is not covered by any job", proc.stderr)
        self.assert_nothing_approved(sb, task)

    def assert_nothing_approved(self, sb: Sandbox, task: str) -> None:
        state = sb.state(task)
        self.assertEqual((state["task"]["phase"], state["task"]["approvals"]), ("shaping", {}))
        self.assertEqual(approval_events(sb, task), [])

    def test_a_valid_spec_with_a_job_covering_an_unknown_requirement_is_refused(self):
        sb = self.sandbox()
        task = new_task(sb, "unknownreq", "--fast", jobs=())
        sb.sae("job", "add", "unknownreq", "A", "--kind", "implementation")
        sb.job_file(task, "A", covers=["TEST-REQ", "NO-SUCH-REQ"])
        # the read-only check before the one stop shows the same error ([FAST-MODE-FILE])
        self.assertIn("A: covers [NO-SUCH-REQ], which does not exist", sb.sae("check", "unknownreq", code=3).stdout)
        proc = sb.sae("approve", "unknownreq", "spec", "plan", code=3)
        self.assertIn("A: covers [NO-SUCH-REQ], which does not exist", proc.stderr)
        self.assert_nothing_approved(sb, task)
        checks = [(e["type"], e["errors"]) for e in sb.events(task) if e["type"] in ("spec.checked", "plan.checked")]
        self.assertEqual(checks, [("spec.checked", 0), ("plan.checked", 1)])  # each gate its own counts
        sb.sae("approve", "unknownreq", "spec")  # the single spec approval needs the spec to be clean only
        self.assertEqual(sb.state(task)["task"]["phase"], "planning")

    def test_a_valid_spec_with_a_requirement_no_job_covers_is_refused(self):
        sb = self.sandbox()
        task = new_task(sb, "uncovered", "--fast", jobs=())
        sb.sae("job", "add", "uncovered", "A", "--kind", "implementation")
        sb.job_file(task, "A", covers=[])
        self.assert_check_and_pair_refuse(sb, task, "requirement [TEST-REQ] is not covered by any job")

    def test_a_valid_spec_and_no_jobs_fail_the_check_as_the_pair_does(self):
        sb = self.sandbox()
        task = new_task(sb, "emptyplan", "--fast", jobs=())
        self.assert_check_and_pair_refuse(sb, task, "requirement [TEST-REQ] is not covered by any job")

    def test_removing_the_sole_job_fails_the_check_again(self):
        sb = self.sandbox()
        task = new_task(sb, "dropped", "--fast")
        sb.sae("check", "dropped")  # exit 0: the job covers the requirement
        sb.sae("job", "remove", "dropped", "A", "--reason", "revised at the one stop")
        self.assert_check_and_pair_refuse(sb, task, "requirement [TEST-REQ] is not covered by any job")

    def test_a_spec_with_errors_checks_the_spec_only_while_drafting(self):
        sb = self.sandbox()
        new_task(sb, "drafting", "--fast", jobs=(), spec=MIN_SPEC + "\n### [bad id] Lower case\n")
        out = sb.sae("check", "drafting", code=3).stdout
        self.assertIn("invalid ID [bad id]", out)
        self.assertNotIn("not covered", out)

    def test_the_full_flow_checks_only_the_spec_in_shaping(self):
        sb = self.sandbox()
        new_task(sb, "fullshape", jobs=())
        self.assertIn("Check passed", sb.sae("check", "fullshape").stdout)

    def assert_check_and_pair_refuse(self, sb: Sandbox, task: str, error: str) -> None:
        """`sae check` before the one stop and `sae approve spec plan` report the same error ([FAST-MODE-FILE])."""
        self.assertIn(f"error: {error}", sb.sae("check", task, code=3).stdout)
        self.assertIn(error, sb.sae("approve", task, "spec", "plan", code=3).stderr)
        self.assert_nothing_approved(sb, task)

    def test_an_open_research_job_refuses_the_pair(self):
        sb = self.sandbox()
        task = new_task(sb, "research", "--fast", jobs=("A",))
        sb.sae("job", "add", "research", "LOOK", "--kind", "research")
        sb.job_file(task, "LOOK")
        proc = sb.sae("approve", "research", "spec", "plan", code=3)
        self.assertIn("LOOK not done", proc.stderr)  # the rule of `approve plan`, in shaping
        self.assert_nothing_approved(sb, task)

    def test_the_gates_must_be_named_in_order_and_once(self):
        sb = self.sandbox()
        new_task(sb, "order", "--fast")
        for gates in (("plan", "spec"), ("spec", "spec"), ("plan", "plan")):
            self.assertIn("Name one gate, or both in this order", sb.sae("approve", "order", *gates, code=1).stderr)
        self.assertEqual(sb.state(sb.json("status", "order")["task"])["task"]["approvals"], {})

    def test_the_pair_needs_shaping(self):
        sb = self.sandbox()
        new_task(sb, "planning", "--fast")
        sb.sae("approve", "planning", "spec")
        proc = sb.sae("approve", "planning", "spec", "plan", code=1)
        self.assertIn("together needs phase shaping; the task is in planning", proc.stderr)
        self.assertIn("sae approve", proc.stderr)
        sb.sae("approve", "planning", "plan")  # the single approval goes on

    def test_a_plan_review_point_refuses_the_pair_and_names_the_single_approvals(self):
        sb = self.sandbox()
        task = new_task(sb, "planreview", "--fast")
        sb.sae("set", "planreview", "review=plan,integration")
        proc = sb.sae("approve", "planreview", "spec", "plan", code=3)
        self.assertIn(f"sae approve {task} spec", proc.stderr)
        self.assertIn(f"sae approve {task} plan", proc.stderr)
        self.assertIn("plan review", proc.stderr)
        self.assert_nothing_approved(sb, task)
        self.assertNotIn("REVIEW-PLAN", sb.state(task)["jobs"])
        # the way it names works: the plan review is due in planning
        sb.sae("approve", "planreview", "spec")
        self.assertIn("REVIEW-PLAN is due", sb.sae("check", "planreview").stdout)

    def test_the_hint_in_shaping_names_the_pair_unless_a_plan_review_is_on(self):
        sb = self.sandbox()
        task = new_task(sb, "hint", "--fast")
        text = sb.sae("status", "hint").stdout
        self.assertIn(f"Then (fast lane, references/modes/fast.md):\n  sae approve {task} spec plan", text)
        self.assertIn(f"sae approve {task} spec plan", sb.sae("next", "hint").stdout)
        sb.sae("set", "hint", "review=plan,integration")
        text = sb.sae("status", "hint").stdout
        self.assertIn(f"Then (fast lane, references/modes/fast.md):\n  sae approve {task} spec\n", text + "\n")
        self.assertNotIn("spec plan", text)

    def test_the_hint_in_planning_and_for_the_full_flow(self):
        sb = self.sandbox()
        task = new_task(sb, "hint2", "--fast")
        sb.sae("set", "hint2", "review=plan,integration")
        sb.sae("approve", "hint2", "spec")
        sb.json("dispatch", "hint2", "REVIEW-PLAN")  # the due plan review first; its result is collected below
        self.review_result(sb, task, "REVIEW-PLAN", "plan")
        text = sb.sae("status", "hint2").stdout
        self.assertIn(f"Then (fast lane, references/modes/fast.md):\n  sae approve {task} plan", text)
        full = new_task(sb, "hintfull")
        text = sb.sae("status", "hintfull").stdout
        self.assertIn(f"sae check {full}\nThen:\n  sae approve {full} spec", text)
        self.assertNotIn("fast.md", text)

    def review_result(self, sb: Sandbox, task: str, review: str, target: str) -> None:
        sb.result(task, f"reviews/{review}.md", target=target, verdict="pass")
        sb.sae("collect", task, review)

    def test_a_spec_review_blocks_the_pair_until_it_is_collected(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "specreview", "--fast", jobs=("A", "B"))
        sb.sae("set", "specreview", "review=spec,integration")
        proc = sb.sae("approve", "specreview", "spec", "plan", code=3)  # REVIEW-SPEC is added, not collected
        self.assertIn("REVIEW-SPEC is pending", proc.stderr)
        self.assertIn(f"sae dispatch {task} REVIEW-SPEC", proc.stderr)
        self.assert_nothing_approved(sb, task)
        sb.sae("dispatch", "specreview", "REVIEW-SPEC")
        proc = sb.sae("approve", "specreview", "spec", "plan", code=3)  # dispatched, not collected
        self.assertIn("REVIEW-SPEC is running", proc.stderr)
        self.assert_nothing_approved(sb, task)
        self.review_result(sb, task, "REVIEW-SPEC", "spec")
        out = sb.sae("approve", "specreview", "spec", "plan").stdout
        self.assertIn("Spec and plan approved by", out)
        self.assertEqual(approval_events(sb, task), ["spec.approved", "plan.approved"])
        sb.sae("start", "specreview")
        self.assertEqual(sb.state(task)["task"]["phase"], "executing")


class JobReviewNoticeTests(ReviewFlowCase):
    def started(self, sb: Sandbox, slug: str, *extra: str, settings_args=(), late_settings=()) -> str:
        """A two-job task, settings changed before the approval and after the start."""
        task = new_task(sb, slug, *extra, jobs=("A", "B"))
        if settings_args:
            sb.sae("set", slug, *settings_args)
        sb.sae("approve", slug, "spec", "plan")
        sb.sae("start", slug)
        if late_settings:
            sb.sae("set", slug, *late_settings)
        return task

    def test_the_first_job_of_a_fast_lane_task_gets_the_notice_once(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = self.started(sb, "notice", "--fast")
        first = sb.json("dispatch", "notice", "A")
        text = (f"NOTICE FOR THE OWNER (pass it on once, in your next message): this task runs in the fast lane, so job "
                "reviews are off: each job merges without a review of its own, and the integration review at the end "
                "still checks the whole change. They can ask you to turn job reviews on; on their word only, run: "
                f"sae set {task} review=all-jobs,integration")
        self.assertEqual(first["owner_notice"], text)
        self.assertNotIn("NOTICE FOR THE OWNER", first["prompt"])  # for the orchestrator, not for the worker
        plain = sb.sae("dispatch", "notice", "B").stdout  # the second job, in the text form
        self.assertNotIn("NOTICE", plain)
        self.assertNotIn("owner_notice", sb.json("next", "notice"))
        self.assertNotIn("owner_notice", sb.json("dispatch", "notice", "A", "--resume", "--reason", "again"))  # a repeat

    def test_the_text_form_prints_the_notice_between_the_routing_line_and_the_prompt(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = self.started(sb, "textform", "--fast")
        out = sb.sae("dispatch", "textform", "A").stdout
        lines = out.splitlines()
        self.assertTrue(lines[0].startswith("HARNESS: "))
        self.assertTrue(lines[1].startswith("ROUTING: "))
        self.assertTrue(lines[2].startswith("NOTICE FOR THE OWNER"))
        self.assertEqual(lines[3], "PROMPT:")
        self.assertIn(f"review=all-jobs,integration", lines[2])

    def test_with_review_off_the_notice_names_no_integration_review(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = self.started(sb, "off", "--fast", late_settings=["review=off"])
        notice = sb.json("dispatch", "off", "A")["owner_notice"]
        self.assertNotIn("integration", notice)
        self.assertIn("each job merges without a review of its own. They can ask you", notice)
        self.assertTrue(notice.endswith(f"sae set {task} review=all-jobs"))

    def test_the_command_to_turn_reviews_on_keeps_the_points_the_owner_has(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = self.started(sb, "points", "--fast", late_settings=["review=spec,integration"])
        self.assertIn(f"sae set {task} review=spec,all-jobs,integration", sb.json("dispatch", "points", "A")["owner_notice"])

    def test_no_notice_when_the_owner_has_job_reviews_on(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        for slug, points in (("selected", "review=selected-jobs,integration"), ("every", "review=all-jobs,integration")):
            self.started(sb, slug, "--fast", late_settings=[points])
            self.assertNotIn("owner_notice", sb.json("dispatch", slug, "A"))

    def test_no_notice_for_a_full_flow_task_with_job_reviews_off(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        self.started(sb, "plain", settings_args=["review=integration"])
        plain = sb.sae("dispatch", "plain", "A").stdout
        self.assertNotIn("NOTICE", plain)
        self.assertNotIn("fast lane", plain)

    def test_no_notice_when_the_owner_turned_job_reviews_on_after_the_first_job(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        self.started(sb, "later", "--fast")
        self.assertIn("owner_notice", sb.json("dispatch", "later", "A"))
        sb.sae("set", "later", "review=all-jobs,integration")
        sb.sae("set", "later", "review=integration")  # off again: still no second notice
        self.assertNotIn("owner_notice", sb.json("dispatch", "later", "B"))

    def test_a_job_dispatched_in_shaping_or_a_decision_job_is_not_the_first(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "research", "--fast", jobs=("A",))
        sb.sae("job", "add", "research", "LOOK", "--kind", "research")
        sb.job_file(task, "LOOK")
        sb.json("dispatch", "research", "LOOK")  # a research job in shaping: not an execution job
        sb.result(task, "research/LOOK.md", status="done", summary="looked")
        sb.sae("collect", "research", "LOOK")
        sb.sae("approve", "research", "spec", "plan")
        sb.sae("start", "research")
        self.assertIn("owner_notice", sb.json("dispatch", "research", "A"))


@unittest.skipUnless(shutil.which("node"), "node runs the viewer scripts")
class ViewerMarkTests(ViewerServerCase):
    VIEW_JS = r"""
const vm = require("vm"), fs = require("fs");
const el = () => new Proxy({innerHTML: "", hidden: true, dataset: {}, style: {},
  classList: {toggle() {}, contains() { return false }, add() {}, remove() {}}, addEventListener() {}, querySelectorAll() { return [] }},
  {get: (t, k) => k in t ? t[k] : () => null});
const ctx = {console, setTimeout: () => 0, clearTimeout() {}, setInterval() {}, addEventListener() {}, history: {replaceState() {}},
  location: {hash: ""}, localStorage: {getItem() { return null }, setItem() {}},
  document: {hidden: false, title: "", documentElement: {dataset: {}}, body: el(), activeElement: null,
    querySelector: el, querySelectorAll: () => [], addEventListener() {}, createElement: el}};
ctx.window = ctx; vm.createContext(ctx);
for (const f of process.argv.slice(2, 5)) vm.runInContext(fs.readFileSync(f, "utf8"), ctx);
ctx.TASK = JSON.parse(fs.readFileSync(process.argv[5], "utf8"));
console.log(JSON.stringify(vm.runInContext(`readHash(); IDX = {sae: "sae", tasks: []}; S.repo = "R"; S.task = TASK.state.task.id;
  TASKS[S.task] = TASK; var g = graph(TASK), shape = g.cards.find(c => c.id === "@shape"), plan = g.cards.find(c => c.id === "@plan");
  ({shape: {r3: shape.r3 || "", tip: shape.tip}, plan: {r3: plan.r3 || "", tip: plan.tip}, svg: g.svg,
    card: headerCard(TASK), pairs: setPairs(TASK, settingsOf(TASK))})`, ctx)));
"""

    def render(self, sb: Sandbox, task: str, read_only: bool = False) -> dict:
        view = getattr(self, "_view", None) or self.view(sb, task)
        self._view = view
        code, data, _ = request(view["port"], "GET", f"/api/task?repo={view['repo']}&task={task}")
        self.assertEqual(code, 200, data)
        if read_only:  # the header card of a finished task is read-only: setPairs without the selects
            data["state"]["task"]["phase"] = "done"
        return run_node(self.VIEW_JS, "app.js", "task-views.js", "settings.js", data=data)

    def test_a_fast_lane_task_shows_the_mark_on_the_shape_card_and_in_the_task_settings_card(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "fastview", "--fast", jobs=("A", "B"))
        out = self.render(sb, task)
        self.assertEqual(out["shape"]["r3"], "⚡ fast lane")
        self.assertIn("Fast lane: spec and plan are approved together", out["shape"]["tip"])
        self.assertEqual(out["svg"].count("⚡ fast lane"), 1)  # on the Shape card only
        self.assertEqual(out["plan"]["r3"], "planned inline")  # the Plan card keeps its display
        self.assertIn("<span>lane</span> <b>⚡ fast lane</b>", out["card"])
        self.assertEqual(out["pairs"][0], ["lane", "⚡ fast lane"])

    def test_the_read_only_card_of_a_finished_fast_lane_task_shows_the_mark_too(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "fastdone", "--fast", jobs=("A",))
        out = self.render(sb, task, read_only=True)
        self.assertIn("<div><span>lane</span> <b>⚡ fast lane</b></div>", out["card"])
        self.assertNotIn("<select", out["card"])

    def test_a_full_flow_task_shows_no_mark(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "fullview", jobs=("A", "B"))
        out = self.render(sb, task)
        self.assertEqual(out["shape"]["r3"], "")
        self.assertNotIn("Fast lane", out["shape"]["tip"])
        self.assertNotIn("fast lane", out["svg"])
        self.assertEqual(out["plan"]["r3"], "planned inline")
        self.assertNotIn("lane", out["card"])
        self.assertNotIn("lane", [pair[0] for pair in out["pairs"]])

    def test_a_task_that_left_the_fast_lane_shows_no_mark(self):
        sb = self.sandbox(points=DEFAULT_POINTS)
        task = new_task(sb, "leftview", "--fast", jobs=())
        sb.sae("set", "leftview", "lane=full")
        out = self.render(sb, task)
        self.assertNotIn("fast lane", out["svg"])
        self.assertNotIn("lane", out["card"])


if __name__ == "__main__":
    unittest.main()
