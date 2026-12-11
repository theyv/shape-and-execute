"""Model resolution: which harness, model and effort run a job, and why.

`resolve_model` is the one function behind the dispatch header, `sae next`, the next-step card,
the viewer and the review-mark tooltips. It returns a dict:

  harness, model (exact: a Codex family resolved to its newest version), model_entry (the model
  list entry), effort, tier (or None), phase, level, difficulty, source (global | project | task
  | override: the nearest level that chose the pair), sources ({cell, tier, harness}), fallback (the
  column whose cell an `easy` job uses when no layer sets its own, or None), override
  (the override applied, or None), routed (what routing alone would choose, when an override
  applies), family ({family, newest} when a Codex family was resolved), and provenance for each
  of harness, model and effort ({source, setting, by when known}).
"""

from __future__ import annotations

import re

from .common import CONFIG_HINT, EXIT_CONFIG, EXIT_USAGE, HARNESSES, LEVEL_PHASE_OF_KIND, WRITER_KINDS, SaeError, fail
from .config import (
    PHASE_DIFFICULTIES,
    cell_use,
    config_fallback_line,
    effective_cell,
    effective_routing,
    fix_provider,
    load_config,
    model_entry,
    other_harness,
    pair_error,
    routing_layers,
    task_difficulty,
)
from .graph import fix_target
from .tasks import Task, is_generated

TASK_TARGETS = ("spec", "plan", "integration")
# the planner subagent's job ID (references/modes/plan.md); before it exists it is the planned planner
PLANNER_ID = "PLAN"
SOURCE_RANK = {"global": 0, "project": 1, "task": 2, "override": 3}


def phase_of(kind: str) -> str:
    if kind == "review":
        return "review"
    return LEVEL_PHASE_OF_KIND.get(kind, "execution")


def planned_review_target(task: Task, job_id: str) -> str | None:
    """The target of a review ID that is not (yet) a job: REVIEW-SPEC, REVIEW-<JOB-ID>, …"""
    if not job_id.startswith("REVIEW-"):
        return None
    rest = job_id[len("REVIEW-"):]
    if rest.lower() in TASK_TARGETS:
        return rest.lower()
    return rest if rest in task.jobs else None


def planned_planner(task: Task) -> bool:
    """PLAN may still be added: shaping or planning, no planning job, no plan approval and no
    planned job graph (a graph without a planner job was planned inline)."""
    jobs = task.jobs
    return (task.phase in ("shaping", "planning") and PLANNER_ID not in jobs
            and "plan" not in (task.info.get("approvals") or {})
            and not any(j["kind"] == "planning" for j in jobs.values())
            and not any(not is_generated(i, j) and j["kind"] != "research" for i, j in jobs.items()))


def override_key(task: Task, job_id: str) -> str:
    """The key in task.overrides: a job ID, or the round-1 ID of a review (all its rounds)."""
    job = task.jobs.get(job_id)
    if job and job["kind"] == "review" and job.get("target"):
        target = job["target"]
        return f"REVIEW-{target.upper()}" if target in TASK_TARGETS else f"REVIEW-{target}"
    return job_id


def job_context(task: Task, job_id: str) -> dict:
    """Kind, phase, level and difficulty of a job or a planned review."""
    job = task.jobs.get(job_id)
    if job is None:
        target = planned_review_target(task, job_id)
        if target is not None:
            job = {"kind": "review", "target": target, "difficulty": None}
        elif job_id == PLANNER_ID and planned_planner(task):
            job = {"kind": "planning", "difficulty": task_difficulty(task.settings)}  # as `sae job add PLAN` sets it
        else:
            fail(EXIT_USAGE, f"No job {job_id} in task {task.id}.")
    kind = job["kind"]
    phase = phase_of(kind)
    if kind == "review":
        target = job.get("target")
        if target in task.jobs and target not in TASK_TARGETS:
            difficulty = task.jobs[target].get("difficulty") or "normal"
        else:
            difficulty = job.get("difficulty") or task_difficulty(task.settings)
    else:
        difficulty = job.get("difficulty") or "normal"
    if difficulty not in PHASE_DIFFICULTIES[phase]:
        # a review of a mechanical or easy job; planning is never mechanical or easy. The owner
        # rejected a weaker model for review.
        difficulty = "normal"
    return {"kind": kind, "phase": phase, "level": task.settings["levels"][phase], "difficulty": difficulty,
            "target": job.get("target")}


