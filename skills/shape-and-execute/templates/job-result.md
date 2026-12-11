---
status: done          # done | failed | parked
summary: <one line>
validation: pass      # pass | fail | not-run
changes: made         # made | none
resolved: []          # finding files of your job's resolves that you fixed or confirmed fixed
---

# Result: <JOB-ID>

## Validation evidence
<!-- Commands run and their outcome; how each covered requirement was checked. -->

## Decisions taken
<!-- Only the ones the code does not make obvious. Tag them [agent]. -->

## Decision request
<!-- Only when status is parked. Delete when it does not apply.
**Discovery:** … **Why blocked:** … **Decision required:** … **Known options:** … -->

## Disputed findings
<!-- Only when your job answers a review. Each review finding you believe wrong and did not
     implement: the review file and finding number, why it is wrong, the evidence.
     Delete when it does not apply. -->

## Cause
<!-- Delete this section unless your prompt asks for `## Cause`. Write one entry per area.
     If the findings share no cause, write "no shared cause" and why.
     For a disputed recurring finding, write "no shared cause: disputed".
     If this fix was registered after the work was done, write "no shared cause: work recorded after the fact". -->

## Approach proposal
<!-- Only when a different approach would stop the same kind of finding from coming back.
     The approach in a few sentences, and why. Delete when it does not apply. -->

## Risks
<!-- Work for later is not a risk: file it as a `follow-up` finding. Delete when it does not
     apply. -->

## Findings filed
<!-- Paths of findings created with `sae finding new`. Delete when it does not apply. -->
