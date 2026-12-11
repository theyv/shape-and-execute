"""Review finding fields and recurrence by file across rounds of one target."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator

from .common import read_text
from .gitutil import git
from .graph import review_rounds
from .markdown import md_section, split_frontmatter, strip_html_comments
from .tasks import Task, job_file, result_file
from .workspaces import workspace_of

FINDING_HEADING_RE = re.compile(
    r"^###\s+(?:(\d+)[.)]\s*)?(.+?)(?:\s+[—–-]+\s+(blocking|major|minor)\b.*)?\s*$", re.I
)
FIELD_RE = re.compile(r"^\*\*([^*]+?):?\*\*:?\s*(.*)$")


@dataclass
class ReviewFinding:
    number: str | None
    title: str
    severity: str | None
    lines: list[str] = field(default_factory=list)

    @property
    def reference(self) -> dict[str, str]:
        """A finding is named by its explicit number or its exact title."""
        return {"number": self.number} if self.number is not None else {"title": self.title}

    def field(self, name: str, *, multiline: bool = False) -> str | None:
        """Read a bold field label and its continuation, up to the next field."""
        values: list[str] = []
        active = False
        for line in self.lines:
            label = FIELD_RE.match(line)
            if label:
                active = label.group(1).strip().lower() == name
                if active:
                    values = [label.group(2).strip()]
            elif active and line:
                values.append(line)
            elif not multiline:
                active = False
        return " ".join(filter(None, values)) or None


def finding_label(reference: dict) -> str:
    return reference["number"] if "number" in reference else f'"{reference["title"]}"'


def review_finding_blocks(text: str | None) -> Iterator[ReviewFinding]:
    body = split_frontmatter(text or "")[1]
    finding = None
    for line in strip_html_comments(md_section(body, "Findings") or "").splitlines():
        stripped = line.strip()
        heading = FINDING_HEADING_RE.match(stripped)
        if heading:
            if finding and not finding.title.startswith("<"):
                yield finding
            number, title, severity = heading.groups()
            finding = ReviewFinding(number, title.strip(), severity.lower() if severity else None)
        elif finding:
            finding.lines.append(stripped)
    if finding and not finding.title.startswith("<"):
        yield finding


# A link destination is one citation, even with spaces inside angle brackets.
# In prose the same token scanner handles paths, lists and line-range continuations.
LINK_RE = re.compile(r"\[[^\]\n]*\]\((<[^>\n]+>|[^\s)]+)(?:\s+\"[^\"]*\")?\)")
CODE_RE = re.compile(r"`+([^`\n]+)`+")
TOKEN_RE = re.compile(r"""[^\s`"'“”‘’<>()\[\]{},;!?=|]+""")
LINE_RANGE = r"\d+(?:[-–]\d+)?"
CITATION_RE = re.compile(
    rf"(?:(?:[\da-fA-F]{{7,64}}):)?([\w./\\~@+ -]+?)(:{LINE_RANGE}(?:,\s*{LINE_RANGE})*|#[^\s]+)?"
)
FILE_NAME_RE = re.compile(r"\.[a-zA-Z][a-zA-Z0-9+-]*$")
TASK_DOCUMENTS = frozenset({"brief.md", "intent.md", "plan.md", "spec.md", "specs.md",
                            "settings.json", "state.json", "events.jsonl"})


def citation_tokens(evidence: str) -> Iterator[tuple[str, bool]]:
    for link in LINK_RE.finditer(evidence):
        yield link.group(1).strip("<>"), True
    evidence = LINK_RE.sub(" ", evidence)
    for code in CODE_RE.finditer(evidence):
        token = code.group(1).strip()
        match = CITATION_RE.fullmatch(token)
        if match and match.group(2):
            yield token, False
        else:
            yield from ((part, False) for part in TOKEN_RE.findall(token))
    yield from ((part, False) for part in TOKEN_RE.findall(CODE_RE.sub(" ", evidence)))


def local_path(path: Path, roots: tuple[Path, ...]) -> tuple[Path, Path] | None:
    """Find a checkout and its relative path. Keep historical paths that no longer exist."""
    try:
        # Relative citations are from the reviewed checkout. Absolute ones may name another
        # checkout of this repository, or a resolved spelling of the same checkout path.
        roots = roots if path.is_absolute() else roots[:1]
        absolute = path if path.is_absolute() else roots[0] / path
        normalized = Path(os.path.abspath(absolute))
        resolved = absolute.resolve()
        for root in roots:
            real_root = root.resolve()
            if not resolved.is_relative_to(real_root):
                continue
            for prefix in (root, real_root):
                if normalized.is_relative_to(prefix):
                    return normalized, normalized.relative_to(prefix)
    except (OSError, RuntimeError, ValueError):
        return None
    return None


@dataclass
class EvidencePaths:
    explicit: set[str] = field(default_factory=set)
    basenames: set[str] = field(default_factory=set)

    def confirmed(self, known_basenames: set[str]) -> set[str]:
        return self.explicit | (self.basenames & known_basenames)


def project_path(relative: Path, task_paths: set[str]) -> bool:
    return bool(relative.parts) and ".tasks" not in relative.parts and relative.as_posix() not in task_paths


def evidence_paths(evidence: str, roots: tuple[Path, ...], task_paths: set[str]) -> EvidencePaths:
    paths = EvidencePaths()
    for token, link in citation_tokens(evidence):
        match = CITATION_RE.fullmatch(token.rstrip("."))
        if not match:
            continue
        raw, location = match.groups()
        if raw.endswith(("/", "\\")) or raw.startswith("~") and not raw.startswith("~/"):
            continue
        raw = raw.replace("\\", "/")
        path = Path(raw).expanduser()
        has_directory = "/" in raw
        if not (has_directory or location or link):
            # Spelling alone cannot distinguish a basename from a test name.
            if raw != ".." and project_path(path, task_paths):
                paths.basenames.add(raw)
            continue
        candidate = local_path(path, roots)
        if not candidate:
            continue
        absolute, relative = candidate
        if not project_path(relative, task_paths):
            continue
        if FILE_NAME_RE.search(relative.name) or (location and has_directory) or absolute.is_file():
            paths.explicit.add(relative.as_posix())
    return paths


def shared_path(path: str, earlier: str) -> str | None:
    """Use the longer spelling of a suffix match, comparing whole path components."""
    if path == earlier or path.endswith("/" + earlier):
        return path
    if earlier.endswith("/" + path):
        return earlier
    return None


def findings_with_paths(
    text: str | None, roots: tuple[Path, ...], task_paths: set[str],
) -> Iterator[tuple[ReviewFinding, EvidencePaths]]:
    for finding in review_finding_blocks(text):
        evidence = finding.field("evidence", multiline=True) or ""
        paths = evidence_paths(evidence, roots, task_paths)
        if paths.explicit or paths.basenames:
            yield finding, paths


def tracked_basenames(roots: tuple[Path, ...], task_paths: set[str], wanted: set[str]) -> set[str]:
    found = set()
    for root in roots:
        if found == wanted:
            break
        if not root.is_dir():
            continue
        for spelling in git(root, "ls-files", "-z", check=False).split("\0"):
            path = Path(spelling)
            if path.name in wanted and project_path(path, task_paths) and local_path(path, (root,)):
                found.add(path.name)
    return found


def recurring_findings(task: Task, review_id: str, text: str, config: dict | None) -> list[dict]:
    """[RECUR-MARK]: the persisted finding references, paths and earlier references of this round."""
    review = task.jobs[review_id]
    number = review.get("round") or 1
    if number < 2:
        return []
    target = review["target"]
    workspace = workspace_of(task, target, config)[0] if target in task.jobs and config else task.root
    home = Path(task.info.get("home") or task.root).expanduser()
    roots = tuple(dict.fromkeys((workspace, task.root, home)))

    task_paths = set(TASK_DOCUMENTS)
    for job_id in task.jobs:
        result = result_file(task, job_id)
        archived = result.parent.glob(f"{job_id}.result.attempt-*.md")
        for record in (job_file(task, job_id), result, *archived):
            task_paths.update((record.name, record.relative_to(task.dir).as_posix()))

    current_round = list(findings_with_paths(text, roots, task_paths))
    current = [(finding, paths) for finding, paths in current_round
               if finding.severity in ("blocking", "major")]
    if not current:
        return []
    history = []
    for earlier_id in review_rounds(task, target):
        round_ = task.jobs[earlier_id]
        earlier_number = round_.get("round") or 1
        if earlier_number >= number:
            break
        if round_["status"] == "done":
            earlier_text = read_text(result_file(task, earlier_id))
            for finding, paths in findings_with_paths(earlier_text, roots, task_paths):
                history.append((earlier_number, finding, paths))

    if not history:
        return []
    round_paths = [paths for _, paths in current_round] + [paths for _, _, paths in history]
    known_basenames = {path.rsplit("/", 1)[1] for paths in round_paths for path in paths.explicit if "/" in path}
    if task.info.get("git"):
        wanted = {name for paths in round_paths for name in paths.basenames} - known_basenames
        known_basenames.update(tracked_basenames(roots, task_paths, wanted))
    history = [(n, finding, paths.confirmed(known_basenames)) for n, finding, paths in history]

    marks = []
    for finding, candidates in current:
        paths = candidates.confirmed(known_basenames)
        files, earlier = set(), []
        for earlier_number, earlier_finding, earlier_paths in history:
            shared = {match for path in paths for old in earlier_paths if (match := shared_path(path, old))}
            if shared:
                files.update(shared)
                earlier.append({"round": earlier_number, **earlier_finding.reference})
        if earlier:
            marks.append({**finding.reference, "files": sorted(files), "earlier": earlier})
    return marks


def recurrence_lines(marks: list[dict]) -> Iterator[str]:
    for mark in marks:
        files = ", ".join(mark["files"])
        earlier = "; ".join(f"round {ref['round']}, finding {finding_label(ref)}" for ref in mark["earlier"])
        yield f"Finding {finding_label(mark)} is recurring: {files} ({earlier})."