def routed_harness(task: Task, kind: str) -> str:
    orchestrator = task.info.get("orchestrator_harness")
    if kind == "review":
        provider = task.settings["review"]["provider"]
        if provider != "cross-harness":
            return provider
        if not orchestrator:
            fail(EXIT_USAGE, "The task has no orchestrator harness. Add --harness claude|codex.")
        return other_harness(orchestrator)
    if not orchestrator:
        fail(EXIT_USAGE, "The task has no orchestrator harness. Add --harness claude|codex.")
    return orchestrator


def writer_for_fixes(task: Task, job_id: str) -> str | None:
    """Writer whose fix rule the job or job review can edit."""
    job = task.jobs.get(job_id)
    if job is None:
        target = planned_review_target(task, job_id)
    elif job["kind"] in WRITER_KINDS:
        return job_id
    elif job["kind"] == "review":
        target = job.get("target")
    else:
        return None
    if target not in TASK_TARGETS and task.jobs.get(target, {}).get("kind") in WRITER_KINDS:
        return target
    return None


def origin(source: str, setting: str, by: str | None = None) -> dict:
    result = {"source": source, "setting": setting}
    if by:
        result["by"] = by
    return result


def setting_origin(task: Task | None, source: str, setting: str, value) -> dict:
    by = task.setting_actor(setting, value) if task is not None and source == "task" else None
    return origin(source, setting, by)


def fix_harness_default(task: Task, writer_id: str | None) -> dict:
    """Fallback harness for a writer's fixes, or for an integration fix (writer_id=None)."""
    provider = fix_provider(task.settings)
    if provider in HARNESSES:
        by = task.setting_actor("fix_provider", provider)
        return {"harness": provider, **origin("task-fix-provider", "fix_provider", by)}
    attempts = task.jobs[writer_id]["attempts"] if writer_id else []
    if attempts and attempts[-1].get("harness"):
        n = attempts[-1].get("n", len(attempts))
        return {"harness": attempts[-1]["harness"], "writer": writer_id, "attempt": n,
                **origin("writer-attempt", f"jobs.{writer_id}.attempts.{n}.harness")}
    return {"harness": routed_harness(task, "implementation"), **origin("orchestrator", "orchestrator_harness")}


def harness_route(task: Task, job_id: str, harness: str | None = None, provider: str | None = None) -> dict:
    """Choose the harness and which saved override, if any, applies before scoring the pair."""
    ctx = job_context(task, job_id)
    is_fix = bool(task.jobs.get(job_id, {}).get("fix_of"))
    writer = fix_target(task, job_id) if is_fix else None
    writer_rule = (task.info.get("fix_overrides") or {}).get(writer)
    key = override_key(task, job_id)
    override = (task.info.get("overrides") or {}).get(key)
    is_review = ctx["kind"] == "review"
    if is_fix:
        base = fix_harness_default(task, writer)
    elif is_review:
        base = {"harness": routed_harness(task, ctx["kind"]),
                **setting_origin(task, "task", "review.provider", task.settings["review"]["provider"])}
    else:
        base = {"harness": routed_harness(task, ctx["kind"]), **origin("routing", "orchestrator_harness")}
    chosen, source = base["harness"], {k: v for k, v in base.items() if k != "harness"}
    if writer_rule:
        chosen = writer_rule["harness"]
        source = origin("writer-rule", f"fix_overrides.{writer}", writer_rule.get("by"))
        source["writer"] = writer
    if override and override.get("harness"):
        chosen = override["harness"]
        source = origin("override", f"overrides.{key}", override.get("by"))
    flag = (provider or harness) if is_review else harness
    fallback_harness = writer_rule["harness"] if writer_rule else base["harness"]
    if flag:
        if flag != chosen:
            override = writer_rule = None
        chosen, source = flag, origin("flag", "--provider" if is_review and provider else "--harness")
    return {"harness": chosen, "provenance": source, "context": ctx, "fix": is_fix, "writer": writer,
            "override": override, "override_key": key, "writer_rule": writer_rule if not override else None,
            "fallback_harness": fallback_harness}


