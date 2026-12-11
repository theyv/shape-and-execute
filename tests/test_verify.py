"""CLI regressions for verify record reuse and process cleanup."""

from __future__ import annotations

import json
import os
import shlex
import signal
import subprocess
import sys
import time

from saetest import SAE, SaeTestCase, dispatch_workspace, fixture_job


class VerifyTests(SaeTestCase):
    def start(self, sb, jobs):
        task = sb.task_fixture("verify-jobs", {job: fixture_job("validation") for job in jobs})
        for job, commands in jobs.items():
            sb.job_file(task, job, verify=commands)
        sb.sae("start", task)
        return task

    def result(self, sb, task, job):
        sb.result(task, f"jobs/{job}.result.md", status="done", summary="checked",
                  validation="pass", changes="none")

    def record(self, sb, task, job):
        return json.loads((sb.task_dir(task) / "jobs" / f"{job}.verify.json").read_text())

    def test_collect_reuses_only_the_latest_matching_pass(self):
        sb = self.sandbox()
        calls = self.tmp / "calls"
        mode = self.tmp / "mode"
        mode.touch()
        commands = [f"echo first >> {shlex.quote(str(calls))}",
                    f"echo second >> {shlex.quote(str(calls))}; test -f {shlex.quote(str(mode))}"]
        cases = {
            "MATCH": commands,
            "NEW-HEAD": commands,
            "DIRTY-NOW": commands,
            "DIRTY-START": commands,
            "DIRTY-END": commands + ["touch dirty"],
            "MOVED": commands + ["git commit --allow-empty -qm moved"],
            "REORDERED": commands,
            "FAILURE": commands,
            "NO-RECORD": commands,
        }
        task = self.start(sb, cases)
        wt = sb.task_worktree(task)
        dirty = wt / "dirty"
        for job, declared in cases.items():
            with self.subTest(job=job):
                prompt = sb.json("dispatch", task, job)["prompt"]
                self.assertIn(f" verify {task} {job}", prompt)
                calls.write_text("")
                if job == "DIRTY-START":
                    dirty.touch()
                if job != "NO-RECORD":
                    sb.sae("verify", task, job, cwd=wt)
                    self.assertEqual(calls.read_text().splitlines(), ["first", "second"])
                    record = self.record(sb, task, job)
                    self.assertEqual(record["commands"], declared)
                    self.assertEqual(record["outcome"], "pass")
                    self.assertEqual(record["head_end"], sb.git("rev-parse", "HEAD", cwd=wt))
                    self.assertEqual(record["head_start"] != record["head_end"], job == "MOVED")
                    self.assertEqual(record["clean_start"], job != "DIRTY-START")
                    self.assertEqual(record["clean_end"], job not in ("DIRTY-START", "DIRTY-END"))
                if job in ("DIRTY-START", "DIRTY-END"):
                    dirty.unlink()
                if job == "NEW-HEAD":
                    sb.git("commit", "--allow-empty", "-qm", "new head", cwd=wt)
                if job == "DIRTY-NOW":
                    dirty.touch()
                if job == "REORDERED":
                    sb.job_file(task, job, verify=list(reversed(commands)))
                self.result(sb, task, job)
                if job == "FAILURE":
                    mode.unlink()
                    failed = sb.sae("collect", task, job, "--reverify", code=5)
                    self.assertIn("Verify failed (1 of", failed.stdout)
                    self.assertEqual(self.record(sb, task, job)["outcome"], "fail")
                    self.assertEqual(calls.read_text().splitlines(), ["first", "second"] * 2)
                    mode.touch()
                calls.write_text("")
                collected = sb.sae("collect", task, job)
                if job == "MATCH":
                    head = sb.git("rev-parse", "HEAD", cwd=wt)
                    self.assertIn(f"verify passed at {head}. Skipped re-run.", collected.stdout)
                    self.assertEqual(calls.read_text(), "")
                    skip = next(e for e in sb.events(task) if e["type"] == "job.verify_skipped")
                    self.assertEqual((skip["job"], skip["commit"], skip["commands"]), (job, head, commands))
                else:
                    order = ["second", "first"] if job == "REORDERED" else ["first", "second"]
                    self.assertEqual(calls.read_text().splitlines(), order)
                    self.assertEqual(self.record(sb, task, job)["outcome"], "pass")
                if dirty.exists():
                    dirty.unlink()

    def test_collect_refuses_a_pass_from_a_detached_job_worktree(self):
        sb = self.sandbox()
        calls = self.tmp / "calls"
        task = sb.task_fixture("verify-branch", {"WRITE": fixture_job(), "OTHER": fixture_job()})
        sb.job_file(task, "WRITE", verify=[f"git rev-parse HEAD >> {shlex.quote(str(calls))}"])
        sb.sae("start", task)
        workdir = dispatch_workspace(sb, task, "WRITE")
        branch = f"job/{task}/WRITE"
        sb.work(workdir, "write.txt", "first\n", "First commit")
        first = sb.git("rev-parse", "HEAD", cwd=workdir)
        sb.work(workdir, "write.txt", "second\n", "Second commit")
        tip = sb.git("rev-parse", f"refs/heads/{branch}", cwd=workdir)
        sb.git("switch", "--detach", first, cwd=workdir)
        sb.sae("verify", task, "WRITE")
        sb.result(task, "jobs/WRITE.result.md", status="done", summary="wrote",
                  validation="pass", changes="made")

        refused = sb.sae("collect", task, "WRITE", code=4)
        self.assertIn(f"git switch {branch}", refused.stderr)
        self.assertEqual(sb.state(task)["jobs"]["WRITE"]["status"], "running")
        self.assertEqual(calls.read_text().splitlines(), [first])

        sb.git("switch", branch, cwd=workdir)
        sb.sae("collect", task, "WRITE")
        self.assertEqual(calls.read_text().splitlines(), [first, tip])
        self.assertEqual(sb.git("show", f"task/{task}:write.txt"), "second")

    def test_finish_leaves_verify_logs_on_disk_and_out_of_the_commit(self):
        sb = self.sandbox()
        allow = self.tmp / "allow"
        commands = [f"echo diagnostic output; test -f {shlex.quote(str(allow))}"]
        task = self.start(sb, {"STANDALONE": commands, "FALLBACK": commands})
        wt = sb.task_worktree(task)
        ignore = wt / ".tasks" / ".gitignore"
        ignore.write_text(".lock\n/local-notes")
        for job in ("STANDALONE", "FALLBACK"):
            sb.sae("dispatch", task, job)
            self.result(sb, task, job)
        sb.sae("verify", task, "STANDALONE", code=5)
        sb.sae("collect", task, "FALLBACK", code=5)
        logs = {}
        for job in ("STANDALONE", "FALLBACK"):
            path = f"jobs/{job}.verify.log"
            logs[path] = (sb.task_dir(task) / path).read_bytes()
            self.assertIn(b"diagnostic output", logs[path])

        allow.touch()
        sb.sae("verify", task, "STANDALONE")
        sb.sae("collect", task, "STANDALONE")
        sb.sae("collect", task, "FALLBACK")
        sb.sae("finish", task)
        record = f".tasks/done/{task}"
        tree = sb.git("ls-tree", "-r", "--name-only", "HEAD", "--", record, cwd=wt).splitlines()
        self.assertIn("/local-notes", ignore.read_text().splitlines())
        self.assertEqual(sb.git("status", "--porcelain", "--", record, cwd=wt), "")
        for path, content in logs.items():
            self.assertNotIn(f"{record}/{path}", tree)
            self.assertEqual((wt / record / path).read_bytes(), content)
            self.assertIn(f"{record}/{path.removesuffix('.log')}.json", tree)

    def test_no_git_failure_log_and_retry_accounting(self):
        sb = self.sandbox(git=False)
        calls = self.tmp / "calls"
        allow = self.tmp / "allow"
        commands = [
            f"echo first >> {shlex.quote(str(calls))}; test -f {shlex.quote(str(allow))}",
            f"echo second >> {shlex.quote(str(calls))}",
        ]
        task = self.start(sb, {"EMPTY": [], "CHECK": commands})
        sb.sae("dispatch", task, "EMPTY")
        self.assertIn("no verify commands", sb.sae("verify", task, "EMPTY").stdout)
        sb.sae("dispatch", task, "CHECK")
        self.result(sb, task, "CHECK")
        failure = sb.sae("verify", task, "CHECK", code=5)
        self.assertIn("exit 1", failure.stdout)
        self.assertIn("CHECK.verify.log", failure.stdout)
        log = (sb.task_dir(task) / "jobs" / "CHECK.verify.log").read_text()
        self.assertIn("exit 1", log)
        self.assertEqual(calls.read_text().splitlines(), ["first"])
        self.assertEqual(self.record(sb, task, "CHECK")["commands"], commands[:1])
        self.assertFalse(any(e["type"] == "job.verify_failed" for e in sb.events(task)))
        self.assertIn("Verify failed (1 of", sb.sae("collect", task, "CHECK", code=5).stdout)
        self.assertEqual(self.record(sb, task, "CHECK")["commands"], commands[:1])
        resumed = sb.json("dispatch", task, "CHECK", "--resume", "--reason", "verify-failed")
        self.assertIn(f" verify {task} CHECK", resumed["prompt"])
        allow.touch()
        self.result(sb, task, "CHECK")
        sb.sae("verify", task, "CHECK")
        self.assertIsNone(self.record(sb, task, "CHECK")["head_end"])
        sb.sae("collect", task, "CHECK")
        self.assertEqual(calls.read_text().splitlines(), ["first", "first", "first", "second", "first", "second"])

    def test_verify_times_out_if_child_keeps_output_open_after_shell_exits(self):
        sb = self.sandbox()
        config = json.loads(sb.config.read_text())
        config["verify"]["timeout_s"] = 1
        sb.config.write_text(json.dumps(config))
        task = self.start(sb, {"CHECK": ["sleep 2 &"]})
        sb.sae("dispatch", task, "CHECK")
        self.result(sb, task, "CHECK")
        for action in ("verify", "collect"):
            with self.subTest(action=action):
                failed = sb.sae(action, task, "CHECK", code=5)
                self.assertIn("exit 124", failed.stdout)
                log = sb.task_dir(task) / "jobs" / "CHECK.verify.log"
                self.assertIn("timeout after 1 s", log.read_text())
                self.assertEqual(self.record(sb, task, "CHECK")["outcome"], "fail")

    def wait_for(self, condition):
        until = time.monotonic() + 8
        while not condition():
            if time.monotonic() > until:
                self.fail("Timed out waiting for verify processes")
            time.sleep(0.02)

    def running(self, pid):
        status = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True)
        return status.returncode == 0 and not status.stdout.lstrip().startswith("Z")

    def test_verify_guard_survives_interruption_and_cleans_up_timeouts(self):
        sb = self.sandbox()
        pids = self.tmp / "pids"
        block = self.tmp / "block"
        script = "\n".join([
            "import os, subprocess, sys, time",
            "from pathlib import Path",
            "pids = Path(sys.argv[2])",
            "if Path(sys.argv[1]).exists():",
            "    child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])",
            "    pids.write_text(f'{os.getppid()} {os.getpid()} {child.pid}\\n')",
            "    time.sleep(60)",
            "elif pids.exists():",
            "    for pid in pids.read_text().split()[1:]:",
            "        status = subprocess.run(['ps', '-o', 'stat=', '-p', pid], capture_output=True, text=True)",
            "        if status.returncode == 0 and not status.stdout.lstrip().startswith('Z'):",
            "            sys.exit('previous command group is still active')",
        ])
        command = "exec " + shlex.join([sys.executable, "-c", script, str(block), str(pids)])
        task = self.start(sb, {"LONG": [command], "OTHER": ["true"]})
        for job in ("LONG", "OTHER"):
            sb.sae("dispatch", task, job)
        self.result(sb, task, "LONG")
        cases = [("verify", signal.SIGINT), ("verify", signal.SIGKILL), ("collect", signal.SIGKILL)]
        for action, sig in cases:
            with self.subTest(action=action, signal=sig):
                # The prior pass cannot be reused during or after an interrupted run.
                sb.sae("verify", task, "LONG")
                block.touch()
                launch = [sys.executable, str(SAE), action, task, "LONG"]
                if action == "collect":
                    launch.append("--reverify")
                retry = None
                with subprocess.Popen(launch, cwd=sb.repo, env=sb.env,
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as verifier:
                    paused = None
                    try:
                        self.wait_for(lambda: pids.exists() and pids.read_text().endswith("\n"))
                        supervisor, *group = map(int, pids.read_text().split())
                        self.assertTrue(all(self.running(pid) for pid in group))
                        self.assertEqual(self.record(sb, task, "LONG")["outcome"], "interrupted")
                        self.assertIn("a verify run is active", sb.sae("verify", task, "LONG", code=1).stderr)
                        if action == "verify":
                            self.assertIn("a verify run is active", sb.sae("collect", task, "LONG", code=1).stderr)
                            sb.sae("verify", task, "OTHER")
                            sb.sae("log", task, "decision", "Progress during verify", "--class", "routine")
                        block.unlink()
                        if sig == signal.SIGKILL:
                            # Keep the command group alive across CLI death until the retry checks the lock.
                            os.kill(supervisor, signal.SIGSTOP)
                            paused = supervisor
                        verifier.send_signal(sig)
                        verifier.wait(timeout=8)
                        if paused is not None:
                            self.assertEqual(verifier.returncode, -signal.SIGKILL)
                            self.assertTrue(all(self.running(pid) for pid in group))
                            retry = subprocess.run([sys.executable, str(SAE), "verify", task, "LONG"],
                                                   cwd=sb.repo, env=sb.env, capture_output=True,
                                                   text=True, timeout=8)
                    finally:
                        if verifier.poll() is None:
                            verifier.kill()
                        if paused is not None:
                            os.kill(paused, signal.SIGCONT)
                self.wait_for(lambda: not any(self.running(pid) for pid in [supervisor, *group]))
                sb.sae("verify", task, "LONG")
                pids.unlink()
                if retry is not None:
                    self.assertEqual(retry.returncode, 1, retry.stdout + retry.stderr)
                    self.assertIn("a verify run is active", retry.stderr)

        config = json.loads(sb.config.read_text())
        config["verify"]["timeout_s"] = 1
        sb.config.write_text(json.dumps(config))
        block.touch()
        failed = sb.sae("verify", task, "LONG", code=5)
        self.assertIn("exit 124", failed.stdout)
        self.assertIn("timeout after 1 s", (sb.task_dir(task) / "jobs" / "LONG.verify.log").read_text())
        group = [int(pid) for pid in pids.read_text().split()[1:]]
        self.wait_for(lambda: not any(self.running(pid) for pid in group))
        block.unlink()
        self.assertIn("verify passed", sb.sae("verify", task, "LONG").stdout)
