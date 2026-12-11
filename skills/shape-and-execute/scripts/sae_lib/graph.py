"""Needs graph, waits_for, writer slots, holds, requirement IDs, plan lint and the check run."""

from __future__ import annotations

import re
from pathlib import Path

from .common import (
    BRIEF_MAX_LINES,
    FINAL_STATUSES,
    JOB_ID_RE,
    JOB_KINDS,
    KINDS_BY_PHASE,
    REVIEW_TARGET_BY_PHASE,
    WRITER_KINDS,
    read_text,
)
from .config import cfg, lane_of, max_review_rounds
from .findings import resolves_errors
from .markdown import has_content, md_section, split_frontmatter, strip_html_comments
from .tasks import Task, as_list, is_generated, job_file, job_meta, new_job, tasks_dir


def ancestors(jobs: dict, job_id: str) -> set[str]:
    seen: set[str] = set()
    stack = list(jobs.get(job_id, {}).get("needs", []))
    while stack:
        current = stack.pop()
        if current in seen or current not in jobs:
            continue
        seen.add(current)
        stack.extend(jobs[current]["needs"])
    return seen


def find_cycle(jobs: dict) -> list[str] | None:
    color: dict[str, int] = {}
    path: list[str] = []

    def visit(node: str) -> list[str] | None:
        color[node] = 1
        path.append(node)
        for need in jobs[node]["needs"]:
            if need not in jobs:
                continue
            if color.get(need) == 1:
                return path[path.index(need):] + [need]
            if color.get(need) is None:
                found = visit(need)
                if found:
                    return found
        color[node] = 2
        path.pop()
        return None

    for job_id in jobs:
        if color.get(job_id) is None:
            found = visit(job_id)
            if found:
                return found
    return None


def parallel_possible(jobs: dict, a: str, b: str) -> bool:
    return a not in ancestors(jobs, b) and b not in ancestors(jobs, a)


def kind_allowed_now(task: Task, job: dict) -> bool:
    phase = task.phase
    if job["kind"] not in KINDS_BY_PHASE.get(phase, set()):
        return False
    if job["kind"] == "review" and phase in REVIEW_TARGET_BY_PHASE:
        return job.get("target") == REVIEW_TARGET_BY_PHASE[phase]
    return True


def review_rounds(task: Task, target: str) -> list[str]:
    """The review jobs of one target (a job ID, `spec`, `plan` or `integration`), by round."""
    ids = [i for i, j in task.jobs.items() if j["kind"] == "review" and j.get("target") == target]
    return sorted(ids, key=lambda i: task.jobs[i].get("round") or 1)


def last_round(task: Task, target: str) -> str | None:
    rounds = review_rounds(task, target)
    return rounds[-1] if rounds else None


def last_changes_round(task: Task, target: str) -> str | None:
    """The last completed changes-required round of a target, skipping a newer round that is
    still pending: the verdict that `sae merge --accept-review` bypasses, or that parked the
    target at the round limit."""
    return next((r for r in reversed(review_rounds(task, target)) if requires_changes(task.jobs[r])), None)


def requires_changes(job: dict) -> bool:
    """The round said changes-required; it still counts toward `max-review-rounds` after an
    acceptance. For what blocks the task, use `unaccepted_changes`."""
    return job["status"] == "done" and job.get("verdict") == "changes-required"


def unaccepted_changes(job: dict) -> bool:
    """A changes-required round that nobody accepted ([ACCEPT-INTEGRATION]): `sae accept-review`
    sets `accepted` on an integration round, and the task then continues as after a pass."""
    return requires_changes(job) and not job.get("accepted")


def is_dropped(job: dict) -> bool:
    """[JOB-DROP]: the owner decided the job must never merge; final like `done`."""
    return job["status"] == "dropped"


