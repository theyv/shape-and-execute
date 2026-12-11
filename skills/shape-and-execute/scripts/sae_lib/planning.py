"""Commands set, approve, check and job add|edit|remove|override."""

from __future__ import annotations

import json
import os

from .common import (
    DIFFICULTIES,
    EXIT_GATE,
    EXIT_OK,
    EXIT_USAGE,
    HARNESSES,
    INTERACTION_MODES,
    JOB_ID_RE,
    JOB_KINDS,
    LEVELS,
    Parser,
    REVIEW_POINTS,
    WRITER_KINDS,
    SaeError,
    changed_by,
    emit,
    fail,
    iso,
    write_atomic,
)
from .config import (
    FAST_REVIEW_POINTS,
    FIX_PROVIDERS,
    LANES,
    REVIEW_PROVIDERS,
    ROUTING_KEYS_HELP,
    SET_KEYS,
    TASK_DIFFICULTIES,
    apply_routing_key,
    default_review_points,
    fast_lane_entry_message,
    fix_provider,
    is_routing_key,
    lane_of,
    level_routing_errors,
    load_config,
    model_entry,
    mode_file,
    pair_error,
    parse_set_value,
    provider_configuration_errors,
    routing_layers,
    settings_card,
    settings_diff,
    settings_errors,
    task_difficulty,
)
from .gitutil import find_root, git_user
from .fix_answers import fix_answers_record
from .fix_loop import register_job_drop
from .graph import is_dropped, last_round, requires_changes, run_check
from .launch import register_job_park
from .routing import (
    PLANNER_ID,
    TASK_TARGETS,
    fix_harness_default,
    harness_route,
    override_key,
    planned_planner,
    planned_review_target,
    resolve_model,
    writer_for_fixes,
)
from .session_tokens import record_session_snapshot
from .tasks import Task, is_generated, job_file, new_job, open_task, template


def switch_lane(task: Task, new: dict, value: str) -> None:
    """`sae set <task> lane=fast|full` ([LANE-SETTING], [LANE-REVIEW-POINTS]): only in shaping and
    planning, until the plan is approved. Changes `new` in place: entering a lane sets its review
    points, leaving the fast lane restores the project's defaults; the same lane changes nothing
    more than the key, so an owner's own `review=` stays."""
    if value not in LANES:
        fail(EXIT_USAGE, f"lane is {' or '.join(LANES)}.")
    if task.phase not in ("shaping", "planning"):
        fail(EXIT_USAGE, f"The lane changes only in shaping or planning; this task is {task.phase}.")
    if "plan" in task.info["approvals"]:
        fail(EXIT_USAGE, "The plan is approved, so the lane is fixed: it changes only until the plan is approved.")
    if lane_of(new) != value:  # only a change of lane touches the points; entering needs no config
        new["review"]["points"] = (list(FAST_REVIEW_POINTS) if value == "fast"
                                   else default_review_points(load_config(), task.root))
    new["lane"] = value


def retire_gate_reviews(task: Task, points: list[str]) -> list[str]:
    """On entering the fast lane ([LANE-REVIEW-POINTS]): removes each spec or plan review whose
    point is now off and that was never dispatched, so it cannot block the approval. A review that
    ran or runs stays, with its record: the orchestrator collects it and brings it to the one stop."""
    removed = [i for i, j in task.jobs.items()
               if j["kind"] == "review" and j.get("target") in ("spec", "plan") and j["target"] not in points
               and j["status"] == "pending" and not j["attempts"]
               and not any(i in other["needs"] for other in task.jobs.values())]
    for job_id in removed:
        job = task.jobs.pop(job_id)
        task.event("job.removed", job=job_id, kind=job["kind"], reason="the fast lane turned its review point off",
                   by="sae")
    return removed


