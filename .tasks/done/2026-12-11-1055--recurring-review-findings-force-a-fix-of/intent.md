# Intent: Recurring review findings force a fix of their cause

## Problem

[human, 2026-12-10] The owner believed this was already fixed, and the same loop happened
again, and asks for a different mechanism this time.

The loop: each integration review round finds a new edge case in the same area, a fix job
patches that case, and the next round finds the next case. The cause stays.

Seen in a task in another project (2026-12-10, an agent-text review of that project's skills), integration review:

- Round 1, finding 3: the owner notice hides why zero groups filed.
- Round 2, finding 1: the same notice gives no recovery for a group with its own card.
- Round 3, findings 1 and 2: the same notice gives the wrong recovery for a changed source, and
  shows a promise to file for earlier stored error formats.
- The cause, a missing single map from failure kind to a working recovery, was named only
  after the owner asked why the same area kept failing.

The existing mechanism (FIX-LOOP-GUIDANCE, commit `e5c939b`): `approach_check` in
`scripts/sae_lib/park_story.py` adds `APPROACH_PARAGRAPH` (`scripts/sae_lib/prompts.py`) to a
fix prompt when the fix answers round k >= N - 1, sticky afterwards. In the task above,
INTEGRATION-FIX-3 and INTEGRATION-FIX-4 carried the paragraph. Both still patched symptoms:
FIX-3's Approach proposal addressed a different area (a filing request ID), and FIX-4 patched
the two findings until the orchestrator stopped it.

Why it did not hold:

1. **Soft.** The worker answers two questions and may patch anyway. Nobody checks the answer.
2. **Wrong trigger.** It fires on the round count near the limit, not on repetition in the
   same area. Round 2 in the same area is already the signal.
3. **Raised limits hide it.** The owner raised `max-review-rounds` to 10, so the hard stop
   (park at the limit) never came, and the round count trigger came late.
4. **The reviewer is not asked.** A reviewer of round k does not classify whether its findings
   repeat an area of round k - 1, and does not judge whether the last fix removed a cause or a
   case.
5. **The orchestrator decides alone.** Approach proposals arrive as optional sections; the
   orchestrator may file them away (as happened) without checking that they match the
   recurring area.

## Goal

When review findings repeat an area, the next fix targets the cause, and the system enforces
that instead of hoping for it.

### Success means

- In a replay of the task above, round 2 already marks finding 1 as recurring (same area as
  round 1 finding 3), and the fix job for it is a cause fix (one map, one test over every kind).
- A raised round limit does not delay this.
- A fix job that answers a recurring finding with another special case is refused or sent back.

## Proposed outcome

[human, 2026-12-11] The first draft (the reviewer classifies; the fix must name one file and
function plus a class test) is too rigid: a worker that finds a better solution must be free to
use it. The owner asks for a simpler mechanism, and suggests that touching the same files can be
the signal, which then turns on the approach paragraph.

Current direction:

- Trigger [human, 2026-12-11]: mechanical. `sae collect` of review round k >= 2 marks a blocking or major finding as
  recurring when its Evidence names a file that a blocking or major finding of an earlier round
  of the same target named. Round k checks only the earlier findings and the fix diff, so the
  same file is close to the same area.
- Response: the fix of that round gets the approach paragraph (the APPROACH-CHECK text, moved to
  the new trigger). The worker chooses the solution freely, or states that there is no shared
  cause. Its result must have a `## Cause` section; `sae collect` refuses the result without one.
- Check: the next review round gets the `## Cause` claim and judges it: cause removed, or only
  these cases patched. A patched cause is a major finding.
- Escalation [human, 2026-12-11]: no extra park on repetition. Each fix of a recurring round
  gets the approach paragraph again; the target parks only at the round limit
  (`max-review-rounds`), as today.
- The round-count trigger of APPROACH-CHECK goes away; the round-limit park stays.
- Scope [human, 2026-12-11]: the review rounds of a job and the integration review rounds.
- Rule details [agent, 2026-12-11, from LOOPS-A and LOOPS-B]: the earlier finding may have any
  severity (the current one is blocking or major); paths match by path suffix; task-record files
  (spec, brief, job files) and paths outside the repository do not count; hub files are accepted
  as noise, because a false fire costs one "no shared cause" answer.
- Paragraph target [agent, 2026-12-11, from LOOPS-A]: only a fix job that answers a recurring
  finding gets the paragraph; it is not sticky for later fixes of the target. `## Cause` holds one
  entry per recurring area.
- New-work rounds [human, 2026-12-11]: the rule applies in every review round, also in rounds
  that review new work, not only in rounds that check earlier findings.
- A cause outside the scope or the spec [human, 2026-12-11]: the orchestrator judges the risk
  and decides itself, within the interaction mode. A change that clearly removes a whole series
  of cases may go ahead although it is outside the scope or the spec; a change that reaches far
  into the code needs care, so that it does not break other things. It is never set aside
  silently: the decision is logged with its reason.
- Paragraph wording: draft v1 in `prototypes/approach-paragraph-v1.md`; the owner found it
  fine and asked for a check against the agentic-systems guidelines. Draft v2 after that check:
  `prototypes/approach-paragraph-v2.md`.
- One home per meaning [joint, 2026-12-11]: `## Cause` holds only the diagnosis (what is wrong,
  or "no shared cause"). A change the worker may not make goes to the existing
  `## Approach proposal`, in every job, as today. The owner saw a logic gap in a draft that
  put such a change in two sections with different handling. Draft v3 of the paragraph:
  `prototypes/approach-paragraph-v3.md`, approved by the owner on 2026-12-11.
- The loop enforces [joint, 2026-12-11]: no gate for approach proposals. The spec review
  found four gaps in such a gate, and the owner asked for a simpler design without new
  ceremony. The next reviewer turns a wrong diagnosis or a sound proposal into a finding at the
  code; it recurs by file, and the orchestrator triages it as today (fix, or `--let-go` with a
  reason, which the final report lists). This also carries the decision on a cause outside the
  scope or the spec. A split round names its findings with `--findings`.
- Research basis: `research/LOOPS-A.md`, `research/LOOPS-B.md` (ten past fix loops).

## Constraints

- No extra ceremony for findings that do not repeat.
- Works the same with a raised round limit.

## Related tasks

Follows FIX-LOOP-GUIDANCE (commit `e5c939b`, task 2026-11-17-2334--sae-routing-harness-permissions-and-revi), whose soft guidance did not stop the loop.
