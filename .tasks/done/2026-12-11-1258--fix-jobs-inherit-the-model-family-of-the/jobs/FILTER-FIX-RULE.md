---
id: FILTER-FIX-RULE
covers: []
verify:
  - python3 tests/run.py test_writer_and_review_share_one_rule_with_independent_optional_pins
scope:
  - skills/shape-and-execute/scripts/sae_lib/routing.py
  - tests/test_viewer_fixes.py
---

# FILTER-FIX-RULE: Offer writer rules only for actual writers

## Objective

Resolve finding 1 in the integration review for VIEWER-FIX-OVERRIDE.

## Inputs

- `reviews/REVIEW-INTEGRATION.md`, finding 1, including its Also in case.

## Scope

Exclude fixes of writers and fixes of integration reviews from writer-rule
eligibility. Preserve direct overrides on those fix jobs and the shared
writer-rule entry point on the original writer and its job review.

## Expected output

A committed eligibility correction, coverage for both kinds of fix and a job result.