def cmd_set(args) -> int:
    root, _ = find_root()
    with open_task(root, args.task) as task:
        new = json.loads(json.dumps(task.settings))
        routing_changed = False
        # the lane first: its review points are a preset, so a `review=` in the same call wins
        for pair in sorted(args.pairs, key=lambda p: not p.startswith("lane=")):
            if "=" not in pair:
                fail(EXIT_USAGE, f"Expected key=value, got {pair!r}. Keys: {', '.join(SET_KEYS)}, ask-signal, lane, "
                                 f"{ROUTING_KEYS_HELP}.")
            key, value = pair.split("=", 1)
            if key == "lane":  # a task-only key ([LANE-SETTING])
                switch_lane(task, new, value)
                continue
            if key == "ask-signal":  # a task-only key ([ASK-SETTING]); unset follows the interaction mode
                if value not in ("on", "off", "unset"):
                    fail(EXIT_USAGE, "ask-signal is on, off or unset.")
                if value == "unset":
                    new.pop("ask_signal", None)
                else:
                    new["ask_signal"] = value
                continue
            if is_routing_key(key):
                routing = new.setdefault("routing", {})
                apply_routing_key(routing, key, value)
                if not routing:
                    del new["routing"]
                routing_changed = True
                continue
            if key not in SET_KEYS:
                fail(EXIT_USAGE, f"Unknown key {key!r}. Keys: {', '.join(SET_KEYS)}, ask-signal, lane, "
                                 f"{ROUTING_KEYS_HELP}.")
            path = SET_KEYS[key]
            node = new
            for part in path[:-1]:
                node = node[part]
            node[path[-1]] = parse_set_value(key, value)
        errors = settings_errors(new)
        provider = fix_provider(new)
        if not errors and provider in HARNESSES and provider != fix_provider(task.settings):
            errors += provider_configuration_errors(load_config(), provider, "fix_provider")
        if not errors and routing_changed and new.get("routing"):
            config = load_config()
            errors = level_routing_errors(config, new["routing"], "routing",
                                          routing_layers(config, task.root, new))
        if errors:
            fail(EXIT_USAGE, "Invalid settings: " + "; ".join(errors))
        changes = settings_diff(task.settings, new)
        entered_fast = lane_of(task.settings) == "full" and lane_of(new) == "fast"  # a switch only ([FAST-ENTRY])
        if changes:
            task.write_settings(new)
            task.event("settings.changed", changes=changes, by=changed_by())
        retired = retire_gate_reviews(task, new["review"]["points"]) if entered_fast else []
        card = settings_card(new, task.info.get("orchestrator_harness"),
                             title="Settings" if changes else "Settings (unchanged)")
        data = {"settings": new, "changes": changes}
        if retired:
            data["removed"] = retired
            card += f"\nRemoved {', '.join(retired)}: not dispatched, and its review point is now off."
        if entered_fast:
            data["entry_message"] = fast_lane_entry_message(task.id, new["review"]["points"])
            card += f"\n{data['entry_message']}"
        emit(args, card, data)
    return EXIT_OK


GATE_ORDERS = (("spec",), ("plan",), ("spec", "plan"))


def uncollected_review(task: Task, target: str) -> str | None:
    """The spec or plan review that exists and is not done: an approval waits for it."""
    return next((i for i, j in task.jobs.items()
                 if j["kind"] == "review" and j.get("target") == target and j["status"] != "done"), None)


def plan_refusal(task: Task) -> str | None:
    """Why the plan cannot be approved after a clean check, or None: an unfinished planning or
    research job, or no job that does work. The one rule behind `approve plan` and
    `approve spec plan`, so the two cannot drift apart."""
    open_jobs = [i for i, j in task.jobs.items()
                 if j["kind"] in ("planning", "research") and j["status"] != "done"]
    if open_jobs:
        return f"Approval refused: {', '.join(open_jobs)} not done."
    if not any(not is_generated(i, j) and j["kind"] not in ("planning", "research") for i, j in task.jobs.items()):
        return (f"Approval refused: the plan has no jobs. Add one:\n"
                f"  sae job add {task.id} <ID> --kind implementation")
    return None


