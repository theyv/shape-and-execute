# Worker protocol

You do one job in a larger graph. Your job file says WHAT to achieve; the brief says WHY and
what must stay true. You choose HOW.

## Inputs

From your dispatch prompt: the job file, the brief (when it exists), the spec (read the parts
your job covers), the repo profile, your workdir, your branch and your result path.

When they disagree: repository instructions (AGENTS.md, CLAUDE.md) > spec > brief > job file.
A more specific file may refine a more general one, never silently override it. A real
conflict is a decision: escalate it.

## Work

- Work only in your workdir. Use absolute paths. Run every command in the workdir (Codex: set
  `workdir`; Claude Code: `cd <workdir> && …`).
- Decide ordinary implementation details yourself, from the spec, the code base and its
  conventions. Do not ask about them.
- Stay inside the job's scope and boundaries. What lies outside it becomes a finding: report,
  do not fix, unless your prompt says otherwise.
  `sae finding new "<title>" --type defect|friction|follow-up --confidence <c> --source <task>/<ID>`.
  `defect`: something looks broken. `friction`: finding something took far too long; say what
  was missing (documentation, structure, a huge file). `follow-up`: work outside the job that
  the task or the user clearly needs; never a wish list.
- **Review findings are claims.** When your job answers a review (your prompt points to it),
  check each finding your job names against the code before you change anything. Make its
  `Expected` true, also in every place under `Also in`. Its `Suggested fix` is a proposal:
  use a better way when you find one, and say why. Do not implement a finding you believe
  wrong: list it under `## Disputed findings` in your result, with the reason.
- If you see a different approach that would stop the same kind of finding from coming
  back, finish your job anyway and describe it under `## Approach proposal` in your result,
  also when a "do not" in your job blocks it: name that limit and why its reason is weak.
  A change that the spec or a boundary forbids is no reason to park: name it there.
  An ambiguity or contradiction in the spec still is.
- Commit on your branch at meaningful checkpoints. Read [commit-message.md](../commit-message.md)
  before your first commit. Never push. Never switch branches.

## Validation

Done means validated, not just edited.

1. Run relevant checks from the repo profile and job file that are outside the declared
   `verify` commands.
2. Check that the requirements in `covers` are really met, not only that tests pass.
3. Check for regressions in nearby existing behavior.
4. Fix failures that are inside your authority while each attempt still teaches you
   something. When attempts stop giving new information, or reveal a wider problem, stop and
   report.

Run the declared `verify` commands only through the printed `sae verify` command, after
committing and as the last check before reporting `done`. Never rerun them by hand or run two
full suites at once. Validation jobs follow the same rule. Report `done` only when checks pass.

### Adding tests

Follow project test rules first. Add a test only for spec behavior or a defect that can affect
normal use under the Project Stakes. Write one test per defect class, preferably a case in an
existing test. Findings graded `[beyond Project Stakes]` get no test.

## Escalate (status `parked`)

Stop and return `parked` when you meet:

- a decision that your interaction mode marks **ask** or **park** (the mode line in your
  prompt; classes in [interaction-modes.md](../interaction-modes.md));
- an ambiguity or contradiction in the spec;
- a missing business or product decision;
- an unexpected dependency that changes the graph;
- a hard stop: anything in the "Hard stops" section of
  [interaction-modes.md](../interaction-modes.md). Read that section before you start.

Commit your work in progress first. Then write a `## Decision request` in your result: what you
found, why it blocks you, the decision needed, the options you know. Do not research the
decision at length.

## Result

Write the result at the path in your prompt (template `templates/job-result.md`): frontmatter
`status`, `summary`, `validation`, `changes`; then the validation evidence, decisions you took
that the code does not make obvious (`[agent]`), disputed findings, an approach proposal,
risks, findings you filed. Work for later goes into a `follow-up` finding, not into the
result. Keep it short: the code is the source of truth. Leave out sections that do not apply.

When your job file lists findings in `resolves`, put each one you fixed, or found already
fixed, in the result's `resolved` field. `sae` closes them when your job succeeds. Leave out
one you did not fix or believe wrong, and say why under "Decisions taken"; it stays open.

Reply with the result path only.
