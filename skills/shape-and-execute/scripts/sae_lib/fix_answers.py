"""Which findings a fix job answers ([APPROACH-PARAGRAPH], [EDGE-SPLIT-ROUND]), the recurring ones
among them, the Cause check at collect ([CAUSE-REQUIRED]) and what the next review round of the
target gets about them ([CAUSE-CHECK]).

`sae job add --fix-of` stores `answers = {round, selected}` on the fix: the review round it
answers and the `--findings` selection (None: the whole round minus the findings let go). The
first `sae dispatch` adds `findings` (the resolved selection) and `recurring` (the round's
recurrence marks among them); resume and collect use only that stored decision."""

from __future__ import annotations

import re
from pathlib import Path

from .common import read_text
from .fix_loop import let_go_finding
from .graph import review_rounds, unaccepted_changes
from .markdown import has_content, md_section
from .park_story import INTEGRATION, answered_round, fixes_of, fix_key
from .review_findings import review_finding_blocks
from .tasks import Task, result_file


def round_finding_ids(task: Task, round_id: str) -> list[tuple[str, str]]:
    """(id, title) of each finding of a review round: its number, or its position when the
    review numbers none, as the recurrence marks name it."""
    text = read_text(result_file(task, round_id))
    return [(f.number or str(i), f.title) for i, f in enumerate(review_finding_blocks(text), 1)]


def answered_review_round(task: Task, fix_of: str) -> str | None:
    """`sae job add --fix-of`: the changes-required round a new fix answers. An integration fix
    names it; a job fix answers the target's last round while that round is done and requires
    changes. A fix added for an amendment or a walkthrough answers none."""
    target = task.jobs[fix_of]
    if target["kind"] == "review":
        return fix_of
    rounds = review_rounds(task, fix_of)
    return rounds[-1] if rounds and unaccepted_changes(task.jobs[rounds[-1]]) else None


def parse_selection(task: Task, round_id: str | None, value: str | None) -> tuple[list[str] | None, str | None]:
    """(selection, error) of `--findings 1,3`: the finding IDs of the answered round, in its order."""
    if value is None:
        return None, None
    if round_id is None:
        return None, "--findings: this fix answers no changes-required review round, so it has no findings to select."
    wanted = [w.lstrip("#") for w in re.split(r"[\s,]+", value.strip()) if w]
    found = round_finding_ids(task, round_id)
    ids = [i for i, _ in found]
    unknown = [w for w in wanted if w not in ids]
    if not wanted or unknown:
        listing = "; ".join(f"{i}: {t}" for i, t in found) or "none"
        problem = f"{round_id} has no finding {', '.join(unknown)}" if unknown else "name at least one finding"
        return None, f"--findings: {problem}. Its findings are: {listing}."
    return [i for i in ids if i in wanted], None


def let_go_reasons(task: Task, round_id: str, events: list[dict]) -> dict[str, str]:
    """Finding ID -> reason of each finding of the round let go in triage; the latest reason wins."""
    titles = {t: i for i, t in round_finding_ids(task, round_id)}
    reasons: dict[str, str] = {}
    for event in events:
        if event.get("type") != "decision" or not event.get("let_go") or event.get("job") != round_id:
            continue
        finding, reason = event.get("finding"), event.get("reason")
        if finding is None:
            finding, reason = let_go_finding(event.get("summary"))
        finding = titles.get(str(finding), str(finding))
        reasons[finding] = str(reason or "")
    return reasons


def answered_findings(task: Task, fix_id: str, events: list[dict]) -> list[str]:
    """The finding IDs a fix answers: the stored decision of its first dispatch, else its
    `--findings` selection, else every finding of its round minus the ones let go."""
    answers = task.jobs[fix_id].get("answers") or {}
    if answers.get("findings") is not None:
        return answers["findings"]
    if answers.get("selected") is not None:
        return answers["selected"]
    round_id = answered_round(task, fix_id, events)
    if not round_id or round_id not in task.jobs:
        return []
    let_go = let_go_reasons(task, round_id, events)
    return [i for i, _ in round_finding_ids(task, round_id) if i not in let_go]


def mark_fix_answers(task: Task, fix_id: str) -> None:
    """The first `sae dispatch` of a fix fixes the findings it answers and the recurring ones
    among them; resume and collect use this decision, whatever triage logs later."""
    answers = task.jobs[fix_id].get("answers")
    if not answers or not answers.get("round"):
        return
    findings = answered_findings(task, fix_id, task.events())
    marks = task.jobs[answers["round"]].get("recurring_findings") or []
    answers["findings"] = findings
    answers["recurring"] = [m for m in marks if m["number"] in findings]


def recurring_answered(task: Task, fix_id: str) -> list[dict]:
    """The recurrence marks of the findings a fix answers: non-empty when its prompt carries the
    approach paragraph."""
    return (task.jobs[fix_id].get("answers") or {}).get("recurring") or []


