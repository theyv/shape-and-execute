"""Job verification, process exclusion and reusable records."""

from __future__ import annotations

import contextlib
import fcntl
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

from .common import EXIT_OK, EXIT_USAGE, EXIT_VERIFY, emit, fail, iso, write_atomic, write_json, read_json
from .config import cfg, load_config
from .gitutil import find_root, run
from .tasks import Task, as_list, job_meta, open_task, refuse_closed
from .workspaces import workspace_of


class VerifyOutcome(NamedTuple):
    commands: list[str]
    failed_command: str | None
    exit_code: int
    log: str


def verify_commands(task: Task, job_id: str) -> list[str]:
    return [str(command) for command in as_list(job_meta(task, job_id).get("verify"))]


@contextlib.contextmanager
def verify_guard(task: Task, job_id: str):
    folder = task.dir / "jobs" / ".verify-locks" / job_id
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / ".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            fail(EXIT_USAGE, f"{job_id}: a verify run is active.")
        # Close only. Unlocking explicitly would also unlock the supervisor's copy.
        yield lock.fileno()


def worktree_snapshot(task: Task, workdir: Path) -> tuple[str | None, bool]:
    if not task.info.get("git"):
        return None, False
    head = run(["git", "rev-parse", "--verify", "HEAD"], workdir)
    status = run(["git", "status", "--porcelain", "--untracked-files=all", "--",
                  ".", ":(top,exclude).tasks/"], workdir)
    return (head.stdout.strip() if head.returncode == 0 else None,
            status.returncode == 0 and not status.stdout)


def verify_record_path(task: Task, job_id: str) -> Path:
    return task.dir / "jobs" / f"{job_id}.verify.json"


def verify_log_path(task: Task, job_id: str) -> Path:
    return task.dir / "jobs" / f"{job_id}.verify.log"


def reusable_commit(task: Task, job_id: str, workdir: Path, commands: list[str]) -> str | None:
    try:
        record = read_json(verify_record_path(task, job_id))
    except (OSError, ValueError):
        return None
    if not isinstance(record, dict) or record.get("outcome") != "pass" or record.get("commands") != commands:
        return None
    head, clean = worktree_snapshot(task, workdir)
    if (head and clean and record.get("clean_start") is True and record.get("clean_end") is True
            and record.get("head_start") == record.get("head_end") == head):
        return head
    return None


def start_verify(task: Task, job_id: str, workdir: Path) -> dict:
    head, clean = worktree_snapshot(task, workdir)
    record = {"head_start": head, "head_end": None, "clean_start": clean, "clean_end": None,
              "commands": [], "outcome": "interrupted", "at": iso()}
    # Invalidate any previous pass even if the CLI dies before it can record the outcome.
    write_json(verify_record_path(task, job_id), record)
    return record


def run_command(command: str, workdir: Path, timeout: int, guard_fd: int) -> tuple[int, str]:
    helper = Path(__file__).with_name("verify_process.py")
    with subprocess.Popen([sys.executable, str(helper), command, str(timeout)], cwd=workdir,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          pass_fds=(guard_fd,), start_new_session=True) as supervisor:
        try:
            response = supervisor.stdout.read()
        finally:
            supervisor.stdin.close()
            supervisor.wait()
    if supervisor.returncode != 0:
        return supervisor.returncode, "Verify supervisor failed.\n"
    code, _, output = response.partition(b"\n")
    return int(code), output.decode(errors="replace")


def run_verify(commands: list[str], workdir: Path, config: dict, guard_fd: int) -> VerifyOutcome:
    timeout = cfg(config, "verify.timeout_s")
    attempted = []
    log = []
    for command in commands:
        attempted.append(command)
        code, output = run_command(command, workdir, timeout, guard_fd)
        log.append(f"$ {command}\nexit {code}\n{output}")
        if code != 0:
            return VerifyOutcome(attempted, command, code, "\n".join(log))
    return VerifyOutcome(attempted, None, 0, "")


def finish_verify(task: Task, job_id: str, workdir: Path, record: dict, end: tuple[str | None, bool],
                  outcome: VerifyOutcome) -> None:
    commands, command, code, log = outcome
    if code:
        write_atomic(verify_log_path(task, job_id), f"# verify {iso()} in {workdir}\n\n{log}")
    record.update(head_end=end[0], clean_end=end[1], commands=commands,
                  outcome="fail" if code else "pass", at=iso())
    if code:
        record.update(command=command, exit_code=code)
    write_json(verify_record_path(task, job_id), record)


def cmd_verify(args) -> int:
    root, _ = find_root()
    job_id = args.id
    with open_task(root, args.task, write=False) as task:
        task.job(job_id)
        if task.closed:
            refuse_closed(task.id, task.phase)
    with verify_guard(task, job_id) as guard_fd:
        with open_task(root, task.id) as current:
            job = current.job(job_id)
            commands = verify_commands(current, job_id)
            if not commands:
                emit(args, f"{job_id}: no verify commands.", {"job": job_id, "outcome": "no-commands"})
                return EXIT_OK
            if job["status"] != "running":
                fail(EXIT_USAGE, f"{job_id} is {job['status']}, not running.")
            config = load_config()
            workdir, _ = workspace_of(current, job_id, config)
            record = start_verify(current, job_id, workdir)
        outcome = run_verify(commands, workdir, config, guard_fd)
        end = worktree_snapshot(current, workdir)
        with open_task(root, task.id) as current:
            finish_verify(current, job_id, workdir, record, end, outcome)
        command, code = outcome.failed_command, outcome.exit_code
        data = {"job": job_id, **record}
        if code:
            log = verify_log_path(current, job_id)
            emit(args, f"Verify failed: `{command}` exit {code}.\nLog: {log}", {**data, "log": str(log)})
            return EXIT_VERIFY
        head = record["head_start"]
        at = f" at {head}" if head and head == record["head_end"] else ""
        emit(args, f"{job_id}: verify passed{at}.", data)
        return EXIT_OK


def register_verify(sub, command):
    p = command(sub, "verify", "Run and record a job's verify commands.",
                "Run after committing and before writing a done result. Exit 5 means a verify command failed.\n"
                "A verify failure here does not count toward the collect retry limit.",
                ["verify claims-status STATUS-API"], [0, 1, 2, 5], cmd_verify)
    p.add_argument("task")
    p.add_argument("id")