def cmd_approve(args) -> int:
    root, _ = find_root()
    gates = tuple(args.gates)
    if gates not in GATE_ORDERS:
        fail(EXIT_USAGE, "Name one gate, or both in this order: spec | plan | spec plan.")
    both = len(gates) == 2
    with open_task(root, args.task) as task:
        if both and task.phase != "shaping":
            hint = f" Approve the plan alone: sae approve {task.id} plan" if task.phase == "planning" else ""
            fail(EXIT_USAGE, f"Approving spec and plan together needs phase shaping; the task is in {task.phase}.{hint}")
        if gates == ("spec",) and task.phase != "shaping":
            fail(EXIT_USAGE, f"Spec approval needs phase shaping; the task is in {task.phase}.")
        if gates == ("plan",) and task.phase != "planning":
            fail(EXIT_USAGE, f"Plan approval needs phase planning; the task is in {task.phase}.")
        if "spec" in gates and not (task.dir / "intent.md").exists():
            fail(EXIT_GATE, "intent.md is missing.")
        if both and "plan" in task.settings["review"]["points"]:  # REVIEW-PLAN runs only in planning
            fail(EXIT_GATE, "Approval refused: the plan review point is on, and the plan review runs only in "
                            f"planning, after the spec is approved. Approve one gate at a time:\n"
                            f"  sae approve {task.id} spec\n  sae approve {task.id} plan")
        errors, warnings, added = run_check(task, plan_too=both)
        task.save()  # keep the check event and a materialized review even when the gate refuses
        report = check_text(errors, warnings, added)
        if errors:
            fail(EXIT_GATE, f"{report}\nApproval refused: fix the errors first.")
        for target in gates:
            pending = uncollected_review(task, target)
            if pending:
                fail(EXIT_GATE, f"{report}\nApproval refused: {pending} is {task.jobs[pending]['status']}. "
                                f"Dispatch and collect it first: sae dispatch {task.id} {pending}")
        if "plan" in gates:
            refusal = plan_refusal(task)
            if refusal:
                fail(EXIT_GATE, refusal)
        by = git_user(root)
        phase_before = task.phase
        for gate in gates:
            task.info["approvals"][gate] = {"at": iso(), "by": by}
            if gate == "spec":
                task.info["phase"] = "planning"
            task.event(f"{gate}.approved", by=by)
        record_session_snapshot(task, "approve " + " ".join(gates), phase_before)  # [MAIN-TOKENS]
        if "plan" in gates:
            follow = (f"Next:\n  sae start {task.id}\n"
                      f"Another session:\n  sae start {task.id} --harness claude|codex")  # [RESUME-HARNESS-HINT]
        else:
            follow = f"Next: planning: load {mode_file(task.settings, 'plan')}"
        data = {"approved": " ".join(gates), "by": by, "phase": task.phase, "warnings": warnings}
        if both:  # single approvals keep their fields ([APPROVE-BOTH])
            data["gates"] = list(gates)
        emit(args, (report + "\n" if report else "")
             + f"{'Spec and plan' if both else gates[0].capitalize()} approved by {by}.\n" + follow, data)
    return EXIT_OK


def check_text(errors: list[str], warnings: list[str], added: list[str], task_id: str | None = None) -> str:
    """Lint lines; then the added reviews (sae approve) or, with `task_id`, the due ones (sae check)."""
    lines = [f"error: {e}" for e in errors] + [f"warning: {w}" for w in warnings]
    if task_id:
        lines += [f"{a} is due: sae dispatch {task_id} {a}" for a in added]
    else:
        lines += [f"Added {a}: dispatch it." for a in added]
    return "\n".join(lines)


def cmd_check(args) -> int:
    root, _ = find_root()
    with open_task(root, args.task, write=False) as task:  # [READ-ONLY-COMMANDS]
        if task.phase in ("done", "abandoned"):
            fail(EXIT_USAGE, f"The task is {task.phase}.")
        errors, warnings, due = run_check(task, write=False)  # by phase and lane: see gate_lints
        text = check_text(errors, warnings, due, task.id) or "Check passed: no errors, no warnings."
        if errors:
            text += f"\n{len(errors)} error(s)."
        emit(args, text, {"errors": errors, "warnings": warnings, "due": due})
        return EXIT_GATE if errors else EXIT_OK


def parse_needs(value: str | None) -> list[str]:
    needs = [n.strip() for n in (value or "").split(",") if n.strip()]
    for need in needs:
        if not JOB_ID_RE.match(need):
            fail(EXIT_USAGE, f"Invalid job ID in --needs: {need}")
    return needs


def require_reason(task: Task, reason: str | None) -> None:
    if task.phase == "executing" and not (reason or "").strip():
        fail(EXIT_USAGE, "--reason is required during execution (graph adaptation).")