def live_writers(task: Task) -> list[str]:
    """The writer jobs that count for the integration review and the final validation: every
    writer except the dropped ones ([JOB-DROP])."""
    return [i for i, j in task.jobs.items() if j["kind"] in WRITER_KINDS and not is_dropped(j)]


def round_fixes(task: Task, review_id: str) -> list[str]:
    """The fix jobs of an integration review round that still count: dropped ones do not."""
    return [i for i, j in task.jobs.items() if j.get("fix_of") == review_id and not is_dropped(j)]


def fix_target(task: Task, job_id: str) -> str | None:
    """The writer job that a fix job repairs: the fix works on its branch and merges with it.
    A fix job of an integration review round is an ordinary writer, so None."""
    fix = task.jobs[job_id].get("fix_of")
    target = task.jobs.get(fix) if fix else None
    return fix if target is not None and target["kind"] in WRITER_KINDS else None


def integration_parked(task: Task) -> str | None:
    """The integration review round that parks the task, or None: its `max-review-rounds`-th (or
    later) changes-required round while no fix job of that round exists."""
    rounds = review_rounds(task, "integration")
    if not rounds or not unaccepted_changes(task.jobs[rounds[-1]]):
        return None
    if sum(1 for i in rounds if requires_changes(task.jobs[i])) < max_review_rounds(task.settings):
        return None
    if round_fixes(task, rounds[-1]):
        return None
    return rounds[-1]


def works_on_unmerged(task: Task, job: dict, need: str) -> bool:
    """Reviews and integration jobs work on their unmerged target; a job review also on the
    target's fix jobs, which merge together with it after the review. Waiting for the merge
    would deadlock: review round 2 would wait for a merge that comes only after round 2."""
    target = job.get("target")
    if need == target:
        return True
    return job["kind"] == "review" and target is not None and fix_target(task, need) == target


def waits_for(task: Task, job_id: str) -> list[str]:
    """What a pending job waits for; empty when it is ready. A decision job only advises, so it
    passes a hold and the parked task ([DECISION-ANYTIME])."""
    jobs = task.jobs
    job = jobs[job_id]
    reasons = []
    integration_round = job["kind"] == "review" and job.get("target") == "integration"
    for need in job["needs"]:
        other = jobs.get(need)
        if other is None:
            reasons.append(f"{need} (unknown job)")
        elif is_dropped(other):
            if not integration_round:  # integration rounds ignore dropped jobs ([JOB-DROP])
                reasons.append(f"{need} (dropped)")
        elif other["status"] != "done":
            reasons.append(need)
        elif (other["kind"] in WRITER_KINDS and task.uses_worktrees and not other["merged"]
              and not works_on_unmerged(task, job, need)):
            reasons.append(f"{need} (merge)")
    if job["final"]:
        open_jobs = [i for i, j in jobs.items() if i != job_id and j["status"] not in FINAL_STATUSES]
        if open_jobs:
            reasons.append("all other jobs: " + ", ".join(open_jobs))
        last = last_round(task, "integration")
        if last and unaccepted_changes(jobs[last]):
            reasons.append(f"{last} (changes-required: fix jobs, then the next round)")
    if job["kind"] != "decision":
        parked = integration_parked(task)
        if parked:
            reasons.append(f"the task is parked: {parked} requires changes again")
        for held in active_holds(task):
            reasons.append(f"hold after {held}")
    if not kind_allowed_now(task, job):
        reasons.append(f"phase {task.phase}")
    return reasons


def is_ready(task: Task, job_id: str) -> bool:
    return task.jobs[job_id]["status"] == "pending" and not waits_for(task, job_id)


def hold_active(task: Task, job_id: str) -> bool:
    """A hold after a job is active once the job is done, and merged for a writer in the
    worktrees layout ([HOLD-AFTER-JOB])."""
    job = task.jobs.get(job_id)
    if job is None or job["status"] != "done":
        return False
    return not (job["kind"] in WRITER_KINDS and task.uses_worktrees and not job["merged"])


