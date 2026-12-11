"""CLI settings and viewer labels for the review-round and verify limits.
"""

from __future__ import annotations

import json
import shutil
import sys
import unittest

from saetest import SCRIPTS, SaeTestCase
from test_viewer_server import run_node

sys.path.insert(0, str(SCRIPTS))
from sae_lib.config import max_review_rounds, settings_errors  # noqa: E402

# app.js, task-views.js and settings.js in node: the editable header card, the read-only header
# pairs and the Task level of the Settings tab for one task's data.
SETTINGS_JS = r"""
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
console.log(JSON.stringify(vm.runInContext(`readHash(); S.repo = "R"; S.task = TASK.state.task.id; TASKS[S.task] = TASK;
  ({card: headerCard(TASK), pairs: setPairs(TASK, settingsOf(TASK)), tab: sxDefaults("task"),
    help: {verify: HELP.verify, rounds: HELP.rounds}})`, ctx)));
"""


class SettingTests(SaeTestCase):
    def test_new_task_sets_the_review_limit_and_checks_bounds(self):
        sb = self.sandbox()
        task = sb.new_task("Limits", "limits")
        path = sb.task_dir(task) / "settings.json"
        self.assertEqual(json.loads(path.read_text())["max_review_rounds"], 3)
        sb.sae("set", "limits", "max-review-rounds=0", code=1)
        sb.sae("set", "limits", "max-review-rounds=11", code=1)
        sb.sae("set", "limits", "max-review-rounds=x", code=1)
        sb.sae("set", "limits", "max-review-rounds=5")
        self.assertEqual(json.loads(path.read_text())["max_review_rounds"], 5)
        changed = [e for e in sb.events(task) if e["type"] == "settings.changed"]
        self.assertEqual(changed[-1]["changes"]["max_review_rounds"], [3, 5])
        self.assertIn("max-review-rounds (1-10, default 3", sb.sae("set", "--help").stdout)
        self.assertEqual(max_review_rounds({}), 3)
        self.assertEqual(settings_errors({"max_review_rounds": True})[-1],
                         "max_review_rounds must be an integer from 1 to 10")


def task_data(settings: dict, *, phase: str = "executing", default=None) -> dict:
    data = {"state": {"task": {"id": "2026-10-01-1000--limits", "phase": phase, "title": "Limits"}, "jobs": {}},
            "settings": settings, "settings_default_max_verify_failures": 3, "events": [], "files": []}
    if default is not None:
        data["settings_default_max_review_rounds"] = default
    return data


SETTINGS = {"schema": 2, "interaction": "auto", "max_verify_failures": 4,
            "levels": {"research": "balanced", "planning": "balanced", "execution": "balanced", "review": "balanced"},
            "review": {"points": ["integration"], "provider": "claude"}}


@unittest.skipUnless(shutil.which("node"), "node runs the viewer scripts")
class ViewerTests(unittest.TestCase):
    def render(self, data: dict) -> dict:
        return run_node(SETTINGS_JS, "app.js", "task-views.js", "settings.js", data=data)

    def test_settings_tab_names_both_limits_with_help(self):
        out = self.render(task_data({**SETTINGS, "max_review_rounds": 5}, default=3))
        self.assertIn("Tests verify limit", out["tab"])
        self.assertNotIn(">Verify limit<", out["tab"])
        self.assertIn("Max review rounds", out["tab"])
        self.assertIn('data-k="task|max-review-rounds" value="5"', out["tab"])
        self.assertIn('data-k="task|max-verify-failures" value="4"', out["tab"])
        self.assertIn("not review rounds", out["help"]["verify"])
        self.assertIn("<code>verify</code>", out["help"]["verify"])
        self.assertIn("changes-required", out["help"]["rounds"])
        # the header keeps the short "verify limit" and adds "review limit"
        self.assertIn("<span>verify limit</span> <b>4</b>", out["card"])
        self.assertIn("<span>review limit</span> <b>5</b>", out["card"])
        self.assertIn(["verify limit", 4], out["pairs"])
        self.assertIn(["review limit", 5], out["pairs"])


if __name__ == "__main__":
    unittest.main()