def cmd_job_add(args) -> int:
    root, _ = find_root()
    with open_task(root, args.task) as task:
        job_id = args.id
        if task.phase in ("done", "abandoned"):
            fail(EXIT_USAGE, f"The task is {task.phase}.")
        if not JOB_ID_RE.match(job_id):
            fail(EXIT_USAGE, f"Invalid job ID {job_id!r}: use UPPER-KEBAB, for example STATUS-API.")
        if job_id in task.jobs:
            fail(EXIT_USAGE, f"Job {job_id} exists.")
        if args.kind == "review":
            fail(EXIT_USAGE, "Review jobs are added automatically (review points in settings, --review on a job).")
        if args.kind == "decision":
            fail(EXIT_USAGE, f"Use: sae decision new {task.id} --from <ID>")
        if args.final and args.kind != "validation":
            fail(EXIT_USAGE, "--final is only for validation jobs.")
        if args.final and any(j["final"] for j in task.jobs.values()):
            fail(EXIT_USAGE, "The task already has a final job.")
        if args.fix_of:
            target = task.job(args.fix_of)
            if is_dropped(target):  # [JOB-DROP]: a fix of a dropped job would carry its commits
                fail(EXIT_USAGE, f"--fix-of {args.fix_of}: {args.fix_of} is dropped; dropped jobs never merge. "
                                 f"Add an ordinary job: sae job add {task.id} {job_id} --kind implementation "
                                 f"--reason \"<why>\"")
            integration_round = target["kind"] == "review" and target.get("target") == "integration"
            if args.kind != "implementation" or (target["kind"] not in WRITER_KINDS and not integration_round):
                fail(EXIT_USAGE, "--fix-of: a fix job is an implementation job that fixes a writer job, or the "
                                 "findings of an integration review round.")
            last = last_round(task, "integration")
            if integration_round and target.get("accepted"):
                fail(EXIT_USAGE, f"--fix-of {args.fix_of}: the round was accepted (sae accept-review), so it needs "
                                 f"no fix jobs. Add an ordinary job: sae job add {task.id} {job_id} --kind "
                                 f"implementation --reason \"<why>\"")
            if integration_round and (args.fix_of != last or not requires_changes(target)):
                if requires_changes(task.jobs[last]):
                    fail(EXIT_USAGE, f"--fix-of {args.fix_of}: fix jobs answer the last integration review round. "
                                     f"Use: sae job add {task.id} {job_id} --kind implementation --fix-of {last} "
                                     f"--reason \"{last}: changes required\"")
                fail(EXIT_USAGE, f"--fix-of {args.fix_of}: {last} does not say changes-required, so it needs no fix "
                                 f"jobs. Add an ordinary job: sae job add {task.id} {job_id} --kind implementation "
                                 f"--reason \"<why>\"")
            if target["merged"]:
                fail(EXIT_USAGE, f"{args.fix_of} is already merged; add a normal job instead.")
            answers, error = fix_answers_record(task, args.fix_of, args.findings)
            if error:
                fail(EXIT_USAGE, error)
        elif args.findings is not None:
            fail(EXIT_USAGE, "--findings goes with --fix-of: it selects findings of the review round a fix answers.")
        if args.kind == "planning" and args.difficulty and args.difficulty not in TASK_DIFFICULTIES:
            fail(EXIT_USAGE, f"Planning takes --difficulty {' or '.join(TASK_DIFFICULTIES)}, not {args.difficulty}.")
        require_reason(task, args.reason)
        needs = parse_needs(args.needs)
        difficulty = args.difficulty or (task_difficulty(task.settings) if args.kind == "planning" else "normal")
        args.difficulty = difficulty
        job = new_job(args.kind, needs, difficulty, review=args.review, final=args.final, fix_of=args.fix_of)
        if args.fix_of:
            job["answers"] = answers
        task.jobs[job_id] = job
        notes = []
        fixed = task.jobs.get(args.fix_of) if args.fix_of else None
        if fixed is not None and fixed["kind"] in WRITER_KINDS and fixed["status"] == "parked" and fixed["review_rounds"]:
            # The owner chose another fix round: the target's work is done, its next review follows the fix.
            fixed["status"] = "done"
            task.touch(fixed)
            notes.append(f"{args.fix_of} is no longer parked: its next review round follows {job_id}.")
        if args.review and not {"selected-jobs", "all-jobs"} & set(task.settings["review"]["points"]):
            notes.append(f"warning: {job_id} is flagged for review, but job reviews are off "
                         "(review points have neither selected-jobs nor all-jobs).")
        path = job_file(task, job_id)
        if not path.exists():
            name = "job-research.md" if args.kind == "research" else "job.md"
            text = template(name).replace("<JOB-ID>", job_id).replace("<TOPIC-ID>", job_id)
            write_atomic(path, text)
        task.event("job.added", job=job_id, kind=args.kind, needs=needs, difficulty=args.difficulty,
                   review=args.review, final=args.final, fix_of=args.fix_of, reason=args.reason,
                   **({"answers": answers} if args.fix_of else {}))
        emit(args, "\n".join([f"Added {job_id} ({args.kind}, {args.difficulty}). Job file:", f"  {path}"] + notes),
             {"job": job_id, "file": str(path), "notes": notes})
    return EXIT_OK