def active_holds(task: Task) -> list[str]:
    return [i for i in (task.info.get("holds") or {}) if hold_active(task, i)]


def release_command(task: Task, job_id: str) -> str:
    return f"sae hold {task.id} {job_id} --release"


def scopes_overlap(a: list[str], b: list[str]) -> bool:
    def prefix(pattern: str) -> str:
        return re.split(r"[*?\[]", pattern, maxsplit=1)[0]

    for pa in a:
        for pb in b:
            x, y = prefix(pa), prefix(pb)
            if x.startswith(y) or y.startswith(x):
                return True
    return False


def writer_slots(task: Task, config: dict | None) -> int:
    if task.uses_worktrees:
        return int(cfg(config, "parallel.max_writers"))
    return 1


def writer_blocked(task: Task, job_id: str, config: dict | None) -> str | None:
    """Why a ready writer job cannot start now, or None."""
    running = [i for i, j in task.jobs.items() if j["kind"] in WRITER_KINDS and j["status"] == "running" and i != job_id]
    if not running:
        return None
    if not task.info.get("git"):
        # Without git a second writer runs only when both declare disjoint scopes.
        mine = as_list(job_meta(task, job_id).get("scope"))
        if len(running) == 1:
            theirs = as_list(job_meta(task, running[0]).get("scope"))
            if mine and theirs and not scopes_overlap(mine, theirs):
                return None
        return f"writer running: {', '.join(running)}"
    slots = writer_slots(task, config)
    if len(running) >= slots:
        return f"all writer slots busy: {', '.join(running)}; {writer_slot_text(task, len(running), slots)}"
    return None


def writer_slot_text(task: Task, used: int, slots: int) -> str:
    """The writer-slot notice with the source of the limit ([SETTINGS-VISIBLE])."""
    if task.uses_worktrees:
        return f"writer slots {used}/{slots} (parallel.max_writers in the user config)"
    return f"writer slots {used}/{slots} (chain layout: one writer at a time)"


def writer_slot_notice(task: Task, config: dict | None) -> str | None:
    """The notice when every writer slot is busy and a ready writer waits, else None."""
    if not task.info.get("git") or task.phase != "executing":
        return None
    running = [i for i, j in task.jobs.items() if j["kind"] in WRITER_KINDS and j["status"] == "running"]
    slots = writer_slots(task, config)
    if len(running) < slots:
        return None
    waiting = [i for i, j in task.jobs.items()
               if j["kind"] in WRITER_KINDS and is_ready(task, i)]
    if not waiting:
        return None
    return f"Full: {writer_slot_text(task, len(running), slots)}."


REQ_HEADING_RE = re.compile(r"^###\s+\[([^\]]*)\]")
REQ_GROUP_RE = re.compile(r"^##\s+requirements\b", re.I)


def requirement_sections(spec: str) -> list[list[str]]:
    """The lines under each level-2 heading that starts with "Requirements" (`## Requirements`,
    `## Requirements: graph`), one list per group in file order, up to the next level-1 or
    level-2 heading. Fenced lines are left out: examples add no requirements or checks."""
    out: list[list[str]] = []
    inside = fence = False
    for line in spec.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        if re.match(r"^#{1,2}\s", line):
            inside = bool(REQ_GROUP_RE.match(line))
            if inside:
                out.append([])
            continue
        if inside:
            out[-1].append(line)
    return out