class TableRoutingError(SaeError):
    def __init__(self, problem: str, missing_harness: str | None = None):
        advice = ""
        if missing_harness:
            advice = (" Set the review provider (sae set <task> reviewer=…) to a configured harness, "
                      f"or add {missing_harness} in setup.")
        super().__init__(EXIT_CONFIG, f"{problem}.{advice}\n{CONFIG_HINT}")
        self.problem = problem
        self.missing_harness = missing_harness


def route(config: dict, layers: list, harness: str, ctx: dict, task: Task | None = None) -> dict:
    """The cell of the job's phase table for one harness: model entry, effort, tier, sources."""
    if harness not in (config.get("routing") or {}) or harness not in (config.get("models") or {}):
        raise TableRoutingError(f"The user config has no models or routing for {harness}", missing_harness=harness)
    effective = effective_routing(layers, harness)
    where = f"routing.{harness}.tables.{ctx['phase']}.{ctx['level']}.{ctx['difficulty']}"
    found = effective_cell(effective, ctx["phase"], ctx["level"], ctx["difficulty"])
    if not found:
        raise TableRoutingError(f'Key "{where}" missing in the user config')
    cell, cell_source, fallback = found
    if fallback:
        where = f"routing.{harness}.tables.{ctx['phase']}.{ctx['level']}.{fallback}"
    tier, pair = cell_use(effective, cell)
    if pair is None:
        what = f"tier {tier} is not defined" if tier else "the cell has no model and effort while tiers are off"
        raise TableRoutingError(f"{where} ({cell_source}): {what}")
    tier_source = effective["tiers"][tier][1] if tier else None
    nearest = max((s for s in (cell_source, tier_source) if s), key=SOURCE_RANK.get)
    pair_setting = f"routing.{harness}.tiers.{tier}" if tier else where
    pair_origin = setting_origin(task, tier_source or cell_source, pair_setting, pair if tier else cell)
    if task is not None:
        # A task edit can choose a tier or move the job to a different cell without changing the pair itself.
        level_key = f"levels.{ctx['phase']}"
        via = [setting_origin(task, "task", level_key, ctx["level"])]
        if tier:
            via.append(setting_origin(task, cell_source, where, cell))
        if "tier" in cell and "model" in cell and "tiers_in_cells" in effective:
            on, switch_source = effective["tiers_in_cells"]
            via.append(setting_origin(task, switch_source, f"routing.{harness}.tiers_in_cells", on))
        if edits := [item for item in via if item.get("by")]:
            pair_origin["via"] = edits
    return {"harness": harness, "model_entry": pair["model"], "effort": pair["effort"], "tier": tier,
            "source": nearest, "sources": {"cell": cell_source, "tier": tier_source}, "fallback": fallback,
            "where": pair_setting, "pair_origin": pair_origin}


def version_key(slug: str) -> tuple:
    found = re.search(r"\d+(?:\.\d+)*", slug)
    return tuple(int(p) for p in found.group(0).split(".")) if found else ()


def newest_of_family(catalog: list[dict], family: str) -> dict | None:
    matches = [m for m in catalog if m.get("visibility") in (None, "list")
               and isinstance(m.get("model"), str) and m["model"].endswith(f"-{family}")]
    return max(matches, key=lambda m: version_key(m["model"])) if matches else None


def resolve_family(harness: str, entry: dict, effort: str) -> tuple[str, dict | None]:
    """(exact model, {family, newest}) — a Codex family resolves to the newest catalog version."""
    if harness != "codex" or not entry.get("family"):
        return entry["model"], None
    from .setup_mode import codex_catalog
    family = entry["model"]
    newest = newest_of_family(codex_catalog() or [], family)
    if newest is None:
        fail(EXIT_CONFIG, f"cannot resolve family '{family}': pin an exact version in setup.\n{CONFIG_HINT}")
    if newest.get("efforts") and effort not in newest["efforts"]:
        fail(EXIT_CONFIG, f"{newest['model']} (newest {family}) does not accept effort {effort!r} "
                          f"(accepts {', '.join(newest['efforts'])}).\n{CONFIG_HINT}")
    return newest["model"], {"family": family, "newest": newest["model"]}


