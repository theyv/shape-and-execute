# Intent: Fast lane for mini tasks, and backward compatibility in Project Stakes

This task has two parts [human]:
- **Part A:** a short "fast lane" mode of shape-and-execute for mini tasks (from the backlog item
  `.tasks/backlog/tier-1/2026-10-14-2150--fast-lane-mode-for-mini-tasks.md`).
- **Part B:** the Project Stakes template asks the owner about backward compatibility.

The owner wants the fast lane at last: its absence slows down every small change [human].

# Part A: Fast lane

**Status: direction decided in grilling on 2026-11-03 [human]; specified in this task.**

## Problem
For a mini task the full flow costs too much. The owner (2026-10-14): "Add a short fast-lane workflow for small tasks. The existing process is useful, but some steps should be skipped.".

sae itself stays useful (state, worktree, research jobs, routing, review at the
end). The ceremony around it is the cost.

## The run that showed it
A small filter change in another of the owner's repositories (2026-10-14). The
owner started it with: "This task does not need a separate shaping phase. Combine the spec and intent, plan one job, and start it without further questions. Run preliminary research if needed.".

What the orchestrator did, by hand:
1. `sae new --from <backlog item>`.
2. Two research jobs on Sonnet in parallel (useful: they changed the solution).
3. A short `specs.md` written straight from research, no grill rounds.
4. `sae set review=integration` (spec and plan reviews off), logged as `[human]`.
5. `sae approve spec`, one job added inline, `sae approve plan`, `sae start`.
6. Mid-execution: an amendment and one more job with a model override
   (`sae job override --model sonnet`) on the owner's word.

Friction seen:
- The orchestrator had to load `shape.md`, `plan.md` and `execute.md` in full
  to find which steps to skip.
- `sae check` warned "plan.md has no Riskiest assumptions section" for a one-job
  inline plan with no `plan.md`.
- After `sae start` the task folder exists only in the task worktree. Later
  amendments had to be written there; the home checkout path was gone.
- The owner still wanted one stop: "Show me the spec summary before starting the job.". "Do not ask further questions" did not mean "provide no information". A plain-words
  spec summary before the first dispatch was the one checkpoint that mattered.

## Decisions from grilling (2026-11-03)

These came up while shaping task 2026-11-03-2111--viewer-review-fast-lane. The owner moved
fast lane out of that batch, to be picked up as the next task [human].

- Why: sometimes the full process is not worth it for a change that could simply be typed into
  an agent; on the other hand, the trace (decision records and the like) is worth keeping [human].
- Flow: intake → optional research → short spec → one stop with a plain-words summary → the job
  is created automatically → a fresh worker implements it → integration review → finish [human].
- The orchestrator does not implement; a fresh worker does. The owner considered letting the spec
  author implement and chose the fresh worker [human].
- Models follow normal routing. Research and the worker need not run on a cheap model [human].
- After the spec and after the plan, ask the owner whether this task wants a spec review and a
  plan review. Sometimes it does, sometimes not [human].
- Owner's lean for a small task: job reviews off; the final integration review covers the jobs [human].
- Entry: the agent proposes the fast lane at intake and the owner confirms; the owner may also
  ask for it directly. The agent never picks it alone [human].
- Criteria are judgment, not hard thresholds. A fast-lane task may have two or three jobs when
  they are simple and independent and benefit from separate contexts. Rough signs: the change
  fits in one message to an agent, "done" is clear, the orchestrator can write the jobs inline
  without a planner, no open design decision, no risky area such as permissions or data
  migration. The skill must let this scale, not set a fixed job count [human].
- Wording of the criteria, accepted draft [human]:
  - When to propose: you could hand the whole change to agents after one short conversation. You
    write the spec and the jobs yourself, without a planner, and the owner can judge the result
    from one plain-words summary. The number of jobs does not decide: two or three simple,
    independent jobs fit, for example when separate contexts keep each worker focused. The owner
    confirms, or asks for the fast lane directly.
  - When to leave: stop and propose the full flow when any signal appears: jobs depend on each
    other (a contract, an order or shared files); a decision only the owner can make, with a real
    tradeoff; a risky area (permissions, deleting or migrating data, a public interface); research
    changes what the task is. Never switch alone; the owner decides.
- At every switch (proposal, entry, exit) the agent explains in a few lines what the fast lane is,
  what it skips, what it keeps, and how to leave it, so that a user who does not know the skill
  understands the choice [human].
- The switch messages are in English [human]. Their text should not live in SKILL.md: either
  `sae` prints it (for example on entry and exit), or a separate reference file holds it and is
  loaded only at a switch [human]. Which of the two is open.
- Every switch message follows one frame: what the fast lane is → what it skips and what it
  keeps → why now → how to change your mind [joint]. Sample messages:

  > ⚡ **This looks like a fast-lane task.**
  > The fast lane is a short path for simple changes:
  > - **skips:** a separate planner, spec, plan and job reviews, and several approvals;
  > - **keeps:** a spec with requirements, jobs in separate worktrees, a final review of the whole
  >   change, and the decision trail in the task files;
  > - **one stop:** I show a short plain-words summary; your "ok" starts execution. I also ask
  >   then whether you want a spec or plan review.
  >
  > Why here: the change fits in one conversation, it gives two independent jobs, and I see no
  > open decision or risky area. **Shall we take the fast lane?** (The full flow is fine too.)

  > ⚡ **Fast lane on.** I write a short spec and the jobs, then one stop with a summary. If
  > something bigger shows up, I stop and propose the full flow. You can switch at any time too.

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