def cmd_job_edit(args) -> int:
    root, _ = find_root()
    with open_task(root, args.task) as task:
        job = task.job(args.id)
        if args.review is not None and job["kind"] not in WRITER_KINDS:
            fail(EXIT_USAGE, f"{args.id} is {job['kind']}; only writer jobs have an editable review flag.")
        if job["status"] == "running":
            if (job["kind"] not in WRITER_KINDS or args.review is None
                    or args.needs is not None or args.difficulty is not None):
                fail(EXIT_USAGE, f"{args.id} is running; only --review or --no-review on a writer job can change.")
        elif job["status"] != "pending":
            fail(EXIT_USAGE, f"{args.id} is {job['status']}; only pending jobs or a running writer's review flag change.")
        require_reason(task, args.reason)
        changes = {}
        if args.needs is not None:
            changes["needs"] = [job["needs"], parse_needs(args.needs)]
        if args.difficulty:
            if job["kind"] == "review" and job.get("target") in task.jobs:
                fail(EXIT_USAGE, f"{args.id} is a job review: it takes the difficulty of {job['target']}. "
                                 f"For an exception:\n  sae job override {task.id} {job['target']} --review "
                                 f"--harness <harness> --model <model> --effort <effort>")
            if job["kind"] in ("review", "planning") and args.difficulty not in TASK_DIFFICULTIES:
                fail(EXIT_USAGE, f"{job['kind'].capitalize()} takes --difficulty {' or '.join(TASK_DIFFICULTIES)}, "
                                 f"not {args.difficulty}.")
            changes["difficulty"] = [job["difficulty"], args.difficulty]
        if args.review is not None:
            changes["review"] = [job["review"], args.review]
        changes = {k: v for k, v in changes.items() if v[0] != v[1]}
        if not changes:
            emit(args, f"{args.id}: nothing changed.", {"job": args.id, "changes": {}})
            return EXIT_OK
        for key, (_, value) in changes.items():
            job[key] = value
        task.touch(job)
        task.event("job.changed", job=args.id, changes=changes, reason=args.reason, by=changed_by())
        emit(args, f"{args.id}: " + ", ".join(f"{k} {v[0]} → {v[1]}" for k, v in changes.items()),
             {"job": args.id, "changes": changes})
    return EXIT_OK


def cmd_job_remove(args) -> int:
    root, _ = find_root()
    with open_task(root, args.task) as task:
        job = task.job(args.id)
        if job["status"] != "pending":
            fail(EXIT_USAGE, f"{args.id} is {job['status']}; only pending jobs can be removed.")
        if not args.reason.strip():
            fail(EXIT_USAGE, "--reason is required.")
        dependants = [i for i, j in task.jobs.items() if args.id in j["needs"]]
        if dependants:
            fail(EXIT_USAGE, f"{', '.join(dependants)} need {args.id}. Edit their --needs first.")
        del task.jobs[args.id]
        path = job_file(task, args.id)
        if path.exists():
            os.replace(path, path.with_name(f"{args.id}.removed.md"))
        task.event("job.removed", job=args.id, kind=job["kind"], reason=args.reason)
        emit(args, f"Removed {args.id}. Its job file is kept as jobs/{args.id}.removed.md.", {"job": args.id})
    return EXIT_OK


def override_values(args) -> dict:
    values = {k: v for k, v in (("harness", args.harness), ("model", args.model), ("effort", args.effort)) if v}
    if args.clear and values:
        fail(EXIT_USAGE, "--clear takes no --harness, --model or --effort.")
    if not args.clear and not values:
        fail(EXIT_USAGE, "Give --harness, --model or --effort (or --clear).")
    return values


