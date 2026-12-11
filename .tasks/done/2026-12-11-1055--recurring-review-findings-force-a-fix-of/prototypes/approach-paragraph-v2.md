# Approach paragraph, draft v2

v1 checked against the agentic-systems guidelines (a Sonnet review, 2026-12-11); line 5 changed
after that review so a known open case is never hidden.

```
Finding {ids} repeats an area: {earlier findings} named {file}. Read those findings and the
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
   one, you are still patching: change the fix. If you cannot close it, name it under
   `## Cause`.
6. Fix every place that has this cause, not only the named findings, and leave other places
   alone. This overrides a job scope that lists only the findings, and the rule that other
   problems become findings. It does not override the spec or a boundary of the job.
7. If removing the cause needs a change that the spec or a boundary forbids, do not make it.
   Fix what you may, and name the needed change and why under `## Cause`.
8. Test the class, not the case: run every earlier example of this area through the changed
   code. Where the cause is a set of kinds, cover every kind; the test fails on a kind it
   cannot classify and never skips it. Where state is involved, cover data written before your
   fix, a restart, and a failed read or write.
```
