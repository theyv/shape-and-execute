"""Dispatch prompts and the external review command (model and effort always explicit)."""

from __future__ import annotations

import json
import os
import re
import shlex
from pathlib import Path
from typing import Callable

from .common import (ASK_CLASSES, PARK_CLASSES, SKILL_DIR, WRITER_KINDS, glob_regex, in_scope, read_text,
                     sae_prefix)
from .config import cfg
from .findings import ADR_INDEX, adr_folders, adr_pointer_records, decision_inputs
from .gitutil import git
from .graph import fix_target, review_rounds
from .markdown import split_frontmatter
from .fix_answers import approach_fill_ins, next_review_inputs
from .park_story import proposal_results
from .review_findings import recurrence_lines
from .routing import job_context
from .stakes import prompt_block
from .tasks import Task, as_list, job_file, job_meta, result_file, tasks_dir
from .workspaces import job_branch, workspace_of, workspace_owner


# [PROMPT-SAE] Texts that dispatch prompts carry. Fill them with str.format; reword them only in the
# prompt-text job of a task, so the owner reads every prompt change in one diff.
# [STAKES-POINTER], [AMEND-1], [AMEND-2] one Project Stakes block in every dispatch prompt: STAKES_LINE and the
# section text, or the "not set" text. STAKES_LONG_SUFFIX replaces the section text of a long section.
STAKES_LINE = ('Project Stakes: how much care this project needs (from {path}, section "Project Stakes"). '
               "Work to this bar. Leaving out what the bar does not need is expected, not a failure. "
               "They never lower the requirements you were given:")
STAKES_LONG_SUFFIX = " The section is longer than {limit} lines: read it before you start."
STAKES_NOT_SET_LINE = ("Project Stakes: how much care this project needs. Not set, so set the bar yourself: from the "
                       "repository instructions and the README, judge who uses it, what breakage is acceptable and "
                       "what matters now. Then work to that bar. Leaving out what the bar does not need is "
                       "expected, not a failure. They never lower the requirements you were given.")