def save_writer_rule(task: Task, args, values: dict) -> int:
    writer = writer_for_fixes(task, args.id)
    if writer is None:
        fail(EXIT_USAGE, f"{args.id} does not name a writer or its job review.")
    rules = task.info.get("fix_overrides") or {}
    by = changed_by()
    if args.clear:
        if rules.pop(writer, None) is not None:
            if not rules:
                task.info.pop("fix_overrides")
            task.event("fix_override.cleared", job=writer, reason=args.reason, by=by)
        emit(args, f"{writer}: no writer rule; fixes follow the default.",
             {"key": writer, "rule": None, "fallback": fix_harness_default(task, writer)})
        return EXIT_OK

    harness = args.harness
    if not harness:
        fail(EXIT_USAGE, "--fixes takes --harness with optional --model and --effort (or --clear).")
    config = load_config()
    entries = config.get("models", {}).get(harness)
    if not entries or harness not in config.get("routing", {}):
        fail(EXIT_USAGE, f"The user config has no models or routing for {harness}.")
    if args.model and args.effort:
        error = pair_error(config, harness, args.model, args.effort, f"writer rule for {writer}")
        if error:
            fail(EXIT_USAGE, error)
    elif args.model:
        entry = model_entry(config, harness, args.model)
        if entry is None or not entry.get("enabled", True):
            fail(EXIT_USAGE, f"writer rule for {writer}: model {args.model!r} is not enabled in models.{harness}.")
    elif args.effort and not any(args.effort in entry["efforts"] for entry in entries if entry.get("enabled", True)):
        fail(EXIT_USAGE, f"writer rule for {writer}: no enabled {harness} model accepts effort {args.effort!r}.")

    rule = {**values, "at": iso(), "by": by}
    if args.reason:
        rule["reason"] = args.reason
    task.info.setdefault("fix_overrides", {})[writer] = rule
    task.event("fix_override.set", job=writer, **values, reason=args.reason, by=by)
    emit(args, f"{writer}: writer rule {' · '.join(values.values())}.", {"key": writer, "rule": rule})
    return EXIT_OK


def cmd_job_override(args) -> int:
    root, _ = find_root()
    with open_task(root, args.task) as task:
        if task.phase in ("done", "abandoned"):
            fail(EXIT_USAGE, f"The task is {task.phase}.")
        values = override_values(args)
        if args.fixes:
            return save_writer_rule(task, args, values)
        if args.review:
            target = task.job(args.id)
            if target["kind"] == "review":
                fail(EXIT_USAGE, f"{args.id} is a review; name the job it reviews with --review, or drop --review.")
            key = f"REVIEW-{args.id}"
        elif args.id in task.jobs:
            key = override_key(task, args.id)
        elif planned_review_target(task, args.id) in TASK_TARGETS or (args.id == PLANNER_ID and planned_planner(task)):
            key = args.id  # a planned review, or the planned planner: it applies once the job is added
        else:
            fail(EXIT_USAGE, f"No job {args.id} in task {task.id}. A planned review is REVIEW-SPEC, REVIEW-PLAN or "
                             f"REVIEW-INTEGRATION; the review of a job is <ID> --review; the planned planner is "
                             f"{PLANNER_ID}.")
        covered = [i for i, j in task.jobs.items() if override_key(task, i) == key]
        busy = [i for i in covered if task.jobs[i]["status"] == "running"
                or (task.jobs[i]["kind"] != "review" and task.jobs[i]["status"] != "pending")]
        if busy:
            fail(EXIT_USAGE, f"{', '.join(busy)} is not pending; a running or finished job keeps its model.")
        overrides = task.info.setdefault("overrides", {})
        if args.clear:
            old = overrides.pop(key, None)
            if old is None:
                emit(args, f"{key}: no override.", {"key": key, "override": None})
                return EXIT_OK
            if not overrides:
                del task.info["overrides"]
            task.event("override.cleared", job=key, harness=old.get("harness"), model=old.get("model"),
                       effort=old.get("effort"), reason=args.reason, by=changed_by())
            emit(args, f"{key}: override cleared; routing chooses again.", {"key": key, "override": None})
            return EXIT_OK
        probe = args.id if not args.review else (covered[0] if covered else key)
        if "harness" not in values and task.jobs.get(probe, {}).get("fix_of"):
            values["harness"] = harness_route(task, probe)["harness"]
        override = {**values, "at": iso(), "by": changed_by()}
        if args.reason:
            override["reason"] = args.reason
        previous = overrides.get(key)
        overrides[key] = override
        try:
            res = resolve_model(task, probe, load_config(), exact=False)
        except SaeError as exc:
            if previous is None:
                overrides.pop(key)
            else:
                overrides[key] = previous
            fail(EXIT_USAGE, f"Override not set: {exc}")
        task.event("override.set", job=key, harness=override.get("harness"), model=override.get("model"),
                   effort=override.get("effort"), reason=args.reason, by=override["by"])
        emit(args, f"{key}: override {res['harness']} · {res['model']} · {res['effort']} (routing: "
             + (f"{res['routed']['harness']} · {res['routed']['model_entry']} · {res['routed']['effort']})"
                if res.get("routed") else "n/a)"),
             {"key": key, "override": override, "resolved": res})
    return EXIT_OK