def requirement_ids(task: Task) -> tuple[list[str], list[str], list[str]]:
    """(requirement IDs, errors, warnings) from the `## Requirements…` headings of specs.md, the
    only source of requirement IDs. A missing spec or a spec without requirements is an error."""
    ids: list[str] = []
    errors: list[str] = []
    warnings: list[str] = []
    seen_heading_ids: dict[str, int] = {}
    spec = read_text(task.dir / "specs.md")
    if spec is None:
        return ids, ["specs.md is missing: write it from templates/specs.md, with each requirement as "
                     "### [ID] under ## Requirements"], warnings
    clean = strip_html_comments(spec)
    fence = False
    for line in clean.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        m = None if fence else REQ_HEADING_RE.match(line)
        if m:
            seen_heading_ids[m.group(1)] = seen_heading_ids.get(m.group(1), 0) + 1
    for heading_id, count in seen_heading_ids.items():
        if not JOB_ID_RE.match(heading_id):
            errors.append(f"specs.md: invalid ID [{heading_id}] (use UPPER-KEBAB)")
        elif count > 1:
            errors.append(f"specs.md: duplicate ID [{heading_id}]")
    for section in requirement_sections(clean):
        current, has_checks = None, False
        for line in section + ["### [END-OF-SECTION]"]:
            m = REQ_HEADING_RE.match(line)
            if m:
                if current and JOB_ID_RE.match(current) and current not in ids:
                    ids.append(current)
                    if not has_checks:
                        warnings.append(f"specs.md: requirement [{current}] has no acceptance checks")
                current, has_checks = m.group(1), False
            elif re.match(r"^\s*[-*]\s+\[[ xX]\]", line):
                has_checks = True
    if not ids and not errors:
        errors.append("specs.md has no requirements: add each as ### [ID] under a ## Requirements heading")
    return ids, errors, warnings


def hot_files(root: Path) -> list[str]:
    profile = read_text(tasks_dir(root) / "repo" / "profile.md")
    if not profile:
        return []
    section = strip_html_comments(md_section(profile, "Hot files") or "")
    return [m.group(1).strip() for m in re.finditer(r"^\s*[-*]\s+(.+)$", section, flags=re.M)]


def lint_plan(task: Task) -> tuple[list[str], list[str]]:
    jobs = task.jobs
    errors: list[str] = []
    warnings: list[str] = []
    req_ids, req_errors, _ = requirement_ids(task)
    errors.extend(req_errors)
    covered: set[str] = set()
    metas = {}
    for job_id, job in jobs.items():
        if not JOB_ID_RE.match(job_id):
            errors.append(f"{job_id}: invalid job ID")
        if job["kind"] not in JOB_KINDS:
            errors.append(f"{job_id}: invalid kind {job['kind']}")
        for need in job["needs"]:
            if need not in jobs:
                errors.append(f"{job_id}: needs unknown job {need}")
        if is_generated(job_id, job):
            errors.extend(resolves_errors(task, job_id, job["kind"], job_meta(task, job_id)))
            continue
        text = read_text(job_file(task, job_id))
        if text is None:
            errors.append(f"{job_id}: no job file jobs/{job_id}.md")
            continue
        meta, body = split_frontmatter(text)
        metas[job_id] = meta
        objective = md_section(body, "Objective")
        if not has_content(objective):
            errors.append(f"{job_id}: the job file has no objective")
        else:
            sentence_ends = re.findall(r"[.!?](?:\s|$)", strip_html_comments(objective).strip())
            if len(sentence_ends) > 1:
                warnings.append(f"{job_id}: the objective is longer than one sentence")
        for req in as_list(meta.get("covers")):
            if req not in req_ids:
                errors.append(f"{job_id}: covers [{req}], which does not exist")
            elif job["kind"] != "review":
                covered.add(req)
        errors.extend(resolves_errors(task, job_id, job["kind"], meta))
        # A warning, not an error: some jobs are checked only by judgement. The plan gate lists
        # them; a rule that every job must have `verify` was rejected.
        if job["kind"] in WRITER_KINDS + ("validation",) and not as_list(meta.get("verify")):
            warnings.append(f"{job_id}: no verify commands (only judgement checks this job)")
    cycle = find_cycle(jobs)
    if cycle:
        errors.append("cycle in needs: " + " → ".join(cycle))
    for req in req_ids:
        if req not in covered:
            errors.append(f"requirement [{req}] is not covered by any job")
    finals = [i for i, j in jobs.items() if j["final"]]
    if len(finals) > 1:
        errors.append(f"more than one final job: {', '.join(finals)}")
    writers = [i for i, j in jobs.items() if j["kind"] in WRITER_KINDS and j["status"] in ("pending", "running")]
    hot = hot_files(task.root)
    if not cycle:
        for index, a in enumerate(writers):
            for b in writers[index + 1:]:
                if not parallel_possible(jobs, a, b):
                    continue
                sa, sb = as_list(metas.get(a, {}).get("scope")), as_list(metas.get(b, {}).get("scope"))
                if sa and sb and scopes_overlap(sa, sb):
                    warnings.append(f"{a} and {b} can run in parallel and their scopes overlap")
                elif hot and (not sa or not sb):
                    warnings.append(f"{a} and {b} can run in parallel, one has no scope, and the repo has hot files")
    brief = read_text(task.dir / "brief.md")
    if brief is not None and len(brief.splitlines()) > BRIEF_MAX_LINES:
        warnings.append(f"brief.md has {len(brief.splitlines())} lines (keep it under {BRIEF_MAX_LINES})")
    planned = [i for i, j in jobs.items() if not is_generated(i, j) and j["kind"] not in ("planning", "research")]
    if len(planned) >= 2 and lane_of(task.settings) != "fast":  # the fast lane plans inline: no plan.md ([FAST-CHECK-QUIET])
        plan = read_text(task.dir / "plan.md")
        if plan is None or not has_content(md_section(plan, "Riskiest assumptions")):
            warnings.append('plan.md has no "Riskiest assumptions" section')
    return errors, warnings


