# Brief: Fast lane for mini tasks, and backward compatibility in Project Stakes

## Why
A small change costs the full ceremony: three mode files, several approvals and reviews, and a
planner (`intent.md` Part A "Problem"). Separately, agents build compatibility for old saved
records by default, and reviewers flag every old-record case, because the Project Stakes never ask
about it (`intent.md` Part B "Problem").

## What
A stored fast lane (`lane=fast`) with its own mode file `references/modes/fast.md`, a `--fast`
preset, one call that approves spec and plan, and a viewer mark. An optional sixth Project Stakes
line `Backward compatibility:` in the template, the stakes question, the viewer help and this
repository's profile, and a `sae status` question about template lines an existing profile lacks.
Requirements: `specs.md` "Requirements".

## How (high level)
- All prompt text (SKILL.md, `references/`, `templates/`), README, this repository's profile and
  the Project Stakes texts that `sae` and the viewer show (labels, model answer, stakes question,
  viewer help) change in `PROMPT-TEXT` only. A hold after it lets the owner read the diff.
- Interfaces fixed by this plan (fast.md names them before the code exists):
  - `sae new "<title>" [--from <file>] --fast`; `sae set <task> lane=fast|full`;
    `sae approve <task> spec plan`.
  - The lane is the key `lane` in the task's `settings.json`: `"fast"` or `"full"`; a missing key
    reads as `full`.
  - The one-time job-review notice ([FAST-JOB-REVIEW-NOTICE]) is printed by `sae dispatch`,
    addressed to the orchestrator to pass on to the owner. fast.md and execute.md do not carry it.
  - Next-step hints that `sae` prints for a fast-lane task in `shaping` or `planning` (for example
    after `sae approve <task> spec`) point to `references/modes/fast.md`, not plan.md.
  - `sae approve <task> spec plan` runs the full plan-phase check (`lint_plan` and the plan gate)
    while the task is still in `shaping`, before anything is recorded; it is refused while the
    `plan` review point is on.
- fast.md hands off to execute.md's Loop, so it owns what execute.md "Start" does before
  `sae start` (interaction rules, the no-git offer, the uncommitted-changes warning); the owner's
  "ok" is the only wait. It honors the review points the owner set, not only the fast-lane
  defaults.
- The new Project Stakes label is one more entry of `stakes.LABELS`, right after
  `Acceptable breakage`; everything that lists the labels reads that tuple.

## Invariants
- A full-flow task behaves and looks exactly as before: settings card, approvals, checks,
  dispatch output, viewer.
- execute.md does not change.
- The agent never enters or leaves the fast lane without the owner's word.
- Old data never crashes `sae` or blocks a task; no migrations or legacy paths (Project Stakes).
- Read-only commands take no lock and write nothing (`scripts/sae_lib/AGENTS.md`).

## Domain terms
Fast lane, full flow, one stop, switch message: as in `specs.md` "Domain language". Use these words;
avoid "quick mode", "mini mode", "express".

## Constraints
- `sae` stays standard-library Python 3.9+ (AGENTS.md).
- Code jobs do not edit prompt text files. A contradiction you find there: say so in your result.
  CLI help of the commands you change is yours.
- Each job adds or extends its own test module; `tests/saetest.py` is shared (trivial conflicts
  accepted).
- The home checkout has uncommitted owner edits in `assets/viewer/app.css` and
  `assets/viewer/settings.css`. Do not edit those two files; put any new style in
  `task-views.css`.

## Validation
`.tasks/repo/profile.md` "Validation commands": every writer job runs its own tests plus the smoke
command; only `FINAL-VALIDATION` runs the full suite.