# [FIX-WORKER] the next review round's prompt, when the fix result has an Approach proposal.
APPROACH_PROPOSAL_POINTER = 'Read first: the "Approach proposal" in {result}'
# [WRITER-COMMAND] a dispatch that moved the job's earlier result aside (`empty_result_slot`).
EARLIER_RESULT_POINTER = "Read first: your earlier result, moved aside: {path}. Build on it and write the full result again."
# [APPROACH-PARAGRAPH] the fix of a round with recurring findings it answers: the text the owner
# approved (draft v3); sae replaces only {ids}, {earlier findings} and {file}.
APPROACH_PARAGRAPH = """Finding {ids} repeats an area: {earlier findings} named {file}. Read those findings and the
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
APPROACH_READS = "The earlier findings and the fixes that answered them:"
# [CAUSE-CHECK] review round k + 1: the Cause section of each fix of round k that carried the
# paragraph, and each finding of round k let go in triage.
CAUSE_POINTER = 'Read first: the "Cause" in {result}. Check recurring {findings} of {round} against it.'
LET_GO_POINTER = "Let go in triage: {round} finding {finding}: {reason}"


def profile_meta(task: Task) -> dict:
    profile = read_text(tasks_dir(task.root) / "repo" / "profile.md")
    return split_frontmatter(profile)[0] if profile else {}


def artifact_language(task: Task, config: dict) -> str:
    return profile_meta(task).get("artifact_language") or cfg(config, "language.artifacts")


def interaction_lines(mode: str) -> list[str]:
    escalate = ASK_CLASSES[mode] + PARK_CLASSES.get(mode, ())
    modes_ref = SKILL_DIR / "references" / "interaction-modes.md"
    if escalate:
        return [f"Interaction mode: {mode} — escalate decisions of these classes:",
                f"  {', '.join(escalate)} ({modes_ref})"]
    return [f"Interaction mode: {mode} — decide every decision class yourself ({modes_ref})"]


def hard_stop_lines() -> list[str]:
    return ["Hard stops — read before you start, escalate every one:",
            f"  {SKILL_DIR / 'references' / 'interaction-modes.md'}, section \"Hard stops\""]


def pointer(label: str, path: Path) -> str | None:
    return f"{label}{path}" if path.exists() else None


def diff_span(task: Task, job_id: str) -> tuple[str, str] | None:
    """The start and end of a job's diff: its first attempt's head and its branch (or last commit)."""
    job = task.jobs[job_id]
    if not task.info.get("git") or not job["attempts"]:
        return None
    start = job["attempts"][0].get("head")
    if task.uses_worktrees:
        end = job_branch(task, workspace_owner(task, job_id))
    else:
        commits = list(job["commits"])
        for other_id, other in task.jobs.items():
            if fix_target(task, other_id) == job_id:
                commits += other["commits"]
        end = commits[-1] if commits else None
    return (start, end) if start and end else None


def diff_command(task: Task, job_id: str, config: dict | None) -> str | None:
    span = diff_span(task, job_id)
    return f"git -C {shlex.quote(str(task.root))} diff {span[0]}..{span[1]}" if span else None


POINTER_LIMIT = 10  # [POINTER-LIMIT] record lines; directory lines do not count
INSTRUCTION_FILES = ("AGENTS.md", "CLAUDE.md")


def path_tokens(text: str) -> list[str]:
    """The relative paths a text names word for word: words with a `/` inside, or one folder name
    ending in `/` (`src/`); never `..`."""
    tokens = (t.rstrip(".") for t in re.findall(r"(?<![\w./-])[\w.-]+(?:(?:/[\w.-]+)+/?|/)(?![\w.-])", text))
    return [t for t in tokens if t.strip("/") and ".." not in t.split("/")]


def is_glob(pattern: str) -> bool:
    return bool(re.search(r"[*?]", pattern))


def glob_covers(pattern: str, folder: str) -> bool:
    """True when the glob `pattern` can match a path inside `folder` (`a/**/*.py` covers `a/b`;
    `a/*.py` does not). Component by component, with the semantics of `glob_regex`."""
    parts = [p for p in pattern.strip("/").split("/") if p]

    def closure(states: set[int]) -> set[int]:
        out = set(states)
        for i in states:  # `**` also matches zero folders
            while i < len(parts) and parts[i] == "**":
                i += 1
                out.add(i)
        return out

    states = closure({0})
    for name in folder.strip("/").split("/"):
        following = set()
        for i in states:
            if i >= len(parts):
                continue
            if parts[i] == "**":
                following.add(i)
            elif "**" in parts[i]:  # `x**y` crosses folders: once `x` matches, anything below can match
                if re.match(glob_regex(parts[i].split("**")[0]).pattern[:-1], name):
                    return True
            elif glob_regex(parts[i]).match(name):
                following.add(i + 1)
        states = closure(following)
        if not states:
            return False
    return any(i < len(parts) for i in states)


def glob_folders(checkout: Path, pattern: str) -> list[str]:
    """The folders of the checkout inside the literal start of a glob that the glob covers, top down."""
    parts = pattern.strip("/").split("/")
    literal = "/".join(parts[:next(i for i, part in enumerate(parts) if is_glob(part))])
    start = checkout / literal if literal else checkout
    found = []
    for here, subdirs, _ in os.walk(start):
        rel_here = Path(here).relative_to(checkout).as_posix()
        subdirs[:] = sorted(d for d in subdirs if d != ".git"
                            and glob_covers(pattern, d if rel_here == "." else f"{rel_here}/{d}"))
        found += [d if rel_here == "." else f"{rel_here}/{d}" for d in subdirs]
    return found


def guarded_paths(task: Task, job_id: str, checkout: Path) -> tuple[list[str], Callable[[str], bool]]:
    """The paths a job works on and the test of a record's path entry against them
    ([DECISION-MATCH]): a review on the diff, a worker on `scope`, else on its job file."""
    job = task.jobs[job_id]
    if job["kind"] == "review":
        target, span = job.get("target"), None
        if target == "integration":  # the whole task diff
            base, branch = (task.info.get("base") or {}).get("commit"), task.info.get("branch")
            span = (base, branch) if base and branch else None
        elif target in task.jobs:
            span = diff_span(task, target)
        changed = []
        if span and task.info.get("git"):
            # --no-renames: a rename lists its source too, so the source's records still match
            changed = git(task.root, "diff", "--name-only", "--no-renames", f"{span[0]}..{span[1]}",
                          check=False).splitlines()
        return changed, lambda entry: any(in_scope(f, [entry]) for f in changed)
    scope = [str(s).strip("`").strip() for s in as_list(job_meta(task, job_id).get("scope"))]
    if scope:  # an entry inside the scope, the scope inside a folder entry, or a glob covering a folder entry
        return scope, lambda entry: any(
            in_scope(entry, [s]) or in_scope(s, [entry])
            or (is_glob(s) and not (checkout / entry).is_file() and glob_covers(s, entry)) for s in scope)
    named = path_tokens(read_text(job_file(task, job_id), "") or "")
    # the job file names the entry, a path inside a folder entry, or the entry's folder
    return named, lambda entry: any(in_scope(t, [entry]) or t.rstrip("/") == entry.rpartition("/")[0]
                                    for t in named)


def guard_lines(task: Task, job_id: str, checkout: Path) -> list[str]:
    """[WORKER-POINTERS], [REVIEW-POINTERS], [DIR-POINTERS]: the index lines of the records that
    guard the job's paths, at most POINTER_LIMIT, then the AGENTS.md / CLAUDE.md files in the
    folders of those paths below the repository root. Links open from `checkout`."""
    if task.jobs[job_id]["kind"] not in ("implementation", "integration", "validation", "review"):
        return []
    paths, guards = guarded_paths(task, job_id, checkout)
    if not paths:
        return []
    hits = [(folder, line) for folder, line, entries in adr_pointer_records(checkout, profile_meta(task))
            if any(guards(entry) for entry in entries)]
    lines = []
    if hits:
        lines += ["Decision records that guard these paths — open the ones your work touches:",
                  *(line for _, line in hits[:POINTER_LIMIT])]
        rest = hits[POINTER_LIMIT:]
        if rest:
            indexes = dict.fromkeys(f"{folder}/{ADR_INDEX}" for folder, _ in rest)
            lines.append(f"+{len(rest)} more, see {', '.join(indexes)}")
    folders = []
    for path in paths:
        parts = path.strip("/").split("/")
        literal = next((i for i, part in enumerate(parts) if is_glob(part)), len(parts))
        folders += ["/".join(parts[:i]) for i in range(1, literal + 1)]
        if literal < len(parts):  # a glob: also the folders below its literal start that it covers
            folders += glob_folders(checkout, path)
    files = [f"{folder}/{name}" for folder in dict.fromkeys(folders) for name in INSTRUCTION_FILES
             if (checkout / folder / name).is_file()]
    if files:
        lines += ["Directory instructions for these paths — read them:", *(f"- {f}" for f in files)]
    return lines


def index_lines(task: Task) -> list[str]:
    """[INDEX-POINTER]: the index.md of each ADR folder that has one (planner, decision worker)."""
    return [f"Decision-record index:                 {task.root / folder / ADR_INDEX}"
            for folder in adr_folders(task.root, profile_meta(task)) if (task.root / folder / ADR_INDEX).is_file()]


def earlier_round(task: Task, review_id: str) -> str | None:
    """The previous round of a review, or None for round 1."""
    rounds = review_rounds(task, task.jobs[review_id].get("target"))
    index = rounds.index(review_id) if review_id in rounds else 0
    return rounds[index - 1] if index > 0 else None


def decision_source_lines(task: Task, target: str | None) -> list[str]:
    """[DECISION-ANYTIME]: the inputs of a decision job, the same list its job file holds
    (`decision_inputs`), with absolute paths."""
    return [f"{label + ':':<38} {path}" for label, path in decision_inputs(task, target)[1]]


def approach_lines(task: Task, job_id: str) -> list[str]:
    """[APPROACH-PARAGRAPH]: the approach paragraph of a fix that answers recurring findings,
    filled in, and the files it asks the worker to read; empty for any other job."""
    fill = approach_fill_ins(task, job_id)
    if not fill:
        return []
    paragraph = (APPROACH_PARAGRAPH.replace("{ids}", fill["ids"]).replace("{earlier findings}", fill["earlier"])
                 .replace("{file}", fill["files"]))
    mapping = list(recurrence_lines(fill["marks"])) if len(fill["marks"]) > 1 else []
    return [paragraph, *mapping, APPROACH_READS, *[f"  {path}" for path in fill["reads"]]]


def fix_line(task: Task, job_id: str) -> str:
    """What a fix job answers: the review round and the findings selected at dispatch."""
    job = task.jobs[job_id]
    target, answers = job["fix_of"], job.get("answers") or {}
    selected = answers.get("findings", answers.get("selected"))
    findings = ""
    if selected is not None:
        findings = f", findings {', '.join(selected)}" if selected else ", no findings to address"
    review = answers.get("round")
    if not review and fix_target(task, job_id):
        done = [r for r in review_rounds(task, target) if task.jobs[r]["status"] == "done"]
        review = done[-1] if done else None
    head = f"Fixes job {target}" if fix_target(task, job_id) else f"Fixes findings of {target}"
    return head + (f" — review to address: {result_file(task, review)}{findings}" if review else "")


def review_input_lines(task: Task, review_id: str) -> list[str]:
    """[FIX-WORKER], [CAUSE-CHECK]: what review round k + 1 judges besides the findings of round k."""
    causes, let_go = next_review_inputs(task, review_id)
    return ([APPROACH_PROPOSAL_POINTER.format(result=path) for path in proposal_results(task, review_id)]
            + [CAUSE_POINTER.format(result=path, findings=findings, round=round_) for path, findings, round_ in causes]
            + [LET_GO_POINTER.format(round=round_, finding=finding, reason=reason)
               for round_, finding, reason in let_go])


def build_prompt(task: Task, job_id: str, workdir: Path, branch: str | None, model: dict,
                 config: dict, external: bool = False) -> str:
    job = task.jobs[job_id]
    kind = job["kind"]
    d = task.dir
    skill = SKILL_DIR
    roles = skill / "references" / "roles"
    protocol = {
        "implementation": "worker.md", "validation": "worker.md", "integration": "integration-worker.md",
        "research": "research-worker.md", "planning": "planner.md", "review": "reviewer.md",
        "decision": "decision-worker.md",
    }[kind]
    who = {"review": "a reviewer", "decision": "a decision worker", "research": "a research worker",
           "planning": "the planner"}.get(kind, "a worker")
    lines: list[str | None] = [
        f"You are {who} for the shape-and-execute skill. Follow your protocol:",
        f"  {roles / protocol}",
        f"Task: {task.id} · Job: {job_id} ({kind}, {job_context(task, job_id)['difficulty']})",
        prompt_block(task.root),  # [STAKES-POINTER]: exactly one stakes block, read now
    ]
    spec, intent = d / "specs.md", d / "intent.md"
    spec_pointer = pointer("Spec — read the parts your job covers: ", spec)
    profile = tasks_dir(task.root) / "repo" / "profile.md"
    if kind in ("implementation", "integration", "validation"):
        lines += [
            pointer("Job file — what to achieve:            ", job_file(task, job_id)),
            pointer("Shared brief — read first:             ", d / "brief.md"),
            spec_pointer,
            pointer("Repo profile — validation, hot files:  ", profile),
        ]
        if job.get("fix_of"):
            lines.append(fix_line(task, job_id))
            lines += approach_lines(task, job_id)
        if kind == "integration" and job.get("target"):
            lines.append(f"Merge in progress in the workdir: {job_branch(task, job['target'])} into the task "
                         f"branch. Resolve the conflicts, keep both jobs' intent, commit the merge.")
        if kind == "validation":
            lines += ["Workdir — read-only; run every command here:", f"  {workdir}"]
        else:
            lines += ["Workdir — work only here, absolute paths, run every command here:", f"  {workdir}"]
            if branch:
                lines += [f"Branch: {branch} — commit here; never push; never switch branches.",
                          f"Commit format — read before your first commit: {skill / 'references' / 'commit-message.md'}",
                          f"Commit trailers: Task: {task.id} · Job: {job_id} · Model: {model['model']}"]
            else:
                lines.append("No git: change files directly; never delete a file that existed before the task "
                             "unless the spec asks for it.")
        lines.append(f"Run declared verify commands with: {sae_prefix()} verify {task.id} {job_id}")
        result_template = "job-result.md"
    elif kind in ("research", "planning"):
        lines += [
            pointer("Job file — what to find out:           " if kind == "research" else
                    "Job file — what to plan:               ", job_file(task, job_id)),
            pointer("Intent:                                ", intent),
            pointer("Spec:                                  ", spec),
            pointer("Repo profile:                          ", profile),
        ]
        if kind == "planning":
            lines += index_lines(task)
            lines += [f"Task folder — write the brief, the plan and job files only here: {d}",
                      f"Register jobs and lint with sae: {sae_prefix()} job add | check {task.id}"]
        lines += ["Workdir — read-only; run every command here:", f"  {task.root}"]
        result_template = "research-report.md" if kind == "research" else "job-result.md"
    elif kind == "review":
        target = job.get("target")
        previous = earlier_round(task, job_id)
        follow_up = ", plus any listed Cause sections or Approach proposals."
        findings_scope = None
        if previous:
            findings_scope = (f"Round {job.get('round')} — check only the findings of: "
                              f"{result_file(task, previous)}{follow_up}")
        lines.append(f"Target: {target}")
        if target == "spec":
            lines += [pointer("Intent:                                ", intent),
                      pointer("Spec — under review:                   ", spec)]
            spec_text = read_text(spec, "")
            for name in sorted(set(re.findall(r"research/([A-Za-z0-9-]+)\.md", spec_text))):
                lines.append(pointer("Research report linked by the spec:    ", d / "research" / f"{name}.md"))
        elif target == "plan":
            lines += [pointer("Intent:                                ", intent),
                      pointer("Spec:                                  ", spec),
                      pointer("Brief:                                 ", d / "brief.md"),
                      pointer("Plan:                                  ", d / "plan.md"),
                      f"Job files:                             {d / 'jobs'}",
                      f"Graph (needs, kinds, difficulty):      {sae_prefix()} status {task.id}"]
        elif target == "integration":
            base = (task.info.get("base") or {}).get("commit")
            lines += [pointer("Intent:                                ", intent),
                      pointer("Spec:                                  ", spec)]
            branch = task.info.get("branch")
            git_c = f"git -C {shlex.quote(str(task.root))}"
            since = job.get("since")
            if previous and job.get("limit") == "changes":
                lines.append(f"Round {job.get('round')} after a late merge — review only the changes "
                             f"since {previous}{follow_up}")
                if since and branch:
                    lines.append(f"Diff — the new changes: {git_c} diff {since}..{branch}")
            elif previous:
                lines.append(findings_scope)
                if since and branch:
                    lines.append(f"Diff — the fixes: {git_c} diff {since}..{branch}")
            elif base and branch:
                lines.append(f"Diff — the whole change: {git_c} diff {base}..{branch}")
        else:
            lines += [pointer("Job file:                              ", job_file(task, target)),
                      pointer("Result:                                ", result_file(task, target)),
                      spec_pointer]
            diff = diff_command(task, target, config)
            if diff:
                lines.append(f"Diff: {diff}")
            target_dir, _ = workspace_of(task, target, config)
            if target_dir != task.root and target_dir.exists():
                lines.append(f"Job worktree (read only): {target_dir}")
            if previous:
                lines.append(findings_scope)
        lines += review_input_lines(task, job_id)
        lines += ["Workdir — read-only; run every command here:", f"  {task.root}"]
        result_template = "review.md"
    else:  # decision
        target = job.get("target")
        lines += [pointer("Job file — the question:               ", job_file(task, job_id))]
        lines += decision_source_lines(task, target)
        lines += [spec_pointer, pointer("Brief:                                 ", d / "brief.md"),
                  *index_lines(task), "Workdir — read-only; run every command here:", f"  {task.root}"]
        result_template = "decision.md"
    lines += guard_lines(task, job_id, task.root if kind == "review" else workdir)
    if kind != "review":
        lines += interaction_lines(task.settings["interaction"])
        lines += hard_stop_lines()
    lines.append(f"Artifact language: {artifact_language(task, config)}"
                 + (" (code comments follow the repository's existing convention)." if kind in WRITER_KINDS else "."))
    if kind not in ("review",):
        lines.append(f"Out-of-scope problems: {sae_prefix()} finding new \"<title>\" --type defect|friction|follow-up "
                     f"--confidence high|medium|low --source {task.id}/{job_id}")
    result = result_file(task, job_id)
    if external:
        lines += [f"Do not write files. Reply with the review only, in the format of {skill / 'templates' / result_template}",
                  "  (frontmatter with target and verdict first)."]
    else:
        lines += [f"Write your result to: {result}", f"  (template: {skill / 'templates' / result_template})",
                  "When you stop, reply with the result file path only."]
    return "\n".join(line for line in lines if line)


# [REVIEW-TOKENS]: the COMMAND keeps the harness's machine-readable output here, next to the result file;
# `sae collect` reads its tokens and deletes it ([RECORD-PRIVACY]).
REVIEW_OUTPUT_SUFFIX = {"codex": ".codex.jsonl", "claude": ".claude.json"}
# The Claude COMMAND writes the review text (`result` of the JSON output) to the result file.
CLAUDE_RESULT_TEXT = ("import json, sys; text = json.load(open(sys.argv[1]))['result']; "
                      "sys.stdout.write(text if text.endswith('\\n') else text + '\\n')")


def review_output_file(task: Task, job_id: str, harness: str) -> Path:
    """Where the external review COMMAND for `harness` keeps the harness's JSON output."""
    result = result_file(task, job_id)
    return result.with_name(result.stem + REVIEW_OUTPUT_SUFFIX[harness])