def resolve_model(task: Task, job_id: str, config: dict, harness: str | None = None,
                  provider: str | None = None, exact: bool = True) -> dict:
    """Harness, model and effort for one dispatch of `job_id` (a job or a planned review).

    `harness`/`provider` are the dispatch flags (one dispatch only). `exact=False` leaves Codex
    families unresolved (no catalog read), for read-only listings."""
    choice = harness_route(task, job_id, harness, provider)
    ctx = choice["context"]
    layers = routing_layers(config, task.root, task.settings)
    chosen = choice["harness"]
    override, writer_rule = choice["override"], choice["writer_rule"]
    rule = override or writer_rule or {}
    pins = rule.keys() & {"model", "effort"}
    unavailable = False
    table_error = None
    try:
        table = route(config, layers, chosen, ctx, task)
    except TableRoutingError as exc:
        if not choice["fix"]:
            raise
        table = None
        unavailable = bool(exc.missing_harness)
        if unavailable or len(pins) < 2:
            table_error = exc.problem
    where = f"routing.{chosen}"
    result = table or {
        "harness": chosen, "model_entry": None, "effort": None, "tier": None,
        "source": "unavailable", "sources": {"cell": None, "tier": None}, "fallback": None,
        "where": where, "pair_origin": origin("unavailable", where),
    }
    provenance = {"harness": choice["provenance"], "model": result["pair_origin"], "effort": result["pair_origin"]}
    harness_source = provenance["harness"]["source"]
    # Preserve the existing review source label while exposing its effective setting in provenance.
    result["sources"]["harness"] = "routing" if harness_source == "task" else harness_source
    routed_choice = None
    if override:
        try:
            fallback_harness = choice["fallback_harness"]
            base = table if chosen == fallback_harness else route(config, layers, fallback_harness, ctx)
            if base:
                routed_choice = {k: base[k] for k in ("harness", "model_entry", "effort", "tier", "source")}
        except SaeError:
            pass
    if override or writer_rule:
        key = choice["override_key"] if override else choice["writer"]
        source = "override" if override else "writer-rule"
        setting = f"overrides.{key}" if override else f"fix_overrides.{key}"
        for field, result_key in (("model", "model_entry"), ("effort", "effort")):
            if field in rule:
                result[result_key] = rule[field]
                provenance[field] = origin(source, f"{setting}.{field}", rule.get("by"))
        if pins:
            if override or len(pins) == 2:
                result["tier"] = result["fallback"] = None
            result["where"] = f"override of {key}" if override else f"writer rule for {key}"
        if override or pins:
            result["source"] = source

    where = result.pop("where")
    error = table_error or pair_error(config, chosen, result["model_entry"], result["effort"], where)
    result.pop("pair_origin")
    result.update({"model": result["model_entry"], "family": None, "override": override, "routed": routed_choice,
                   "provenance": provenance, **{k: ctx[k] for k in ("phase", "level", "difficulty")}})
    if choice["fix"]:
        result.update({"fix": True, "writer": choice["writer"], "writer_rule": writer_rule})
    if error:
        if choice["fix"]:
            raise FixRoutingError(job_id, result, error, unavailable)
        fail(EXIT_CONFIG, f"{error}.\n{CONFIG_HINT}")
    if exact:
        entry = model_entry(config, chosen, result["model_entry"])
        result["model"], result["family"] = resolve_family(chosen, entry, result["effort"])
    return result


class FixRoutingError(SaeError):
    def __init__(self, job_id: str, routing: dict, error: str, unavailable: bool):
        change = (f"Configure {routing['harness']} in setup or select a configured harness" if unavailable else
                  "Change its override or the routing table" if routing["override"] else
                  "Change the writer rule or the routing table" if routing["writer_rule"] else
                  "Change the routing table")
        message = (f"{job_id} routes to {routing['harness']} ({harness_source_text(routing)}). "
                   f"{error}. {change} and try again.")
        super().__init__(EXIT_CONFIG, message)
        self.routing = {**routing, "error": message}


