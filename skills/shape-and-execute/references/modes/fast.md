# Fast lane: a small task from intake to execution

A task with `lane=fast` (the settings card shows it), in phase `shaping` or `planning`. You are
the main session. This file replaces shape.md and plan.md: intake, optional research, a short
spec, jobs you write yourself, one stop, then `sae start`. Execution follows execute.md.

## When to propose it, when to leave it

**Propose it** when you could hand the whole change to agents after one short conversation. You
write the spec and the jobs yourself, without a planner, and the owner can judge the result
from one plain-words summary. The number of jobs does not decide: two or three simple,
independent jobs fit, for example when separate contexts keep each worker focused. The owner
confirms, or asks for the fast lane directly.

**Leave it** when any signal appears: jobs depend on each other (a contract, an order or shared
files); a decision only the owner can make, with a real tradeoff; a risky area (permissions,
deleting or migrating data, a public interface); research changes what the task is. Stop and
propose the full flow.

Never switch alone: the proposal and the exit wait for the owner's word.

## Switch messages

At a proposal and an exit, write a few lines in the conversation language in this frame: what
the fast lane is → what it skips and what it keeps → why now → how to change your mind. At an
entry, relay the entry message that `sae` prints (step 1). Models:

> ⚡ **This looks like a fast-lane task.**
> The fast lane is a short path for simple changes:
> - **skips:** a separate planner, spec, plan and job reviews, and several approvals;
> - **keeps:** a spec with requirements, a fresh worker per job, a final review of the whole
>   change, and the decision trail in the task files;
> - **one stop:** I show a short plain-words summary; your "ok" starts execution. I also ask
>   then whether you want a review before the start.
>
> Why here: the change fits in one conversation, it gives two independent jobs, and I see no
> open decision or risky area. **Shall we take the fast lane?** (The full flow is fine too.)

> ⚠️ **I propose to leave the fast lane.**
> Research shows that the jobs depend on each other: both use a new `settings.json` format that
> must be settled first. The fast lane expects simple, independent jobs; this needs a planner
> and a review of the contract.
> - **Full flow:** what we have stays (intent, research, draft spec); grilling, a planner and
>   reviews per settings follow.
> - **Stay in the fast lane:** I do it in order in one job, without a separate contract; you
>   accept the risk of inconsistency.
>
> **Which do you choose?**

## 1. Intake

1. The owner asked for the fast lane: `sae new "<short title>" --fast`; for a backlog item
   `sae new "<short title>" --from <file> --fast`. A task that exists (the owner accepted your
   proposal in shape.md): `sae set <task> lane=fast`. Either way the review points become
   `integration` only. Relay the entry message that the command prints, as prose. Skip the
   steps below that shape.md already did. The switch removes a spec or plan review not yet
   dispatched; one that ran or runs stays: collect it as usual and bring its findings to the
   one stop.
2. Give the owner the viewer link that `sae new` prints. When it prints a start command
   instead, give that command for their own terminal; in Codex, also suggest `--yolo`.
3. Write `intent.md` from the note: every detail, no filler, the template sections that have
   content. A backlog item's intent may be outdated: check it against the code.
4. Show the settings card (`sae status <task>`) with one sentence about the interaction mode:
   what agents may decide alone during execution, and that the owner can change it any time.
   When `sae status` prints a Project Stakes question, ask it and follow what it says for the
   answer and for a skip.
5. Read AGENTS.md, CLAUDE.md and `.tasks/repo/profile.md` if they exist, and the code area the
   note names. Ask only the questions the spec cannot do without, in one round
   ([grill.md](../grill.md)).

A resumed session: `sae status <task>`, then continue at the first step not done.

**Run an agent job** (research, `REVIEW-SPEC`, `REVIEW-PLAN`): `sae dispatch <task> <ID>`, then
spawn a subagent with the printed PROMPT, MODEL and EFFORT; when it prints a COMMAND instead,
run it as printed, in the background. When it returns: `sae collect <task> <ID>` (with
`--tokens`, `--duration-s`, `--agent-ref` when your harness reports them).

## 2. Research (only when the owner agrees)

