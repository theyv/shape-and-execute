---
title: Fast lane: one stop, a stored lane, a fresh worker implements
type: architecture
status: proposed          # proposed | accepted | rejected | superseded
date: 2026-12-11
source: 2026-12-11-1331--fast-lane-and-backward-compatibility-in
applies-to: [skills/shape-and-execute/references/modes/fast.md, skills/shape-and-execute/SKILL.md, skills/shape-and-execute/scripts/sae_lib]
revisit-when:             # optional: when this decision stops holding
---

# Fast lane: one stop, a stored lane, a fresh worker implements

## Context
For a mini task the full flow (shaping, planner, spec and plan reviews, two gates) cost more than
the change. The owner ran such tasks by hand and the orchestrator had to read three mode files to
find what to skip.

## Decision
- A small task may take the fast lane: the orchestrator writes a short spec and the jobs itself,
  stops once with a plain-words summary, and one "ok" approves spec and plan and starts execution.
- The lane is a stored task setting (`lane=fast|full`); review points follow it: integration on,
  spec, plan and job reviews off. At the one stop the owner may ask for one review, the plan
  review, which sees spec and jobs together.
- `references/modes/fast.md` covers shaping and planning; execution follows execute.md unchanged.
- The orchestrator never implements; a fresh worker does, as in the full flow.
- The agent proposes the fast lane and proposes leaving it; the owner decides both.

## Why
The owner: sometimes the full process is not worth it for a change that could simply be typed
into an agent, but the trace (spec, decisions) is worth keeping. A stored lane lets a fresh session
after a context reset or a handoff load the right mode file.

## Rejected options
- The spec author implements the change itself: rejected, a fresh worker keeps the context clean.
- Fast-lane steps as "skip X" notes inside shape.md and plan.md: rejected, the orchestrator would
  still read all three files.
- A merged "Shape & Plan" card in the viewer, or a separate spec and plan review question at the
  stop: rejected as more ceremony and code than the gain.
- A command to finish a task from the shaping phase: not needed once the fast lane exists.

## Consequences
- `sae approve <task> spec plan` records both gates in one call.
- The lane cannot change after plan approval.
- Every task still gets a spec.
- SKILL.md says what the fast lane is and when to propose it, so the router can judge a task
  without loading fast.md (AMEND-1).
- `sae` prints the entry message from the review-point presets, so the text follows the code;
  the proposal and exit messages stay agent-written, because their core is a task-specific reason.