def harness_output_files(task: Task, job_id: str) -> list[Path]:
    """[RECORD-PRIVACY] Harness output logs a job may leave: the COMMAND's next to the result file,
    and one an orchestrator kept next to the job file when it ran a harness itself."""
    return [path.with_name(path.stem + suffix) for path in (result_file(task, job_id), job_file(task, job_id))
            for suffix in REVIEW_OUTPUT_SUFFIX.values()]


def review_output_tokens(path: Path, harness: str) -> int | None:
    """[REVIEW-TOKENS] Every input token (cached included) plus output tokens, summed over turns;
    None when the output is missing, unreadable or has no usage."""
    try:
        text = read_text(path)
    except (OSError, UnicodeDecodeError):  # no permission, invalid UTF-8: usage unavailable
        return None
    if not text:
        return None
    if harness == "codex":
        usages = []
        for line in text.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if isinstance(event, dict) and event.get("type") == "turn.completed":
                usages.append((event.get("usage"), ("input_tokens", "output_tokens")))
    else:
        try:
            output = json.loads(text)
        except ValueError:
            return None
        if not isinstance(output, dict):
            return None
        usages = [(output.get("usage"), ("input_tokens", "cache_creation_input_tokens",
                                         "cache_read_input_tokens", "output_tokens"))]
    total, found = 0, False
    for usage, keys in usages:
        if not isinstance(usage, dict):
            continue
        for key in keys:
            value = usage.get(key)
            if isinstance(value, int) and not isinstance(value, bool):
                total, found = total + value, True
    return total if found else None


def external_review_command(task: Task, job_id: str, model: dict, prompt: str) -> str:
    """The review COMMAND: one shell line; printf restores the literal newlines in the review prompt."""
    from .launch import launch_command  # late import: launch imports this module
    return launch_command(task, job_id, model, prompt, task.root)