def join_and(items: list[str]) -> str:
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} and {items[-1]}"


def findings_text(ids: list[str]) -> str:
    """"finding 3" or "findings 1 and 4"."""
    return f"finding{'s' if len(ids) > 1 else ''} {join_and(ids)}"


def earlier_text(marks: list[dict]) -> str:
    """"finding 3 of round 1 and findings 1 and 4 of round 2": the earlier findings of the marks."""
    by_round: dict[int, list[str]] = {}
    for mark in marks:
        for ref in mark["earlier"]:
            numbers = by_round.setdefault(ref["round"], [])
            if ref["number"] not in numbers:
                numbers.append(ref["number"])
    return join_and([f"{findings_text(n)} of round {r}" for r, n in sorted(by_round.items())])


def approach_fill_ins(task: Task, fix_id: str) -> dict | None:
    """The fill-ins of the approach paragraph and the files it asks the worker to read: the
    earlier review results and the results of the fixes that answered the earlier findings."""
    marks = recurring_answered(task, fix_id)
    if not marks:
        return None
    key = fix_key(task, fix_id)
    rounds = {task.jobs[r].get("round") or n: r for n, r in enumerate(review_rounds(task, key), 1)}
    events = task.events()
    earlier = {(ref["round"], ref["number"]) for mark in marks for ref in mark["earlier"]}
    reads: list[Path] = []
    for number in sorted({r for r, _ in earlier}):
        review_id = rounds.get(number)
        if not review_id:
            continue
        reads.append(result_file(task, review_id))
        for fix in fixes_of(task, key):
            if fix == fix_id or answered_round(task, fix, events) != review_id:
                continue
            if any((number, n) in earlier for n in answered_findings(task, fix, events)):
                path = result_file(task, fix)
                if path.is_file():
                    reads.append(path)
    files = sorted({f for mark in marks for f in mark["files"]})
    return {"ids": join_and([m["number"] for m in marks]), "earlier": earlier_text(marks),
            "files": join_and(files), "marks": marks, "reads": reads}


def missing_cause(task: Task, job_id: str, status: str, meta: dict, body: str) -> str | None:
    """[CAUSE-REQUIRED]: why `sae collect` refuses a done result, or None. Only a fix whose prompt
    carried the approach paragraph needs `## Cause`. A result that reports `changes: none`
    records work done before the fix was registered ([EDGE-RECORDED-AFTER]); it needs none."""
    marks = recurring_answered(task, job_id)
    if status != "done" or not marks or str(meta.get("changes")) == "none":
        return None
    if has_content(md_section(body, "Cause")):
        return None
    round_id = task.jobs[job_id]["answers"]["round"]
    findings = findings_text([m["number"] for m in marks])
    return (f"{job_id}: the result has no `## Cause` section, or it is empty. The prompt carried the approach "
            f"paragraph for recurring {findings} of {round_id}; sae collects the result only with that section. "
            f"Nothing was collected. Resume the worker:\n"
            f"  sae dispatch {task.id} {job_id} --resume --reason \"write the ## Cause section\"")


def proposal_judged_by(task: Task, job_id: str) -> str | None:
    """The target whose next review round judges an Approach proposal of a fix: its writer job or
    `integration`; None when the fix answers no review round."""
    key = fix_key(task, job_id)
    return key if key and answered_round(task, job_id) else None


def next_review_inputs(task: Task, review_id: str) -> tuple[list[tuple[Path, str, str]], list[tuple[str, str, str]]]:
    """[CAUSE-CHECK] for review round k + 1 of a job or the integration: (result, "finding 1" or
    "findings 1 and 3", round) of each done fix of round k whose prompt carried the paragraph, and (round, finding,
    reason) of each finding of round k let go in triage."""
    review = task.jobs[review_id]
    key = review.get("target")
    if key != INTEGRATION and key not in task.jobs:
        return [], []
    rounds = review_rounds(task, key)
    if review_id not in rounds or rounds.index(review_id) == 0:
        return [], []
    previous = rounds[rounds.index(review_id) - 1]
    events = task.events()
    causes = []
    for fix in fixes_of(task, key):
        marks = recurring_answered(task, fix)
        if marks and task.jobs[fix]["status"] == "done" and answered_round(task, fix, events) == previous:
            causes.append((result_file(task, fix), findings_text([m["number"] for m in marks]), previous))
    let_go = [(previous, finding, reason) for finding, reason in let_go_reasons(task, previous, events).items()]
    return causes, let_go


def fix_answers_record(task: Task, fix_of: str, selection: str | None) -> tuple[dict | None, str | None]:
    """(answers, error) to store on a new fix job (`sae job add --fix-of`)."""
    round_id = answered_review_round(task, fix_of)
    selected, error = parse_selection(task, round_id, selection)
    if error:
        return None, error
    return {"round": round_id, "selected": selected}, None

