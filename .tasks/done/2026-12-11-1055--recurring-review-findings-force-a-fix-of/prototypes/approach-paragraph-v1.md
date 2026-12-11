# Approach paragraph, draft v1

Goes into the prompt of a fix job that answers a recurring finding (see intent.md, "Proposed
outcome"). Built from research/LOOPS-A.md and research/LOOPS-B.md, section 7 of each. Replaces
`APPROACH_PARAGRAPH` in `skills/shape-and-execute/scripts/sae_lib/prompts.py`.

```
Finding {ids} repeats an area: {file} was named by {earlier findings}. Read those findings and
the results of the fixes that answered them, including their Decisions taken and Risks.

1. Under "## Cause", write what these findings have in common: the rule, value or assumption
   that is wrong, not the case that failed. If they share nothing, write "no shared cause",
   say why, and fix only this finding.
2. The cause may be an earlier fix (a guard, a check, a migration) or a requirement read wider
   or narrower than the spec. Then correct that fix or reading; do not add a layer beside it.
3. A stricter version of the same rule, word list or pattern does not remove the cause. Fixes
   that ended such loops before: one table over a closed set of kinds, a stored or structured
   value instead of re-read text, a refusal where the code cannot decide.
4. If your Risks would name a case of the same kind that your fix leaves open, you are still
   patching.
5. Fix every place that has this cause, with the approach you judge best. For these places
   this overrides "fix only the named findings".
6. Test the class: every earlier example of this area, every member of the set, and the state
   over time (data written before your fix, a restart, a failed read or write). A test fails on
   a member it cannot classify; it does not skip it.
7. If the cause needs a change outside your scope or the spec, make the smallest safe fix and
   name the needed change under "## Cause".
```