def add_generated_job(task: Task, job_id: str, kind: str, needs: list[str], difficulty: str | None,
                      target: str | None, reason: str, round_: int | None = None) -> dict:
    """Adds a job that sae generates (a review, INTEGRATE-<ID>). Its needs are real edges
    ([GENERATED-JOB-EDGES]); `generated: true` and `by: sae` tell them from planner edges."""
    job = new_job(kind, needs, difficulty, target=target)
    job["generated"] = True
    job["round"] = round_ if round_ is not None else (1 if kind == "review" else None)
    task.jobs[job_id] = job
    task.event("job.added", job=job_id, kind=kind, needs=needs, difficulty=difficulty, target=target,
               round=job["round"], reason=reason, by="sae")
    return job


def place_final_after(task: Task, review_id: str) -> None:
    """The final validation needs the last integration review round, instead of the earlier
    round. The edge is generated: listed in `generated_needs`, its event has `by: sae`."""
    rounds = set(review_rounds(task, "integration"))
    for job_id, job in task.jobs.items():
        if not job["final"] or job["status"] not in ("pending", "running"):
            continue  # a running one is stale after a late merge: it runs again after review_id
        needs = [n for n in job["needs"] if n not in rounds] + [review_id]
        if needs == job["needs"]:
            continue
        old = job["needs"]
        job["needs"] = needs
        job["generated_needs"] = [n for n in job.get("generated_needs", []) if n not in rounds] + [review_id]
        task.touch(job)
        task.event("job.changed", job=job_id, changes={"needs": [old, needs]},
                   reason=f"the final validation runs after {review_id}", by="sae")


def plan_lint(task: Task) -> tuple[list[str], list[str]]:
    """(errors, warnings) of the plan phase: the graph lint and the flagged-but-unreviewed jobs.
    The one check behind `sae check` in planning and both forms of plan approval."""
    errors, warnings = lint_plan(task)
    from .reviews import review_mark  # late import: reviews imports this module
    unreviewed = [i for i in task.jobs if task.jobs[i]["kind"] in WRITER_KINDS
                  and not (review_mark(task, i) or {"reviewed": True})["reviewed"]]
    if unreviewed:
        warnings.append(f"flagged for review, but job reviews are off: {', '.join(unreviewed)}")
    return errors, warnings