def register_set(sub, command):
    """Add the `set` command to the parser."""
    p = command(sub, "set", "Change this task's settings (settings.json).",
                f"Keys: interaction ({'|'.join(INTERACTION_MODES)}); research, planning, execution, review-level\n"
                f"({'|'.join(LEVELS)}); review (comma list of {', '.join(REVIEW_POINTS)}; or off);\n"
                f"reviewer ({'|'.join(REVIEW_PROVIDERS)}; cross-harness: the harness that does not orchestrate);\n"
                f"fixer ({'|'.join(FIX_PROVIDERS)}; Fix provider for this task);\n"
                "max-verify-failures (1-10: failed verify runs before a job fails; change it only when the user\n"
                "asks); max-review-rounds (1-10, default 3: changes-required rounds after which a job, or for the\n"
                "integration review the task, parks for the user; change it only when the user asks);\n"
                "task-difficulty (normal|hard: the planner and the spec, plan and integration reviews);\n"
                "ask-signal (on|off|unset: whether sae next reminds the orchestrator to record its questions to the\n"
                "owner; unset is on in full-auto, auto and critical-only, off in collaborative and interactive);\n"
                "lane (fast|full: the fast lane, task-only; only in shaping and planning, until the plan is approved).\n"
                "lane=fast sets the review points to integration; lane=full restores the project's default review\n"
                "points; jobs and approvals stay. review=... never changes the lane. A switch to lane=fast also prints\n"
                "the entry message for the owner.\n"
                f"Routing keys (task level; inherit removes the task value): {ROUTING_KEYS_HELP}.\n"
                "Run it only on the user's word. The next dispatch uses the new values. Prints the settings card.",
                ["set claims-status execution=economy", "set claims-status review=spec,plan,selected-jobs,integration reviewer=cross-harness",
                 "set claims-status lane=fast", "set claims-status routing.codex.execution.premium.hard=L4 tier.claude.L3=<model>:high"],
                [0, 1], cmd_set)
    p.add_argument("task")
    p.add_argument("pairs", nargs="+", metavar="key=value")


def register_approve(sub, command):
    """Add the `approve` command to the parser."""
    p = command(sub, "approve", "Record gate approvals: spec (shaping → planning), plan, or both in one call.",
                "Runs check first; lint errors refuse. Refuses while REVIEW-SPEC (or REVIEW-PLAN) exists and is not\n"
                "collected; its verdict does not block. Plan approval also needs every planning and research job done.\n"
                "`spec plan` (in this order, in shaping; the fast lane's one approval) records both gates, or neither:\n"
                "it runs the spec check and the full plan check before it records anything, and applies every rule\n"
                "of the two single approvals. It is refused while the plan review point is on: REVIEW-PLAN runs only\n"
                "in planning, so approve spec, collect the review, then approve plan.\n"
                "After plan approval: sae start <task>; another session resumes with --harness claude|codex.",
                ["approve claims-status spec", "approve claims-status plan", "approve claims-status spec plan"],
                [0, 1, 3], cmd_approve)
    p.add_argument("task")
    p.add_argument("gates", nargs="+", choices=("spec", "plan"), metavar="gate",
                   help="spec, plan, or both: spec plan")


def register_check(sub, command):
    """Add the `check` command to the parser."""
    p = command(sub, "check", "Lint the task and name a due spec or plan review. Read-only.",
                "In shaping: specs.md with requirement IDs under ## Requirements… headings; after a clean check\n"
                "REVIEW-SPEC is due when spec is a review point. Later: the graph (unknown needs, cycles, job files\n"
                "and objectives, covers, requirement coverage, final jobs) and warnings (verify, scopes, hot files,\n"
                "brief length, riskiest assumptions (none in the fast lane), objective length); in planning\n"
                "REVIEW-PLAN is due after a clean check. A due review is listed by sae next and added by\n"
                "sae dispatch. Writes nothing.",
                ["check claims-status"], [0, 1, 3], cmd_check)
    p.add_argument("task")