One job per distinct unknown: `sae job add <task> <TOPIC-ID> --kind research --difficulty
mechanical|easy|normal|hard`; fill `jobs/<TOPIC-ID>.md` (questions, what is known, limits).
`sae next <task>` prints the next-step card: show it and continue. Run each job (above).

## 3. Spec

Every task gets a spec. Write a short `specs.md` (template `templates/specs.md`): Summary,
Requirements with semantic IDs and acceptance checks, Decisions tagged `[human]`, `[agent]` or
`[joint]`. Final behavior, not implementation. Smooth every quote (SKILL.md).

## 4. Jobs

There is no planner: load [roles/planner.md](../roles/planner.md) and follow its "Design rules"
and "Outputs" yourself, with these changes:

- no `plan.md` for one or two jobs; a `brief.md` only when the jobs share something;
- no `--review` flag while job reviews are off.

`sae check <task>` until it reports no errors: in the fast lane it checks the spec and the jobs
together, as the one-stop approval will. When a decision of this task would be undone or
proposed again without a record, draft one: `sae adr new <task> "<title>" --type
architecture|business --applies-to <paths>`, then write the draft at the printed path.

## 5. Review points the owner set

Read the review points and the approvals in the settings card (`sae status <task>`). The
defaults above assume `integration` only. Run only reviews not yet collected.

- `spec` on and the spec not approved: `sae check <task>` makes `REVIEW-SPEC` due.
  `sae next <task>`: show the card and continue. Run `REVIEW-SPEC` (above); bring its findings
  to the one stop with your view on each.
- `plan` on: the one stop asks no review question; the owner's "ok" takes the review path.

## 6. The one stop

One message, then wait for the owner:

- a plain-words summary: the requirements, one line each, and the job list (ID, one line,
  difficulty);
- spec-review findings with your view, when that review ran;
- the quote review (SKILL.md, "Quote review at approvals");
- without git: the `git init` offer, worded as [execute.md](execute.md) "Start" step 4 says;
- while the `plan` review point is off, one question: "A review before the start?"

Changes, and spec-review findings the owner accepts: update `intent.md`, `specs.md` and every
job they affect (a requirement can change and keep its ID), then `sae check <task>`. When this
alters what the owner saw, show the revised summary and ask again. Then:

- **"ok" or "no", `plan` review point off:** go to step 7 at once.
- **"yes", or "ok" with the `plan` review point on:** one review, the plan review, which sees
  the spec and the jobs together. `sae set <task> review=<current points>,plan` only when
  `plan` is off; `sae approve <task> spec` only when the spec is not approved; `sae check
  <task>` (`REVIEW-PLAN` is due), `sae next <task>` (show the card and continue), run
  `REVIEW-PLAN` (above). Check each finding against the spec and the code, and fix the jobs
  yourself for those that hold. One that holds and changes a requirement: update `intent.md`,
  `specs.md` and the jobs, show the revised summary and ask again first. Bring disputed ones to
  the owner with your view; log each outcome with `sae log <task> decision "<finding>: <outcome>" --by human`. Then
  `sae approve <task> plan` and step 7 from its second item.

## 7. Approve and start

Nothing here waits for the owner: their "ok" covered it.

1. The spec not approved: `sae approve <task> spec plan`. Already approved (phase `planning`):
   `sae approve <task> plan`. Exit 3: fix what it names; when that changes what the owner saw,
   stop again.
2. Load [interaction-modes.md](../interaction-modes.md): decision classes, the mode table and
   the hard stops.
3. `sae start <task>` (add `--harness claude|codex` when this session runs in the other
   harness). Pass on any warning about uncommitted changes in the home checkout: they are not
   part of the task. Show the start card it prints and continue without waiting.
4. Load [execute.md](execute.md) and follow it from "Loop".

## Leave the fast lane

On a leave signal, send the exit message and wait. On the owner's word, or when the owner asks
first: `sae set <task> lane=full`. It restores the project's default review points; show the
settings card. What is written stays. Continue with [shape.md](shape.md) in phase `shaping`, or
[plan.md](plan.md) in phase `planning`; jobs already written may stay as an inline plan or go
to a planner. After the plan approval the lane cannot change.
