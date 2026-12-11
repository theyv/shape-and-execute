# Plan: Fix routing and viewer attribution

## Strategy

Build a routing slice from settings and overrides through output and dispatch.
Connect the viewer to that slice once it is reviewed. Use fresh and upgrade
walkthroughs for the optional configuration addition and run the complete
suite after the owner has seen both.

## Jobs at a glance

- `FIX-ROUTING` delivers fix harness selection, persistence and provenance through the CLI.
- `FIX-VIEWER` exposes the settings and writer rules in the viewer and updates the README.
- `FIRST-RUN-WALKTHROUGH` prepares fresh-install and upgrade scenarios for the owner after integration review.
- `VALIDATE` verifies the integrated task with the full suite.

## Parallelism

Run the jobs in order. The viewer needs the merged routing behavior and save
contract. An interface-only job would leave those semantics untested.

## Hot files

- `config.py`, `planning.py`, `routing.py`, `progress.py`, `control.py` and
  supporting CLI modules belong to `FIX-ROUTING`.
- `server.py`, the viewer assets and `README.md` belong to `FIX-VIEWER`.
  Reuse the current Settings and popover styles. Check for overlap with
  the separate viewer layout change if a shared style needs editing.

## Integration points

- `FIX-ROUTING` owns the writer rule write operation and exposes the rule and
  effective fallback for the viewer adapter. Its result gives the commands,
  settings and returned routing data that `FIX-VIEWER` consumes.
- The viewer sends writes through the existing CLI bridge, which supplies the
  viewer actor. Keep rule edits separate from the writer and review override
  values.
- The integration review waits for pending non-final jobs. Keep the walkthrough
  specification in `walkthrough-job.md` until the last integration round clears.
  The graph automatically attaches that review round to `VALIDATE`.

## Walkthrough registration

The orchestrator uses `sae next` after both writers merge to confirm the
integration review is ready. Collect the review and any fix rounds. Once
integration clears, run the following before dispatching `VALIDATE`. Set
`review_id` to the last collected integration review ID and `task` to the task ID.
Run the commands from the task checkout.

```sh
sae job add "$task" FIRST-RUN-WALKTHROUGH --kind validation --difficulty mechanical \
  --needs "FIX-VIEWER,$review_id" --reason "Integration review cleared"
cp ".tasks/$task/walkthrough-job.md" ".tasks/$task/jobs/FIRST-RUN-WALKTHROUGH.md"
sae job edit "$task" VALIDATE --needs "FIX-VIEWER,$review_id,FIRST-RUN-WALKTHROUGH" \
  --reason "Run the suite after the owner walkthrough"
sae hold "$task" FIRST-RUN-WALKTHROUGH --reason "Owner checks fresh and upgrade settings"
sae check "$task"
sae next "$task"
```

Confirm the walkthrough is ready and `VALIDATE` waits for it. After collecting
the walkthrough, verify with `sae next` that the hold is active and present
both scenarios to the owner.

## Final validation

`VALIDATE` runs `python3 tests/run.py` after the walkthrough hold is released.
Confirm the integration branch includes both writer jobs and any review fixes.
The writer jobs run focused CLI or viewer checks and the repository smoke test.

## Review flags

`FIX-ROUTING` has a job review. It changes dispatch precedence and persists
attempt provenance. The viewer is covered by targeted checks, the integration
review and owner walkthrough.

## Risks and adaptation triggers

- Check retry attempts and cross-harness dispatch fallback against the existing
  launcher. A preview should not write state. Keep routing errors on the
  affected ready entry and reject incompatible pairs before recording an
  attempt. Keep the pre-dispatch bypass notice accurate as fix routes change.
- If the builder must alter setup prompts or the default proposal, follow the
  repository's prompt review and hold rule before a later job relies on the
  change. The spec calls for optional settings reachable from the viewer.
- If an integration fix changes the configuration or viewer after a
  walkthrough was prepared, export the updated branch for the owner.

## Riskiest assumptions

- Existing configs and task records can read an absent Fix provider as
  Inherit job. An explicitly set Project Inherit job value takes precedence
  over an explicit Global harness. Resetting that Project value restores the
  Global default for new tasks.
- For a writer with several fix contexts, the popover can show the fallback
  harness source from the current task setting or writer history. Model and
  effort still resolve per fix, so the popover need not predict a single pair.
- The existing fresh and upgrade walkthrough tool can exercise the optional
  field without a setup guide change or a new migration.