def ready_routing(task: Task, job_id: str, config: dict) -> dict:
    """Display data for a ready job. An invalid fix keeps its route on its entry."""
    try:
        result = resolve_model(task, job_id, config, exact=False)
    except FixRoutingError as exc:
        return {"model": short_text(exc.routing), "routing": exc.routing, "routing_error": str(exc)}
    return {"model": short_text(result), "routing": result}


def model_text(res: dict) -> str:
    """`<exact> (<family>, newest)` for a resolved Codex family, else the model."""
    if res.get("family"):
        return f"{res['model']} ({res['family']['family']}, newest)"
    return res["model"]


def harness_source_text(res: dict) -> str:
    source = res["provenance"]["harness"]
    labels = {"orchestrator": "orchestrator harness", "task-fix-provider": "Task Fix provider",
              "override": "job override", "flag": source["setting"]}
    if source["source"] == "writer-attempt":
        return f"inherited from {source['writer']} attempt {source['attempt']}"
    if source["source"] == "writer-rule":
        return f"writer rule for {source['writer']}"
    return labels.get(source["source"], source["source"])


def actor_text(res: dict) -> str:
    """Show who set the values and the settings responsible for them."""
    edits: dict = {}
    for field in ("harness", "model", "effort"):
        item = res["provenance"][field]
        for source in (item, *item.get("via", [])):
            by = source.get("by")
            if by:
                setting = source["setting"]
                if source["source"] in ("override", "writer-rule"):
                    setting = ("job override" if source["source"] == "override" else "writer rule") + " " + setting.split(".")[1]
                edits.setdefault((by, setting), []).append(field)
    labels = {"viewer": "viewer", "cli": "CLI", "external": "external edit"}
    return "".join(f" · {', '.join(fields)} from {labels.get(by, by)} ({setting})"
                   for (by, setting), fields in edits.items())


def routing_text(res: dict) -> str:
    """One line: where the pair came from (dispatch header, `sae next`)."""
    if res.get("override"):
        at = (res["override"].get("at") or "")[:10]
        routed = res.get("routed")
        was = (f"; routing: {routed['harness']} · {routed['model_entry']} · {routed['effort']}" if routed else "")
        head = f"override (set {at}){was}"
    elif res.get("writer_rule") and res["sources"]["cell"] is None:
        head = "writer rule supplies model and effort"
    else:
        head = f"{res['phase']} · {res['level']} · {res['difficulty']}"
        if res.get("fallback"):  # [EASY-UPGRADE]: no layer sets the cell
            head += f" (no {res['difficulty']} cell: uses the {res['fallback']} cell; fix: setup mode)"
        sources = res["sources"]
        if res.get("tier"):
            head += f" → tier {res['tier']} (cell: {sources['cell']}, tier: {sources['tier']})"
        else:
            head += f" → cell ({sources['cell']})"
    source = f" · harness: {harness_source_text(res)}" if res.get("fix") else ""
    return head + source + actor_text(res)


def short_text(res: dict) -> str:
    """`harness · model · effort` plus its sources (cards, lists)."""
    text = " · ".join(res[field] or "unavailable" for field in ("harness", "model", "effort"))
    if res.get("override"):
        text += " · override"
    elif res["source"] not in ("global", "writer-rule", "unavailable"):
        text += f" ({res['source']})"
    if res.get("fallback"):
        text += f" · {res['fallback']} cell"
    if res.get("fix"):
        text += f" · harness: {harness_source_text(res)}"
    return text + actor_text(res)


def easy_fallback_notice(task: Task, config: dict | None = None) -> str | None:
    """The one line `sae status` prints when `easy` falls back to `mechanical` for this task's
    routing ([EASY-UPGRADE]); None without a readable config. Reads only."""
    if config is None:
        try:
            config = load_config(required=False)
        except SaeError:
            return None
    return config_fallback_line(config, task.root, task.settings)