def gate_lints(task: Task, plan_too: bool | None = None) -> list[tuple[str, list[str], list[str]]]:
    """(gate, errors, warnings) of each check by phase; writes nothing. In shaping, `plan_too`
    adds the full plan-phase lint to the spec lint. An approval passes it: True for spec and plan
    together ([APPROVE-BOTH]), False for the spec alone. None (`sae check`, a due review) follows
    the lane: the fast lane writes its jobs in shaping and approves both at once, so its check
    adds the plan lint once the spec lint is clean, with or without jobs, and a spec that no job
    covers fails before the one stop. The full flow checks the plan from planning.
    Each gate keeps its own counts for its `<gate>.checked` event."""
    if task.phase != "shaping":
        return [("plan", *plan_lint(task))]
    _, errors, warnings = requirement_ids(task)
    if plan_too is None:
        plan_too = lane_of(task.settings) == "fast" and not errors
    return [("spec", errors, warnings), *([("plan", *plan_lint(task))] if plan_too else [])]


def merged_lints(gates: list[tuple[str, list[str], list[str]]]) -> tuple[list[str], list[str]]:
    """(errors, warnings) of `gate_lints` merged for the report; lint_plan repeats the spec's
    errors, so each line appears once."""
    return (list(dict.fromkeys(e for _, errors, _ in gates for e in errors)),
            list(dict.fromkeys(w for _, _, warnings in gates for w in warnings)))


def check_lint(task: Task, plan_too: bool | None = None) -> tuple[list[str], list[str]]:
    """(errors, warnings) of `sae check` by phase: see `gate_lints`."""
    return merged_lints(gate_lints(task, plan_too))


def due_reviews(task: Task, errors: list[str] | None = None) -> list[str]:
    """The spec or plan review that is due but not yet a job: its review
    point is on, the check is clean, and the thing to review exists (`specs.md`; a plan with
    jobs and no open planning or research job). Computed, never stored: `sae next` lists it as
    ready, `sae dispatch` adds it."""
    points = task.settings["review"]["points"]
    jobs = task.jobs
    if task.phase == "shaping":
        point, target, review_id = "spec", "spec", "REVIEW-SPEC"
        if not (task.dir / "specs.md").exists():
            return []
    elif task.phase == "planning":
        point, target, review_id = "plan", "plan", "REVIEW-PLAN"
        if any(j["kind"] in ("planning", "research") and j["status"] != "done" for j in jobs.values()):
            return []
        if not any(not is_generated(i, j) and j["kind"] not in ("planning", "research") for i, j in jobs.items()):
            return []
    else:
        return []
    if point not in points or any(j["kind"] == "review" and j.get("target") == target for j in jobs.values()):
        return []
    if errors is None:
        errors = check_lint(task)[0]
    return [] if errors else [review_id]


def add_due_review(task: Task, review_id: str) -> None:
    target = "spec" if review_id == "REVIEW-SPEC" else "plan"
    # Difficulty null: a task-level review follows the task difficulty.
    add_generated_job(task, review_id, "review", [], None, target, f"{target} review is a review point")


def run_check(task: Task, write: bool = True, plan_too: bool | None = None) -> tuple[list[str], list[str], list[str]]:
    """Lints by phase. Returns (errors, warnings, due spec or plan reviews). With `write` (sae
    approve) it also logs the check and adds the due reviews; `sae check` passes False.
    `plan_too`: see `gate_lints`; each gate logs its own check event."""
    gates = gate_lints(task, plan_too)
    errors, warnings = merged_lints(gates)
    due = due_reviews(task, errors)
    if write:
        for gate, gate_errors, gate_warnings in gates:
            task.event(f"{gate}.checked", errors=len(gate_errors), warnings=len(gate_warnings))
        for review_id in due:
            add_due_review(task, review_id)
    return errors, warnings, due