def register_job(sub, command):
    """Add the `job` command group to the parser; returns the group parser."""
    job = sub.add_parser("job", help="Add, edit, remove, override, park or drop a job of the graph.", parents=[],
                         description="Graph changes, per-job model overrides, parking for a harness fallback and "
                                     "dropping a job on the user's word. "
                                     "sae job <add|edit|remove|override|park|drop> --help.")
    job_sub = job.add_subparsers(dest="job_command", metavar="<add|edit|remove|override|park|drop>",
                                 parser_class=Parser)
    p = command(job_sub, "add", "Register a job and scaffold jobs/<ID>.md.",
                f"Kinds: {', '.join(k for k in JOB_KINDS if k not in ('review', 'decision'))} (sae adds review jobs;\n"
                "decision jobs come from sae decision new). ID: UPPER-KEBAB. --needs: jobs that must be done (and\n"
                "merged, for writers) first. --review: review this job (selected-jobs). --final: the final validation.\n"
                "--fix-of <ID>: an implementation job that fixes a writer job in its workspace (after its job review),\n"
                "or answers a changes-required integration review round (an ordinary writer; when the round's fix\n"
                "jobs are merged, sae adds the next round). --findings 1,3: a split round; the fix answers only\n"
                "these findings of the round (default: every finding not let go). --reason: required during execution.",
                ["job add claims-status STATUS-API --kind implementation --needs STATUS-CONTRACT --difficulty hard --review",
                 'job add claims-status STATUS-API-FIX-1 --kind implementation --fix-of STATUS-API --reason "REVIEW-STATUS-API: changes required"',
                 'job add claims-status INTEGRATION-FIX-1 --kind implementation --fix-of REVIEW-INTEGRATION --findings 1 '
                 '--reason "finding 1"'],
                [0, 1], cmd_job_add)
    p.add_argument("task")
    p.add_argument("id")
    p.add_argument("--kind", required=True, choices=[k for k in JOB_KINDS if k not in ("review", "decision")])
    p.add_argument("--needs", metavar="A,B")
    p.add_argument("--difficulty", choices=DIFFICULTIES,
                   help="default normal; a planning job takes the task difficulty: normal or hard")
    p.add_argument("--review", action="store_true")
    p.add_argument("--final", action="store_true")
    p.add_argument("--fix-of", metavar="ID", help="the writer job this fix repairs (it works on that job's branch), "
                                               "or the integration review round whose findings it answers")
    p.add_argument("--findings", metavar="N,M", help="with --fix-of: the findings of the answered round this fix answers")
    p.add_argument("--reason")
    p = command(job_sub, "edit", "Change a pending job or a running writer job's review flag.",
                "Running writers accept only --review or --no-review, until collection. --reason: required during execution.",
                ['job edit claims-status STATUS-UI --needs STATUS-API --reason "UI needs the real endpoint"'], [0, 1],
                cmd_job_edit)
    p.add_argument("task")
    p.add_argument("id")
    p.add_argument("--needs", metavar="A,B", help="replaces the list; empty string clears it")
    p.add_argument("--difficulty", choices=DIFFICULTIES,
                   help="planning and review jobs: normal or hard")
    p.add_argument("--review", dest="review", action="store_true", default=None)
    p.add_argument("--no-review", dest="review", action="store_false")
    p.add_argument("--reason")
    p = command(job_sub, "remove", "Remove a pending job; its file is kept as jobs/<ID>.removed.md.",
                "Refuses while another job needs it.", ['job remove claims-status STATUS-CACHE --reason "not needed"'],
                [0, 1], cmd_job_remove)
    p.add_argument("task")
    p.add_argument("id")
    p.add_argument("--reason", required=True)
    p = command(job_sub, "override", "Change the harness, model or effort for a job, review or a writer's fixes.",
                "Only on the user's word. <ID> is a job, a planned review (REVIEW-SPEC, REVIEW-PLAN,\n"
                "REVIEW-INTEGRATION) or the planned planner PLAN (before it is added); --review means the review of job <ID> (all its rounds). Any subset of --harness,\n"
                "--model and --effort; the rest comes from routing for the override's harness. The model must be in\n"
                "the harness's model list and accept the effort. Refused for a running or finished job. sae dispatch\n"
                "uses it and prints it as an override; --clear returns the job to routing. A fix's model or effort "
                "override keeps the harness selected when saved. With --fixes, name a writer or its job review. "
                "Set --harness and optional pins for every fix of that writer, or use --clear.",
                ["job override claims-status STATUS-API --review --harness codex --effort high",
                 "job override claims-status STATUS-API --review --clear"], [0, 1, 2], cmd_job_override)
    p.add_argument("task")
    p.add_argument("id")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--review", action="store_true", help="the override is for the review of job <ID>")
    group.add_argument("--fixes", action="store_true", help="the rule is for all fixes of the writer")
    p.add_argument("--harness", choices=HARNESSES, help="the harness that runs it")
    p.add_argument("--model", help="a model from that harness's model list")
    p.add_argument("--effort", help="an effort that model accepts")
    p.add_argument("--clear", action="store_true", help="remove the override")
    p.add_argument("--reason", help="why (logged)")
    register_job_park(job_sub, command)
    register_job_drop(job_sub, command)
    return job