- Exit: when research or the spec shows dependent jobs, an open decision or risk, the agent
  stops and proposes the full flow; it does not switch alone [human].
- Mechanism: a reference file (for example `references/modes/fast.md`) plus a small `sae` preset
  (for example `sae new --fast`) that sets the review points and needs fewer approval commands [human].
- [agent] Already fixed since the original run: `sae check` warns about a missing "Riskiest
  assumptions" section only for two or more planned jobs.

## Example: A fix completed before SAE execution (2026-12-11)

A narrow-window CSS fix for the viewer was made and verified directly in the working tree while
its SAE record was still in shaping. `sae finish` requires the executing phase, so the record was
closed as `abandoned`. This is an example of the cost, not a separate requirement: with a fast
lane such a case would not arise. No separate "finish from shaping" command [human, 2026-12-11].

## Decisions from grilling (2026-12-11)

- The fast lane lives in `references/modes/fast.md`. It covers shaping and planning in short form
  (intake, optional research, short spec, inline jobs, the one stop) and holds the switch
  messages. Execution follows `execute.md` unchanged. `sae new --fast` is the preset [human].
- One stop: after the spec and the jobs are written, a plain-words summary plus the question
  "spec review? plan review?". The owner's "ok" approves spec and plan together and starts
  execution [human].
- Spec and plan are approved as one, but the files stay separate (`specs.md` and `jobs/*.md`),
  because `sae` and the viewer read them. With one or two jobs there is no `plan.md`. The summary
  at the stop shows the requirements and the job list together [human].
- `sae approve <task> spec plan` records both gates in one call. It is generic, not only for the
  fast lane [human].
- The viewer keeps the Shape and Plan cards; a "⚡ fast lane" mark on the Shape card and in the
  settings view [human].
- After the "ok", fast.md runs `sae start` without a second wait; execute.md does not change
  [human]. The lane cannot change after plan approval (REVIEW-SPEC finding 3) [human].
- The fast lane is a stored task setting (`lane`). `sae new --fast` sets it. A fresh session sees
  it and loads `fast.md`. Leaving it (`lane=full`) restores the default review points [human].
- Review points in the fast lane [human]:
  - spec review and plan review: off by default. At the one stop, one question "a review before
    the start?"; "yes" runs only the plan review, which sees spec and jobs together;
  - job reviews: off by default;
  - integration review: on by default.
- When the first job starts, the agent says once that job reviews are off in the fast lane and
  that the owner can ask to turn them on [human].

# Part B: Backward compatibility in Project Stakes

## Problem
In another of the owner's repositories (2026-12-11), one merge job needed six review rounds and
five fix jobs. The main multiplier was compatibility with old saved records: every path (original
record, supplement, nested supplement, the "fix" path, a resumed run) had a new and an old
variant. The orchestrator said afterwards: "the biggest multiplier is compatibility with old saved
records". The owner answered that this belongs in Project Stakes: the project is not in
production, it must move fast, and backward compatibility is not wanted there [human].

The owner then narrowed it: old data may be ignored or handled worse, but it must never crash a
run or stop a run, a review or the bot from starting [human]. The orchestrator wrote that rule
into that repository's Project Stakes by hand ("Acceptable breakage" and "Don't build").

The skill's Project Stakes template and the stakes question never ask about this. Agents default
to building compatibility and reviewers flag every old-record case as a finding, so the cost shows
up only after several review rounds.

## Goal
The owner states once per repository how much backward compatibility the project needs. Workers,
planners and reviewers follow it.

### Success means
- A new repository's stakes question asks about old saved data and old formats.
- With "no backward compatibility" set, a reviewer puts a finding that only affects data saved
  before the change into Notes as `[beyond Project Stakes]`, unless that data crashes or blocks
  normal use.
- A worker does not add legacy paths or migrations when the stakes say not to.

## Constraints
- The exception stays: old data must never crash the tool or block normal work [human].
- Keep the stakes short. "Every line earns its place" (this repository's Project Stakes).

## Decisions from grilling (2026-12-11)

- A sixth, optional line in the Project Stakes template: `Backward compatibility:`. It appears in
  the template, in the stakes question and in the viewer example [human].
- No extra sentence in `reviewer.md`: reviewers already grade findings against the Project Stakes
  [human].
- Existing profiles: `sae status` asks about a missing line, as it already asks when the stakes
  are not set. Writing the line (even with no value) silences the question [joint].
- No `FIRST-RUN-WALKTHROUGH` job for this task, although the profile rule would require one for
  "anything that asks the user for an answer after an update". The owner judges the change too
  simple for it [human].

## Open questions

- None.

## Related
- Decision record draft "Every task gets a spec, a small task saves on reviews" (2026-10-13;
  not in this repository yet). The fast lane must keep it.
